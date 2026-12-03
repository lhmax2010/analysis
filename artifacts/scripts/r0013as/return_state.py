"""Collect path-specific K4 object instructions and relocations before final linking."""
import base64
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import zlib


def capture(work, config):
    exe=next((p for n in ('llvm-objdump-22','llvm-objdump','arm-linux-gnueabi-objdump') if (p:=shutil.which(n))),None)
    if exe is None:raise ValueError('ARM disassembler unavailable')
    blocks={}
    for name in ('entry-armv','traps'):
        obj=work/('K4-'+name+'.o')
        out=subprocess.check_output([exe,*(['--mcpu=cortex-a53'] if 'llvm' in exe else []),'-dr','--no-show-raw-insn',obj],text=True)
        (work/(obj.name+'.dis')).write_text(out)
        current=None
        for l in out.splitlines():
            m=re.match(r'^\s*[0-9a-fA-F]+ <([^>]+)>:$',l)
            if m:
                symbol=m[1]
                current=symbol if symbol in ('__dabt_svc','__irq_svc','pm_small_stack_arm_return','pm_stack_thumb_restore','pm_stack_boundary_switch','do_stackoverflow') else None
                if current:blocks[current]=[]
            elif current:blocks[current].append(l)
    island=blocks.get('pm_small_stack_arm_return',[])
    ins=[re.sub(r'\s+','',m[1].lower()).replace('#0x4','#4') for l in island if (m:=re.match(r'\s*[0-9a-f]+:\s+(.*)',l))]
    correct=any('spsr' in a and a.startswith('msr') and b=='subr0,sp,#4' and c=='strexr1,r2,[r0]'
                and d.startswith('ldm') and d.endswith('pc}^') for a,b,c,d in zip(ins,ins[1:],ins[2:],ins[3:]))
    detail=dict(config=[l for l in config.decode().splitlines() if re.match(r'(?:# )?CONFIG_(?:TRACE_IRQFLAGS|IRQSOFF_TRACER|CPU_(?:SW_DOMAIN_PAN|USE_DOMAINS)|UACCESS|ARM_PAN|THUMB2_KERNEL|MMU|ARM_LPAE)',l)],
                boundary_matches_mainline=correct,disassembly=blocks)
    raw=json.dumps(detail,sort_keys=True).encode()
    (work/'K4-return-state.json').write_bytes(raw)
    b=base64.b64encode(zlib.compress(raw,9)).decode()
    print('K4_RETURN_STATE',hashlib.sha256(raw).hexdigest(),'bytes',len(raw),'clear',correct,flush=True)
    packet=work/'K4-return-state.packet'
    lines=[f'RETURN_PART {i//10000+1} {b[i:i+10000]}' for i in range(0,len(b),10000)]
    packet.write_text('\n'.join(lines)+'\n')
    if len(lines)<=12:print('\n'.join(lines),flush=True)
    else:print("RETURN_PAGE sed -n '1p'",packet,flush=True)
    if not correct:raise ValueError('review actual ARM boundary instructions before full GBS')
