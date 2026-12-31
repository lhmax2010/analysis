"""Use decoder/input dimensions, never frame-buffer or output geometry."""
import json
from pathlib import Path
import re

CLOCK=re.compile(r'^\[\s*(\d+\.\d+)\]')
INPUT=re.compile(r'InHRes\((\d+)\),\s*InVRes\((\d+)\)',re.I)
FRAME=re.compile(r'cur_frame\((\d+)[:x,](\d+)\)',re.I)
PAIR=re.compile(r'(?i)(?<!\d)([1-9]\d{2,4})\s*[x×:]\s*([1-9]\d{2,4})(?!\d)')
W_H=re.compile(r'(?i)\b(?:pic[_ -]?)?width\s*[(:=]\s*(\d{3,5})\)?\s*[, ]+\s*(?:pic[_ -]?)?height\s*[(:=]\s*(\d{3,5})')


def dimensions(line):
    if not re.search(r'(?i)SOC_VDEC|V4L2|SOC_DRM_VIDEO|cobalt|av1|vp9|decoder',line):
        return None
    got=INPUT.search(line)
    if got and 'SOC_DRM_VIDEO' in line:
        return (int(got[1]),int(got[2])), 'video-plane input'
    got=FRAME.search(line)
    if got and 'SOC_DRM_VIDEO' in line and re.search(r'(?i)src:MM|video',line):
        return (int(got[1]),int(got[2])), 'current input frame'
    if re.search(r'(?i)SOC_VDEC|V4L2|av1|vp9|decoder',line):
        # Restrict generic WxH to explicit codec/decoder format lines.
        if not re.search(r'(?i)key.?frame|resolution|pic.?width|video.?info|source.?change|width.*height',line):
            return None
        got=W_H.search(line) or PAIR.search(line)
        if got:
            return (int(got[1]),int(got[2])), 'decoder format'
    return None


def assess(folder):
    baseline=json.loads((folder/'baseline.json').read_text())
    anchor=json.loads((folder/'playback-anchor.json').read_text())
    lower=baseline['uptime_s']
    published=[]
    states={}
    for target in range(30,301,30):
        name=f'T{target:03d}'
        local=[]
        for source in ('kernel','dlog'):
            path=folder/'playback'/f'{name}-decoder-{source}.txt'
            if not path.is_file():
                continue
            for line in path.read_text(errors='replace').splitlines():
                record=dimensions(line)
                if record is None:
                    continue
                when=CLOCK.match(line)
                if source=='kernel' and (not when or float(when[1])<lower):
                    continue
                size,kind=record
                item=dict(target_s=target,source=source,dims=list(size),kind=kind,
                          uptime_s=float(when[1]) if when else None,line=line)
                local.append(item)
                published.append(item)
        valid_ts=[item for item in local if item['uptime_s'] is not None]
        if valid_ts:
            latest=max(valid_ts,key=lambda item:item['uptime_s'])
            states[str(target)]=latest
    confirmed=[row for row in published if row['dims']==[3840,2160]
               and (row['source']=='kernel' or row['kind']=='decoder format')]
    last=states[str(max(map(int,states)))] if states else None
    all_recent=[item['dims'] for item in states.values()]
    # A 2160p output rectangle alone is never an input-size receipt.
    result='verified 3840x2160' if confirmed and (not last or last['dims']==[3840,2160]) and all(
        size==[3840,2160] for size in all_recent) else 'unverified for 4K'
    return dict(result=result,t0_uptime_s=lower,anchor_uptime_s=anchor['board_uptime_s'],
                latest_kernel_by_sample=states,confirmed_rows=confirmed,all_size_observations=published)
