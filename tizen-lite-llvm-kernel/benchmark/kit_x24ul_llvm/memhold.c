#define _GNU_SOURCE
#include <ctype.h>
#include <dirent.h>
#include <errno.h>
#include <getopt.h>
#include <inttypes.h>
#include <limits.h>
#include <pthread.h>
#include <signal.h>
#include <stdatomic.h>
#include <stdbool.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/mman.h>
#include <sys/stat.h>
#include <time.h>
#include <unistd.h>

#define MIB UINT64_C(1048576)

enum exit_code {
    ERROR = 2, LOW_MEMORY = 10, STEP_TIMEOUT = 11, LOST_HEARTBEAT = 12,
    TERMINATED = 13, INTERRUPTED = 14
};

struct config {
    uint64_t target, step, hold_ms, floor, step_ms, heartbeat_ms;
    const char *heartbeat, *log, *proc;
};

struct region {
    struct region *next;
    void *address;
    size_t length;
};

struct allocation {
    pthread_t thread;
    atomic_bool done;
    uint64_t started, finished;
    struct region *region;
    uint32_t seed;
    int error;
};

struct process {
    unsigned long pid;
    uint64_t start;
    int adjustment;
    bool readable, adjustment_known;
    char comm[64];
};

struct processes {
    struct process *items;
    size_t length, capacity;
};

struct heartbeat {
    struct stat previous;
    uint64_t seen;
    bool known;
};

static volatile sig_atomic_t stopping_signal;
static uint64_t lowest_available = UINT64_MAX;

static void stop_handler(int signal_number)
{
    stopping_signal = signal_number;
}

static uint64_t milliseconds(void)
{
    struct timespec now;
    if (clock_gettime(CLOCK_BOOTTIME, &now) != 0)
        _Exit(ERROR);
    return (uint64_t)now.tv_sec * 1000 + (uint64_t)now.tv_nsec / 1000000;
}

static void sleep_ms(unsigned delay)
{
    struct timespec duration = {.tv_sec = delay / 1000, .tv_nsec = (delay % 1000) * 1000000L};
    nanosleep(&duration, NULL);
}

static bool number(const char *text, uint64_t *value)
{
    if (!isdigit((unsigned char)*text))
        return false;
    char *end;
    errno = 0;
    unsigned long long parsed = strtoull(text, &end, 10);
    if (errno || *end || !parsed || parsed > UINT64_MAX / MIB)
        return false;
    *value = (uint64_t)parsed;
    return true;
}

static bool options(int argc, char **argv, struct config *cfg)
{
    *cfg = (struct config){110*MIB, 16*MIB, 120000, 90*MIB, 10000, 15000,
                           NULL, NULL, "/proc"};
    static const struct option long_options[] = {
        {"target-mb", required_argument, NULL, 't'}, {"step-mb", required_argument, NULL, 's'},
        {"hold-s", required_argument, NULL, 'H'}, {"abort-below-mb", required_argument, NULL, 'a'},
        {"step-timeout-s", required_argument, NULL, 'T'}, {"heartbeat", required_argument, NULL, 'b'},
        {"heartbeat-timeout-s", required_argument, NULL, 'B'}, {"log", required_argument, NULL, 'l'},
        {"proc-root", required_argument, NULL, 'p'}, {NULL, 0, NULL, 0}
    };
    int option;
    while ((option = getopt_long(argc, argv, "", long_options, NULL)) != -1) {
        uint64_t value;
        switch (option) {
        case 'b': cfg->heartbeat = optarg; break;
        case 'l': cfg->log = optarg; break;
        case 'p': cfg->proc = optarg; break;
        case 't': case 's': case 'H': case 'a': case 'T': case 'B':
            if (!number(optarg, &value))
                return false;
            if (option == 't') cfg->target = value*MIB;
            if (option == 's') cfg->step = value*MIB;
            if (option == 'H') cfg->hold_ms = value*1000;
            if (option == 'a') cfg->floor = value*MIB;
            if (option == 'T') cfg->step_ms = value*1000;
            if (option == 'B') cfg->heartbeat_ms = value*1000;
            break;
        default: return false;
        }
    }
    return optind == argc && cfg->heartbeat && cfg->log && cfg->step <= SIZE_MAX;
}

static FILE *proc_file(const char *root, const char *name, const char *mode)
{
    char path[PATH_MAX];
    int size = snprintf(path, sizeof(path), "%s/%s", root, name);
    if (size < 0 || (size_t)size >= sizeof(path))
        return NULL;
    return fopen(path, mode);
}

