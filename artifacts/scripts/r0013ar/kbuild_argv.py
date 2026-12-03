"""Select Kbuild compiler commands by config, producing tree, target key and language."""
import hashlib
from pathlib import Path
import re
import shlex


def cmdfile(tree, src):
    obj = Path(src).with_suffix('.o')
    return tree / obj.parent / ('.' + obj.name + '.cmd')


def compiler_command(tokens, src):
    obj = str(Path(src).with_suffix('.o'))
    return (tokens and re.fullmatch(r'(?:[\w.-]+-)?clang(?:-\d+)?', Path(tokens[0]).name)
            and '-c' in tokens and tokens.count(src) == 1 and tokens.count('-o') == 1
            and tokens[tokens.index('-o')+1:tokens.index('-o')+2] == [obj]
            and '-D__KERNEL__' in tokens)


def segments(command):
    lex = shlex.shlex(command, posix=True, punctuation_chars=';&|')
    lex.whitespace_split = True
    lex.commenters = ''
    words = []
    for word in lex:
        if re.fullmatch('[;&|]+', word):
            yield words
            words = []
        else:
            words.append(word)
    yield words


def saved(path, src):
    raw = path.read_text()
    obj = str(Path(src).with_suffix('.o'))
    # Linux 6.12 fixdep emits savedcmd_<relative-object>. Ignore dependency lines.
    pattern = r'^(?:savedcmd|cmd)_' + re.escape(obj) + r'[ \t]*:=[ \t]*(.+)$'
    lines = re.findall(pattern, raw.replace('\\\n', ' '), re.M)
    if len(lines) != 1:
        raise ValueError('missing or duplicate Kbuild target key in ' + str(path))
    command = lines[0].replace('$(pound)', '#').replace('$$', '$')
    args = next(segments(command))
    if not compiler_command(args, src):
        raise ValueError('unrecognized compiler rule in ' + str(path))
    return args


def planned(stdout, src):
    """Parse only the executable compiler segment of the requested make -n target."""
    found = []
    for line in stdout.replace('\\\n', ' ').splitlines():
        if src not in line or ' -c ' not in line:
            continue
        for args in segments(line):
            if compiler_command(args, src):
                found.append(args)
    if len(found) != 1:
        raise ValueError(f'Kbuild dry expansion for {src}: {len(found)} compiler recipes')
    return found[0]


def rename_args(args, source, target):
    before, after = Path(source), Path(target)
    # Kbuild also derives the depfile path and builtin module metadata from the TU.
    def names(path):
        stem = path.stem.replace('-', '_')
        return [str(path), str(path.with_suffix('.o')), '-Wp,-MMD,'+str(path.with_name('.'+path.stem+'.o.d')),
                '-DKBUILD_BASENAME="'+stem+'"', '-DKBUILD_MODNAME="'+stem+'"',
                '-D__KBUILD_MODNAME=kmod_'+stem, '-DKBUILD_MODFILE="'+str(path.with_suffix(''))+'"']
    substitutions = dict(zip(names(before), names(after)))
    return [substitutions.get(arg, arg) for arg in args]


def flag_overrides(buildfile, src):
    obj = Path(src).with_suffix('.o').name
    text = buildfile.read_text().replace('\\\n', ' ')
    hits = []
    for i, raw in enumerate(text.splitlines(), 1):
        line = raw.partition('#')[0]
        # Covers CFLAGS_REMOVE_, sanitizer/profile flags and GNU make target-specific rules.
        if re.search(r'[\w-]+_' + re.escape(obj) + r'\s*[:+?!]?=', line) or re.search(
                r'^(?:[^=:;]*\s)?(?:\$\(obj\)/)?'+re.escape(obj)+r'\s*:(?!=)',line):
            hits.append((i, raw.strip()))
    return hits


