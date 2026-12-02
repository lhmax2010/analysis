"""Use the reviewed 0013ai report with PM's two scheduler replacement metrics."""
from pathlib import Path
import hashlib
import runpy
import sys

parser=Path(sys.argv.pop(1))
if hashlib.sha256(parser.read_bytes()).hexdigest()!='30cfbbc11c00d3c5ef6fe47a82a03096757867f40f70c97d59eba20010118394':
    sys.exit('Unexpected report file')
api=runpy.run_path(str(parser))
api['METRICS'].pop('sched_s')
api['METRICS'].update(syscall_s='perf',pipe_s='perf')
api['main']()