static bool mem_available(const char *root, uint64_t *bytes)
{
    FILE *file = proc_file(root, "meminfo", "r");
    if (!file)
        return false;
    char line[256];
    uint64_t kib;
    bool found = false;
    while (fgets(line, sizeof(line), file)) {
        if (sscanf(line, "MemAvailable: %" SCNu64 " kB", &kib) == 1 &&
            kib <= UINT64_MAX / 1024) {
            *bytes = kib*1024;
            found = true;
            break;
        }
    }
    fclose(file);
    return found;
}

static bool read_adjustment(const char *root, const char *name, int *adjustment)
{
    FILE *file = proc_file(root, name, "r");
    if (!file)
        return false;
    bool read = fscanf(file, "%d", adjustment) == 1;
    fclose(file);
    return read;
}

static bool protect_self(const struct config *cfg, FILE *log)
{
    FILE *file = proc_file(cfg->proc, "self/oom_score_adj", "w");
    bool wrote = false;
    if (file) {
        wrote = fputs("-1000\n", file) != EOF;
        if (fclose(file) != 0)
            wrote = false;
    }
    int adjustment;
    bool known = read_adjustment(cfg->proc, "self/oom_score_adj", &adjustment);
    if (known)
        fprintf(log, "OOM_ADJ uptime_ms=%" PRIu64 " effective=%d\n", milliseconds(), adjustment);
    else
        fprintf(log, "OOM_ADJ uptime_ms=%" PRIu64 " effective=unverified\n", milliseconds());
    return wrote && known && adjustment == -1000;
}

static size_t next_step(uint64_t available, const struct config *cfg, size_t page_size)
{
    if (available <= cfg->target)
        return 0;
    uint64_t room = available - cfg->target;
    uint64_t length = room < cfg->step ? room : cfg->step;
    return (size_t)(length / page_size * page_size);
}

static uint32_t fill(volatile uint32_t *memory, size_t length, uint32_t seed)
{
    for (size_t index = 0; index < length / sizeof(*memory); ++index) {
        seed ^= seed << 13;
        seed ^= seed >> 17;
        seed ^= seed << 5;
        memory[index] = seed;
    }
    return seed;
}

static void *allocate(void *argument)
{
    struct allocation *step = argument;
    struct region *region = step->region;
    region->address = mmap(NULL, region->length, PROT_READ | PROT_WRITE,
                           MAP_PRIVATE | MAP_ANONYMOUS, -1, 0);
    if (region->address == MAP_FAILED) {
        step->error = errno;
    } else {
#ifdef MEMHOLD_TEST
        const char *stall = getenv("MEMHOLD_TEST_FILL_MS");
        if (stall) {
            step->seed = fill(region->address, sizeof(uint32_t), step->seed);
            sleep_ms((unsigned)strtoul(stall, NULL, 10));
            step->seed = fill((uint32_t *)region->address + 1,
                              region->length - sizeof(uint32_t), step->seed);
        } else
#endif
        step->seed = fill(region->address, region->length, step->seed);
    }
    step->finished = milliseconds();
    atomic_store_explicit(&step->done, true, memory_order_release);
    return NULL;
}

static bool heartbeat_expired(const struct config *cfg, struct heartbeat *beat, uint64_t now)
{
    struct stat info;
    if (stat(cfg->heartbeat, &info) == 0 && S_ISREG(info.st_mode)) {
        if (!beat->known) {
            struct timespec wall;
            if (clock_gettime(CLOCK_REALTIME, &wall) != 0)
                return true;
            int64_t seconds = (int64_t)wall.tv_sec - (int64_t)info.st_mtim.tv_sec;
            if (seconds > (int64_t)(cfg->heartbeat_ms / 1000) + 1 || seconds < -1)
                return true;
            int64_t age = seconds*1000 + (wall.tv_nsec - info.st_mtim.tv_nsec)/1000000;
            if (age >= (int64_t)cfg->heartbeat_ms)
                return true;
            uint64_t initial_age = age > 0 ? (uint64_t)age : 0;
            beat->seen = initial_age <= now ? now - initial_age : 0;
            beat->known = true;
        } else if (info.st_mtim.tv_sec != beat->previous.st_mtim.tv_sec ||
                   info.st_mtim.tv_nsec != beat->previous.st_mtim.tv_nsec) {
            beat->seen = now;
        }
        beat->previous = info;
    }
    return !beat->known || now - beat->seen >= cfg->heartbeat_ms;
}