# Per-object opt-outs are inert when their instrumentation is absent from .config.
RULE_CONFIG = {
    'KASAN_SANITIZE_': ('KASAN',), 'KCSAN_SANITIZE_': ('KCSAN',),
    'KCOV_INSTRUMENT_': ('KCOV',), 'UBSAN_SANITIZE_': ('UBSAN',),
    'KMSAN_': ('KMSAN',), 'GCOV_PROFILE_': ('GCOV_KERNEL',),
    'OBJECT_FILES_NON_STANDARD_': ('OBJTOOL', 'STACK_VALIDATION'),
}


def rule_status(buildfile, src, config):
    findings = []
    for number, line in flag_overrides(buildfile, src):
        key = line.split('=')[0].rstrip(' :+?!')
        symbols = next((v for k,v in RULE_CONFIG.items() if key.startswith(k)), ())
        evidence = []
        enabled = False
        for symbol in symbols:
            match = re.search(r'^(?:CONFIG_'+symbol+r'=(.*)|# CONFIG_'+symbol+r' is not set)$',config,re.M)
            enabled |= bool(match and match[1] not in (None,'n'))
            evidence.append(match[0] if match else 'CONFIG_'+symbol+' absent')
        status = 'inert' if symbols and not enabled else 'active-or-unclassified'
        findings.append(dict(line=number,rule=line,status=status,config=evidence))
    return findings


def select(tree, src, lane, dry, srctree):
    cmd = cmdfile(tree,src)
    # Ac1V3d failed while compiling traps.c; a residual command for that object may be stale.
    failed_traps = lane == 'K4' and src == 'arch/arm/kernel/traps.c'
    if cmd.is_file() and not failed_traps:
        args = saved(cmd,src)
        if not (tree/Path(src).with_suffix('.o')).is_file():
            if lane != 'K4' or args != planned(dry(src),src):
                raise ValueError('unverified command with no retained object: '+str(cmd))
        return args, {'kind':'savedcmd', 'cmdfile':str(cmd), 'cmd_sha256':hashlib.sha256(cmd.read_bytes()).hexdigest()}
    if lane != 'K4':
        raise ValueError('measured perf object command missing '+str(cmd))
    want = planned(dry(src),src)
    directory = srctree / Path(src).parent
    makefile = directory / 'Kbuild'
    if not makefile.is_file():
        makefile = directory / 'Makefile'
    config = (tree/'.config').read_text()
    overrides = rule_status(makefile,src,config)
    for row in overrides:
        print('KBUILD_RULE',lane,src,row,flush=True)
    if any(row['status'] != 'inert' for row in overrides):
        raise ValueError(f'per-object rule for {src} in {makefile}: {overrides}')
    # Compare generated target and sibling in the same prepared perf tree as a
    # second check for flags from includes, conditionals or computed variable names.
    failures = []
    for p in sorted(cmd.parent.glob('.*.o.cmd')):
        base = p.name[1:-len('.o.cmd')]
        other = str(Path(src).with_name(base + Path(src).suffix))
        if other == src or not (srctree/other).is_file() or not (tree/Path(other).with_suffix('.o')).is_file():
            continue
        sibling_rules = rule_status(makefile, other, config)
        if any(row["status"] != "inert" for row in sibling_rules):
            continue
        try:
            prior = saved(p,other)
        except ValueError as error:
            failures.append(str(error))
            continue
        translated = rename_args(prior,other,src)
        # A direct equality also proves the actual retained global flags are present.
        if translated != want:
            failures.append(str(p)+' differs from target expansion')
            continue
        if rename_args(planned(dry(other),other),other,src) != want:
            failures.append(str(p)+' has different effective per-object flags')
            continue
        for row in sibling_rules:
            print('KBUILD_RULE',lane,other,row,flush=True)
        return translated, {'sibling_rules':sibling_rules, 'kind':'verified sibling', 'cmdfile':str(p),'source':other,
                            'cmd_sha256':hashlib.sha256(p.read_bytes()).hexdigest(),
                            'makefile':str(makefile),'makefile_sha256':hashlib.sha256(makefile.read_bytes()).hexdigest(),
                            'target_specific_rules':overrides, 'target_and_sibling_dry_expansions_match':True}
    raise ValueError('no qualified sibling for '+src+'; '+'; '.join(failures[:5]))
