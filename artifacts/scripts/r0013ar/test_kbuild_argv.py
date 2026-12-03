"""Workstation fixtures. Set TMPDIR under the project workspace."""
import hashlib
import runpy
import shlex
import tempfile
import unittest
from pathlib import Path

from kbuild_argv import cmdfile, planned, saved, select

BASE = Path(__file__).resolve().parents[1]
prebuild = runpy.run_path(str(BASE/'r0013ap/prebuild.py.txt'))
SRC = 'arch/arm/kernel/traps.c'
PEER = 'arch/arm/kernel/signal.c'


def command(src):
    p = Path(src)
    tokens = ['clang', '-Wp,-MMD,' + str(p.with_name('.'+p.stem+'.o.d')), '-D__KERNEL__', '-mthumb',
              '-DKBUILD_BASENAME="'+p.stem+'"', '-DKBUILD_MODFILE="'+str(p.with_suffix(''))+'"',
              '-c', '-o', str(p.with_suffix('.o')), src]
    return shlex.join(tokens)


class Selection(unittest.TestCase):
    def setUp(self):
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.tree = Path(d.name)
        (self.tree/'.config').write_text('# CONFIG_KASAN is not set\n')
        self.folder = self.tree/'arch/arm/kernel'
        self.folder.mkdir(parents=True)
        self.makefile = self.folder/'Makefile'
        self.makefile.write_text('obj-y += signal.o traps.o\n')
        for src in (SRC, PEER):
            self.record(src)

    def record(self, src):
        p = self.tree/src
        p.parent.mkdir(parents=True, exist_ok=True)
        p.touch()
        obj = Path(src).with_suffix('.o')
        (self.tree/obj).write_bytes(src.encode())
        cmdfile(self.tree,src).write_text('savedcmd_'+str(obj)+' := '+command(src)+'\n')

    def dry(self, src):
        return "set -e; printf '%s' "+shlex.quote(command(src))+"; "+command(src)

    def test_saved_and_target_key(self):
        self.assertEqual(select(self.tree,SRC,'K1',None,self.tree)[0], shlex.split(command(SRC)))
        with self.assertRaises(ValueError):
            saved(cmdfile(self.tree,PEER), SRC)

    def test_failed_k4_uses_peer(self):
        args, proof = select(self.tree,SRC,'K4',self.dry,self.tree)
        self.assertEqual(proof['source'],PEER)
        self.assertEqual(args, shlex.split(command(SRC)))

    def test_make_rule_rejected(self):
        self.makefile.write_text('CFLAGS_REMOVE_traps.o += -mthumb\n')
        with self.assertRaisesRegex(ValueError,'per-object rule'):
            select(self.tree,SRC,'K4',self.dry,self.tree)

    def test_kasan_rule_tracks_config(self):
        self.makefile.write_text('KASAN_SANITIZE_traps.o := n\n')
        args, proof = select(self.tree,SRC,'K4',self.dry,self.tree)
        self.assertEqual(proof['target_specific_rules'][0]['status'],'inert')
        (self.tree/'.config').write_text('CONFIG_KASAN=y\n')
        with self.assertRaisesRegex(ValueError,'per-object rule'):
            select(self.tree,SRC,'K4',self.dry,self.tree)

    def test_hidden_flags_rejected(self):
        def dry(src):
            return self.dry(src).replace('-mthumb','-marm') if src==PEER else self.dry(src)
        with self.assertRaisesRegex(ValueError,'different effective'):
            select(self.tree,SRC,'K4',dry,self.tree)

    def test_k4_asm_without_object(self):
        asm = 'arch/arm/kernel/entry-armv.S'
        self.record(asm)
        (self.tree/Path(asm).with_suffix('.o')).unlink()
        self.assertEqual(select(self.tree,asm,'K4',self.dry,self.tree)[1]['kind'],'savedcmd')

    def test_two_real_commands_rejected(self):
        with self.assertRaisesRegex(ValueError,'2 compiler recipes'):
            planned(self.dry(SRC)+'\n'+command(SRC),SRC)

    def test_measured_tree_config_and_object_identity(self):
        sha = lambda b: hashlib.sha256(b).hexdigest()
        ref = dict(tree=str(self.tree),config=sha(b'perf'),objects={})
        (self.tree/'.config').write_bytes(b'perf')
        prebuild['CFG']['K1'] = ref['config']
        for src in prebuild['SRCS']:
            self.record(src)
            ref['objects'][str(Path(src).with_suffix('.o'))]={'whole':sha(src.encode())}
        pick=prebuild['k1_source']
        self.assertEqual(pick(ref,self.tree,'/unused'),self.tree)
        (self.folder/'traps.o').write_bytes(b'wrong flavour')
        with self.assertRaises(ValueError):
            pick(ref,self.tree,'/unused')
        (self.tree/'.config').write_bytes(b'other')
        with self.assertRaises(ValueError):
            pick(ref,self.tree,'/unused')


if __name__=='__main__':
    unittest.main()