static bool vmstat_field(const char *key)
{
    return strcmp(key, "pgmajfault") == 0 || strncmp(key, "workingset_refault", 18) == 0 ||
           strcmp(key, "pswpin") == 0 || strcmp(key, "pswpout") == 0;
}

static void snapshot(FILE *log, const struct config *cfg, const char *event,
                     uint64_t available, uint64_t allocated, uint64_t step_ms)
{
    uint64_t now = milliseconds();
    fprintf(log, "%s uptime_ms=%" PRIu64 " MemAvailable_kib=%" PRIu64
            " allocated_bytes=%" PRIu64 " allocated_mb=%.3f step_ms=%" PRIu64 "\n",
            event, now, available / 1024, allocated, (double)allocated / MIB, step_ms);
    fprintf(log, "VMSTAT uptime_ms=%" PRIu64, now);
    FILE *vm = proc_file(cfg->proc, "vmstat", "r");
    unsigned matched = 0;
    if (vm) {
        char line[320], key[128];
        uint64_t count;
        while (fgets(line, sizeof(line), vm)) {
            if (sscanf(line, "%127s %" SCNu64, key, &count) == 2 && vmstat_field(key)) {
                fprintf(log, " %s=%" PRIu64, key, count);
                ++matched;
            }
        }
        fclose(vm);
    }
    fprintf(log, "%s\n", matched ? "" : " unverified");
    char fixture[PATH_MAX];
    int length = snprintf(fixture, sizeof(fixture), "%s/sys/block", cfg->proc);
    const char *block = strcmp(cfg->proc, "/proc") == 0 ? "/sys/block" : fixture;
    DIR *dir = length >= 0 && (size_t)length < sizeof(fixture) ? opendir(block) : NULL;
    bool found = false;
    struct dirent *entry;
    while (dir && (entry = readdir(dir))) {
        if (strncmp(entry->d_name, "zram", 4) != 0 ||
            !isdigit((unsigned char)entry->d_name[4]) ||
            strspn(entry->d_name + 4, "0123456789") != strlen(entry->d_name + 4))
            continue;
        found = true;
        char name[sizeof(entry->d_name) + sizeof("/mm_stat")], line[1024];
        snprintf(name, sizeof(name), "%s/mm_stat", entry->d_name);
        FILE *file = proc_file(block, name, "r");
        if (file && fgets(line, sizeof(line), file)) {
            line[strcspn(line, "\n")] = '\0';
            fprintf(log, "ZRAM uptime_ms=%" PRIu64 " device=%s mm_stat=%s\n",
                    now, entry->d_name, line);
        } else {
            fprintf(log, "ZRAM uptime_ms=%" PRIu64 " device=%s mm_stat=unverified\n",
                    now, entry->d_name);
        }
        if (file)
            fclose(file);
    }
    if (dir)
        closedir(dir);
    if (!found)
        fprintf(log, "ZRAM uptime_ms=%" PRIu64 " mm_stat=unverified\n", now);
}

static bool read_process(const char *root, struct process *p)
{
    char name[64], line[4096];
    snprintf(name, sizeof(name), "%lu/stat", p->pid);
    FILE *file = proc_file(root, name, "r");
    if (!file)
        return false;
    bool got = fgets(line, sizeof(line), file) != NULL;
    fclose(file);
    if (!got)
        return false;
    char *start = strchr(line, '('), *end = strrchr(line, ')');
    if (!start || !end || end <= start)
        return false;
    *end++ = '\0';
    char *save;
    unsigned long flags = 0;
    for (unsigned field = 3; field <= 22; ++field) {
        char *word = strtok_r(field == 3 ? end : NULL, " \n", &save);
        if (!word)
            return false;
        if (field == 9)
            flags = strtoul(word, NULL, 10);
        if (field == 22)
            p->start = strtoull(word, NULL, 10);
    }
    p->readable = true;
    if (flags & 0x00200000UL)
        return false;  /* PF_KTHREAD */
    snprintf(p->comm, sizeof(p->comm), "%.63s", start + 1);
    for (char *c = p->comm; *c; ++c)
        if (iscntrl((unsigned char)*c))
            *c = '?';
    snprintf(name, sizeof(name), "%lu/oom_score_adj", p->pid);
    p->adjustment_known = read_adjustment(root, name, &p->adjustment);
    return true;
}

