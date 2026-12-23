#define _GNU_SOURCE
#include <fcntl.h>
#include <sched.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/mman.h>
#include <sys/resource.h>
#include <sys/syscall.h>
#include <sys/wait.h>
#include <time.h>
#include <unistd.h>

#define CHECK(x) do { if (!(x)) { perror(#x); exit(1); } } while (0)
enum { SIZE = 64*1024*1024, CHUNK = 128*1024, CALLS = 1000000,
       TRIPS = 50000, FORKS = 500, PASSES = 8 };
static char buf[CHUNK];

static double now(void) {
    struct timespec ts;
    CHECK(!clock_gettime(CLOCK_MONOTONIC, &ts));
    return ts.tv_sec + ts.tv_nsec * 1e-9;
}
static void join(pid_t pid) {
    int status;
    CHECK(waitpid(pid, &status, 0) == pid && WIFEXITED(status) && !WEXITSTATUS(status));
}
static void pingpong(void) {
    int a[2], b[2];
    char c = 1;
    cpu_set_t orig, one;
    CHECK(!sched_getaffinity(0, sizeof(orig), &orig));
    int cpu = 0;
    while (cpu < CPU_SETSIZE && !CPU_ISSET(cpu, &orig)) cpu++;
    CHECK(cpu < CPU_SETSIZE);
    CPU_ZERO(&one);
    CPU_SET(cpu, &one);
    CHECK(!sched_setaffinity(0, sizeof(one), &one));
    CHECK(!pipe(a) && !pipe(b));
    pid_t pid = fork();
    CHECK(pid >= 0);
    if (!pid) {
        close(a[1]); close(b[0]);
        for (int i = -100; i < TRIPS; i++)
            if (read(a[0], &c, 1) != 1 || write(b[1], &c, 1) != 1) _exit(2);
        _exit(0);
    }
    close(a[0]); close(b[1]);
    double start = 0;
    for (int i = -100; i < TRIPS; i++) {
        if (!i) start = now();
        CHECK(write(a[1], &c, 1) == 1 && read(b[0], &c, 1) == 1);
    }
    double elapsed = now() - start;
    close(a[1]); close(b[0]);
    join(pid);
    CHECK(!sched_setaffinity(0, sizeof(orig), &orig));
    printf("cpu=%d\npipe_switch_us=%.6f\n", cpu, elapsed * 1e6 / (2 * TRIPS));
}
static void scan(int fd) {
    CHECK(lseek(fd, 0, SEEK_SET) == 0);
    for (int i = 0; i < SIZE; i += CHUNK) CHECK(read(fd, buf, CHUNK) == CHUNK);
}
int main(void) {
    double start = now();
    for (int i = 0; i < CALLS; i++) CHECK(syscall(SYS_getpid) > 0);
    printf("getpid_ns=%.6f\n", (now() - start) * 1e9 / CALLS);
    pingpong();
    start = now();
    for (int i = 0; i < FORKS; i++) {
        pid_t pid = fork();
        CHECK(pid >= 0);
        if (!pid) _exit(0);
        join(pid);
    }
    printf("fork_exit_wait_us=%.6f\n", (now() - start) * 1e6 / FORKS);
    struct rusage before, after;
    long page = sysconf(_SC_PAGESIZE);
    CHECK(page > 0 && !getrusage(RUSAGE_SELF, &before));
    start = now();
    volatile char *p = mmap(NULL, SIZE, PROT_WRITE|PROT_READ, MAP_PRIVATE|MAP_ANONYMOUS, -1, 0);
    CHECK(p != MAP_FAILED);
    for (long i = 0; i < SIZE; i += page) p[i] = 1;
    double elapsed = now() - start;
    CHECK(!getrusage(RUSAGE_SELF, &after));
    CHECK(!munmap((void *)p, SIZE));
    long faults = after.ru_minflt - before.ru_minflt;
    printf("minor_faults=%ld\nfaults_per_s=%.6f\n", faults, faults / elapsed);
    int fd = open("cache.test", O_RDWR|O_CREAT|O_EXCL, 0600);
    CHECK(fd >= 0 && !unlink("cache.test"));
    for (int i = 0; i < SIZE; i += CHUNK) CHECK(write(fd, buf, CHUNK) == CHUNK);
    scan(fd);
    start = now();
    for (int i = 0; i < PASSES; i++) scan(fd);
    printf("read_MB_per_s=%.6f\n", (double)SIZE * PASSES / 1e6 / (now() - start));
    CHECK(!close(fd));
    return 0;
}
