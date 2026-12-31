
"""Frozen 0015 benchmark binaries. Shared input counts, calibrated once on .25."""
import csv
import hashlib
import json
from pathlib import Path
import re
from statistics import median
import time
import traceback

import collect as c
from collect import sh,local,KIT

TARGET='/root/lite0015'
NAMES=('coremark','dhry','whet','micro')
MICRO=('getpid_ns','pipe_switch_us','fork_exit_wait_us','faults_per_s','read_MB_per_s')

class Suite:
    def __init__(self,b):
        self.b=b
        self.last_end=None
        self.rows=[]
        self.samples={}
        self.counts=Path(b.args.counts)

    def stage(self):
        pins={t.split()[1]:t.split()[0] for t in (KIT/'build.txt').read_text().splitlines()
              if re.match(r'^[a-f0-9]{64} ',t)}
        for name in NAMES:
            src=Path(getattr(self.b.args, 'bin_dir', '.0015/bin'))/name
            if hashlib.sha256(src.read_bytes()).hexdigest()!=pins[name]:
                raise RuntimeError('frozen workstation digest mismatch '+name)
            dst=TARGET+'/'+name
            local(c.SDB+['push',str(src),dst],45)
            actual=sh(f'test -f {dst} && test ! -L {dst} && chmod 700 {dst} && sha256sum {dst}')
            self.b.save('E-sha-'+name,actual)
            if actual.split()[0]!=pins[name]:
                raise RuntimeError('staged digest mismatch '+name)

    def one(self,name,n,label,cal=False,*,before=None,after=None):
        if self.last_end is not None:
            time.sleep(max(0,self.last_end+30-time.monotonic()))
        self.b.state()
        self.b.check_network(label)
        cmd={'coremark':f'./coremark 0x0 0x0 0x66 {n} 7 1 2000','dhry':f'printf "%s\\n" {n} | ./dhry',
             'whet':f'./whet {n}','micro':'./micro'}[name]
        if before:
            before()
        s=sh(f'cd {TARGET} || exit 89; read begin idle </proc/uptime; '+cmd+
             '; rc=$?; read end idle </proc/uptime; printf "\\nBENCH_CLOCK=%s %s %s\\n" "$begin" "$end" "$rc"',140)
        self.last_end=time.monotonic()
        self.b.save(label,s)
        if after:
            after()
        clock=re.search(r'(?m)^BENCH_CLOCK=([\d.]+) ([\d.]+) (\d+)$',s)
        if not clock:
            raise RuntimeError(label+' command receipt absent')
        start,stop=map(float,clock.group(1,2))
        rc=int(clock[3])
        scan=sh(r"""k="$(dmesg)" || exit 87
printf '%s\n' "$k" | grep -iE 'not signed|Verification fail|signal.*(coremark|dhry|whet|micro)|STABILITY_EXCESS_CPU|STABILITY_ABORT_EXCESSIVE_CPU_USAGE' || true""",30)
        fresh=[l for l in scan.splitlines() if (m:=re.match(r'\[\s*([\d.]+)\]',l)) and float(m[1])>=start-.01]
        self.b.save(label+'-security','\n'.join(fresh)+'\n' if fresh else 'zero new matching lines\n')
        internal=None
        values={}
        if fresh or rc:
            if rc==134 or any('SIG : 6' in line or 'STABILITY' in line for line in fresh):
                stab=self.b.capture(label+'-monitor',r"""for b in main system; do dlogutil -d -v threadtime -b "$b" 2>/dev/null | grep -iE 'STABILITY_ABORT_EXCESSIVE_CPU_USAGE|STABILITY_EXCESS_CPU|Excess CPU usage' | cut -c1-300 | tail -14; done; true""")
                self.b.log(f'{label} killed, {stop-start:.2f}s until exit '+stab.strip()[-350:])
            self.rows.append([label,name,n,start,stop,round(stop-start,2),rc,'STOP'])
            raise RuntimeError(f'{label} exit={rc} elapsed={stop-start:.2f}s '+ ' '.join(fresh)[:400])
        try:
            if name=='coremark':
                internal=float(re.search(r'(?m)^Total time \(secs\):\s*([\d.]+)',s)[1])
                if int(re.search(r'(?m)^Iterations\s*:\s*(\d+)',s)[1])!=n:
                    raise ValueError('CoreMark count mismatch')
                if not all(k in s for k in ('0xe9f5','0xe714','0x1fd7','0x8e3a')):
                    raise ValueError('CoreMark CRC mismatch')
                if not cal:
                    if internal<10 or 'Correct operation validated' not in s:
                        raise ValueError('CoreMark validation or minimum time')
                    values['coremark_iterations_s']=float(re.search(r'(?m)^Iterations/Sec\s*:\s*([\d.]+)',s)[1])
            elif name=='dhry':
                if f'{n} runs through Dhrystone' not in s:
                    raise ValueError('Dhrystone count mismatch')
                pairs=[]
                out=s.splitlines()
                pointers=[]
                for i,line in enumerate(out):
                    if 'should be:' in line:
                        expected=line.split(':',1)[1].strip().replace('Number_Of_Runs + 10',str(n+10))
                        actual=out[i-1].split(':',1)[1].strip()
                        if expected.startswith('(implementation-dependent)'):
                            pointers.append(actual)
                        else:
                            pairs.append(actual==expected)
                if len(pairs)!=20 or not all(pairs) or len(pointers)!=2 or pointers[0]!=pointers[1]:
                    raise ValueError('Dhrystone final value mismatch')
                rate=re.search(r'Dhrystones per Second:\s*([\d.]+)',s)
                if not cal:
                    if not rate:
                        raise ValueError('Dhrystone rate missing')
                    hz=int(sh('getconf CLK_TCK').strip())
                    aux=re.search(r'(?m)^\s*17\s+(\d+)$',(self.b.out/'A-kernel.txt').read_text())
                    if not aux or int(aux[1])!=hz:
                        raise ValueError('AT_CLKTCK mismatch')
                    values['dhrystones_s_adjusted']=float(rate[1])*hz/100
                    values['dhry_wall_runs_s']=n/(stop-start)
            elif name=='whet':
                if int(re.search(r'Loops:\s*(\d+)',s)[1])!=n:
                    raise ValueError('Whetstone count mismatch')
                internal=float(re.search(r'Duration:\s*([\d.]+) sec',s)[1])
                rate,scale=re.search(r'Whetstones:\s*([\d.]+) ([MK])IPS',s).groups()
                if not cal:
                    values['whetstone_mwips']=float(rate)/(1000 if scale=='K' else 1)
            else:
                values={x:float(re.search(r'(?m)^'+x+r'=([\d.]+)$',s)[1]) for x in MICRO}
        except (ValueError,TypeError,IndexError) as error:
            self.rows.append([label,name,n,start,stop,round(stop-start,2),rc,'INVALID'])
            if cal:
                raise RuntimeError(label+' '+str(error)) from error
            self.b.issue(label+' invalid result '+str(error))
            return stop-start
        for k,v in values.items():
            self.samples.setdefault(k,[]).append(v)
        self.rows.append([label,name,n,start,stop,round(stop-start,2),rc,'CAL' if cal else 'OK'])
        self.b.log(f'{label} wall={stop-start:.2f}s'+(' rates='+str(values) if values else ''))
        return internal if internal and name in ('coremark','whet') else stop-start

    def counts_ready(self):
        if self.counts.exists():
            return json.loads(self.counts.read_text())
        if self.b.args.board=='25':
            result={}
            for name,n,goal,step in [('coremark',1000,13.5,100),('dhry',5000000,7.5,10000),('whet',20000,7.5,100)]:
                elapsed=self.one(name,n,'E-cal-'+name,True)
                if not 0.03<elapsed<30:
                    raise RuntimeError('calibration failed '+name)
                result[name]=max(step,round(n*goal/elapsed/step)*step)
            tmp=self.counts.with_suffix('.tmp')
            tmp.write_text(json.dumps(result,sort_keys=True)+'\n')
            tmp.replace(self.counts)
            self.b.log('shared counts '+str(result))
            return result
        self.b.log('awaiting shared counts from .25 calibration')
        end=time.monotonic()+250
        while not self.counts.exists():
            if time.monotonic()>=end:
                raise RuntimeError('shared count receipt missing')
            time.sleep(2)
        return json.loads(self.counts.read_text())

    def save(self):
        for filename, header,rows in [
                ('E-runs.csv',['label','binary','count','start_uptime_s','stop_uptime_s','wall_s','rc','status'],self.rows),
                ('E-metrics.csv',['metric','n','min','median','max','r1','r2','r3','r4','r5'],
                 [[k,len(x),min(x),median(x),max(x),*x,*['']*(5-len(x))] for k,x in self.samples.items()])]:
            with (self.b.out/filename).open('w') as f:
                writer=csv.writer(f,lineterminator='\n')
                writer.writerow(header)
                writer.writerows(rows)

def run_bench(b, *, before_first=None, after_last=None):
    suite=Suite(b)
    try:
        suite.stage()
        counts=suite.counts_ready()
        if set(counts)!=set(NAMES)-{'micro'} or any(not isinstance(n,int) or n<=0 for n in counts.values()):
            raise RuntimeError('invalid shared input counts')
        b.save('E-counts',json.dumps(counts,sort_keys=True)+'\n')
        for name in NAMES:
            for i in range(1,6 if name=='micro' else 4):
                suite.one(name,counts.get(name,1),f'E-{name}{i}',
                          before=before_first if (name,i)==('coremark',1) else None,
                          after=after_last if (name,i)==('micro',5) else None)
        b.log('E complete')
    except Exception as e:
        b.issue('E stopped '+str(e))
        b.save('E-stop',str(e)+'\n')
    finally:
        suite.save()