static bool append_process(struct processes *list, struct process p)
{
    if (list->length == list->capacity) {
        size_t capacity = list->capacity ? list->capacity*2 : 64;
        struct process *items = realloc(list->items, capacity*sizeof(*items));
        if (!items)
            return false;
        list->items = items;
        list->capacity = capacity;
    }
    list->items[list->length++] = p;
    return true;
}

static int by_pid(const void *left, const void *right)
{
    const struct process *a = left, *b = right;
    return (a->pid > b->pid) - (a->pid < b->pid);
}

static void log_process(FILE *log, const char *event, uint64_t now, const struct process *p)
{
    fprintf(log, "%s uptime_ms=%" PRIu64 " pid=%lu starttime=%" PRIu64 " oom_score_adj=",
            event, now, p->pid, p->start);
    if (p->adjustment_known)
        fprintf(log, "%d", p->adjustment);
    else
        fputs("unverified", log);
    fprintf(log, " comm=%s\n", p->comm);
}

static void track(FILE *log, const char *root, struct processes *previous)
{
    struct processes current = {0};
    uint64_t now = milliseconds();
    DIR *dir = opendir(root);
    if (!dir) {
        fprintf(log, "PROCESS_SCAN uptime_ms=%" PRIu64 " unverified\n", now);
        return;
    }
    struct dirent *entry;
    bool complete = true;
    for (;;) {
        errno = 0;
        entry = readdir(dir);
        if (!entry) {
            complete = errno == 0;
            break;
        }
        uint64_t pid;
        if (!number(entry->d_name, &pid) || pid > ULONG_MAX)
            continue;
        struct process p = {.pid = (unsigned long)pid};
        bool user = read_process(root, &p);
        if ((user || !p.readable) && !append_process(&current, p)) {
            complete = false;
            break;
        }
    }
    closedir(dir);
    if (!complete) {
        fprintf(log, "PROCESS_SCAN uptime_ms=%" PRIu64 " unverified\n", now);
        free(current.items);
        return;
    }
    if (current.length)
        qsort(current.items, current.length, sizeof(*current.items), by_pid);
    for (size_t index = 0; index < previous->length; ++index) {
        struct process *old = &previous->items[index];
        struct process *live = current.length ? bsearch(old, current.items, current.length,
                                                        sizeof(*current.items), by_pid) : NULL;
        if (!old->readable)
            continue;
        if (!live || (live->readable && live->start != old->start)) {
            log_process(log, "PROCESS_EXIT", now, old);
        } else if (!live->readable) {
            *live = *old;  /* A read failure alone does not establish an exit. */
        } else if (!live->adjustment_known && old->adjustment_known) {
            live->adjustment = old->adjustment;
            live->adjustment_known = true;
        }
    }
    for (size_t index = 0; index < current.length; ++index)
        if (current.items[index].readable)
            log_process(log, "PROCESS", now, &current.items[index]);
    free(previous->items);
    *previous = current;
}

static _Noreturn void abort_hold(FILE *log, int code, const char *reason,
                                 uint64_t available, uint64_t allocated, const struct allocation *step)
{
    uint64_t now = milliseconds();
    fprintf(log, "ABORT uptime_ms=%" PRIu64 " code=%d reason=%s MemAvailable_kib=%" PRIu64
            " allocated_bytes=%" PRIu64 " pending_bytes=%zu step_ms=%" PRIu64 "\n",
            now, code, reason, available / 1024, allocated, step->region ? step->region->length : 0,
            step->region ? now - step->started : 0);
    if (lowest_available != UINT64_MAX)
        fprintf(log, "LOWEST MemAvailable_kib=%" PRIu64 "\n", lowest_available / 1024);
    /* Process exit releases all mappings even if the worker is blocked in a page fault. */
    _Exit(code);
}

int main(int argc, char **argv)
{
    struct config cfg;
    if (!options(argc, argv, &cfg)) {
        fputs("Usage: memhold --heartbeat FILE --log FILE [--target-mb 110] [--step-mb 16]"
              " [--hold-s 120] [--abort-below-mb 90] [--step-timeout-s 10]"
              " [--heartbeat-timeout-s 15] [--proc-root DIR]\n", stderr);
        return ERROR;
    }
    FILE *log = fopen(cfg.log, "wx");
    if (!log) {
        perror(cfg.log);
        return ERROR;
    }
    setvbuf(log, NULL, _IOLBF, 0);
    struct allocation step = {.seed = UINT32_C(0x7c159e37)};
    if (!protect_self(&cfg, log))
        abort_hold(log, ERROR, "oom_score_adj", 0, 0, &step);
    struct sigaction sa = {.sa_handler = stop_handler};
    sigemptyset(&sa.sa_mask);
    if (sigaction(SIGTERM, &sa, NULL) || sigaction(SIGINT, &sa, NULL))
        abort_hold(log, ERROR, "signal_setup", 0, 0, &step);
    long page = sysconf(_SC_PAGESIZE);
    if (page < 1)
        abort_hold(log, ERROR, "page_size", 0, 0, &step);
    uint64_t allocated = 0, available = 0, last_step = 0, hold_start = 0, next_sample = 0;
    struct heartbeat beat = {0};
    struct region *regions = NULL;
    struct processes processes = {0};
    for (;;) {
        uint64_t now = milliseconds();
        if (stopping_signal == SIGTERM)
            abort_hold(log, TERMINATED, "SIGTERM", available, allocated, &step);
        if (stopping_signal == SIGINT)
            abort_hold(log, INTERRUPTED, "SIGINT", available, allocated, &step);
        if (!mem_available(cfg.proc, &available))
            abort_hold(log, ERROR, "MemAvailable_unreadable", 0, allocated, &step);
        if (available < lowest_available)
            lowest_available = available;
        if (available < cfg.floor)
            abort_hold(log, LOW_MEMORY, "MemAvailable_below_floor", available, allocated, &step);
        bool done = step.region && atomic_load_explicit(&step.done, memory_order_acquire);
        if (step.region && (done ? step.finished : now) - step.started >= cfg.step_ms)
            abort_hold(log, STEP_TIMEOUT, "step_timeout", available, allocated, &step);
        if (heartbeat_expired(&cfg, &beat, now))
            abort_hold(log, LOST_HEARTBEAT, "heartbeat_timeout", available, allocated, &step);
        if (ferror(log))
            abort_hold(log, ERROR, "log_write_failed", available, allocated, &step);
        if (done) {
            pthread_join(step.thread, NULL);
            if (step.error)
                abort_hold(log, ERROR, "allocation_failed", available, allocated, &step);
            last_step = step.finished - step.started;
            allocated += step.region->length;
            step.region->next = regions;
            regions = step.region;
            step.region = NULL;
            snapshot(log, &cfg, "STEP_END", available, allocated, last_step);
        }
        if (now >= next_sample) {
            snapshot(log, &cfg, "SAMPLE", available, allocated, last_step);
            track(log, cfg.proc, &processes);
            next_sample = now + 1000;
            /* The scan takes time. Check once more before planning another mapping. */
            continue;
        }
        if (hold_start && now - hold_start >= cfg.hold_ms) {
            snapshot(log, &cfg, "HOLD_END", available, allocated, last_step);
            break;
        }
        if (!step.region && !hold_start) {
            size_t length = next_step(available, &cfg, (size_t)page);
            if (!length) {
                hold_start = now;
                snapshot(log, &cfg, "TARGET", available, allocated, last_step);
            } else {
                step.region = malloc(sizeof(*step.region));
                if (!step.region)
                    abort_hold(log, ERROR, "metadata_allocation_failed", available, allocated, &step);
                step.region->length = length;
                step.error = 0;
                atomic_store_explicit(&step.done, false, memory_order_relaxed);
                snapshot(log, &cfg, "STEP_START", available, allocated, last_step);
                step.started = milliseconds();
                if (pthread_create(&step.thread, NULL, allocate, &step))
                    abort_hold(log, ERROR, "worker_start_failed", available, allocated, &step);
            }
        }
        sleep_ms(25);
    }
    while (regions) {
        struct region *previous = regions;
        regions = regions->next;
        munmap(previous->address, previous->length);
        free(previous);
    }
    free(processes.items);
    fprintf(log, "LOWEST MemAvailable_kib=%" PRIu64 "\n", lowest_available / 1024);
    if (mem_available(cfg.proc, &available))
        snapshot(log, &cfg, "RELEASED", available, 0, last_step);
    else
        fprintf(log, "RELEASED uptime_ms=%" PRIu64 " MemAvailable_kib=unverified allocated_bytes=0\n",
                milliseconds());
    return fclose(log) ? ERROR : 0;
}
