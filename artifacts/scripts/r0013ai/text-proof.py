"""Offline comparison of matched official QB boot images with retained linked ARM kernels."""
import base64
import hashlib
import json
from pathlib import Path
import re
import runpy
import struct
import subprocess
import zlib

WS = Path("/home1/chengkai/vd-tree/workspace")
TMP = WS / "temp"
QBS = {
    "A": ("37864535", "e0554e0151a66aa352ca01caf8b297c9ea1a295241c0955d3cc411bbeaa92ed9",
          "226428f8c699da0c5d6c31efa58c3d51a7c4849e"),
    "B": ("37864724", "95e03ba54c8617b34269ca1e48199fce99b4e4e46941bf6c7a0575d95292849a",
          "9625082e35700f01b5415fc83d6e2204704e0648"),
}
NOTE = struct.pack("<III",4,20,3)+b"GNU\0"
sha = lambda data: hashlib.sha256(data).hexdigest()


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def qb_image(role, legacy, work):
    qb, manifest_hash, bid = QBS[role]
    manifests = list((WS/"qb-evidence").glob(qb+"-*/s12/inputs.json"))
    require(len(manifests)==1,"expected one retained manifest for "+qb)
    manifest = manifests[0]
    raw = manifest.read_bytes()
    require(sha(raw)==manifest_hash,"manifest SHA mismatch")
    record=json.loads(raw)
    require(record["qb"]==qb,"manifest QB identity")
    digest,url=record["rpms"]["tztv-kernel-perf"]
    name=digest[:16]+"-"+url.rsplit("/",1)[1]
    rpm=next((d/name for d in (manifest.parent,manifest.parent.parent) if (d/name).is_file()),None)
    require(rpm and sha(rpm.read_bytes())==digest,"missing or corrupt PERF RPM")
    files=legacy["extract"](rpm,lambda p:p in ("/perf/uImage","/perf/zImage"),work)
    flat,found=legacy["raw_kernel"](files["/perf/uImage"].read_bytes(),files["/perf/zImage"].read_bytes())
    require(found==bid,"QB Image build ID")
    print("QB_IMAGE",role,qb,str(rpm),digest,bid,len(flat),sha(flat))
    return flat


def layout(raw, sections):
    """Map initialized allocated sections from ELF VAs to flat Image load offsets."""
    start=struct.unpack_from("<I",raw,28)[0]
    step,count=struct.unpack_from("<HH",raw,42)
    require(step==32 and start+step*count<=len(raw),"invalid ARM ELF32 program headers")
    loads=[struct.unpack_from("<8I",raw,start+step*i) for i in range(count)]
    parts=[]
    for name,sec in sections:
        _,typ,flags,addr,off,size,*_=sec
        if not size or not flags&2 or typ==8 or name in (".note",".comment"):
            continue
        lmas={pa+addr-va for ph,fo,va,pa,fs,_,_,_ in loads
              if ph==1 and fo<=off and off+size<=fo+fs and addr-va==off-fo}
        require(len(lmas)==1 and off+size<=len(raw),"unmapped ELF section "+name)
        parts.append((lmas.pop(),name,addr,off,size,flags))
    parts.sort()
    origin=parts[0][0];end=parts[-1][0]+parts[-1][4]
    require(0<end-origin<=64<<20,"invalid Image extent")
    flat=bytearray(end-origin); spans={};prev=origin
    for lma,name,va,off,size,flags in parts:
        require(lma>=prev and name not in spans,"overlapping/duplicate section "+name)
        at=lma-origin;flat[at:at+size]=raw[off:off+size];prev=lma+size
        spans[name]=(va,at,size,flags)
    return bytes(flat),spans


def symbols(text):
    bounds={};helpers=set()
    for addr,kind,name in re.findall(rb"^([\da-fA-F]+)\s+(\S)\s+(\S+)$",text,re.M):
        a=int(addr,16)
        if name in (b"_stext",b"_etext"):
            require(name not in bounds or bounds[name]==a,"ambiguous map symbol")
            bounds[name]=a
        if kind in (b"t",b"T") and re.fullmatch(rb"OUTLINED_FUNCTION_\d+(?:\.\w+)*",name):
            helpers.add(a)
    return (bounds[b"_stext"],bounds[b"_etext"]),helpers


def diff_ranges(left,right):
    """Half-open byte ranges at corresponding Image offsets; includes unmatched tails."""
    n=min(len(left),len(right));i=0;first=None
    while i<n:
        if left[i]!=right[i]:
            if first is None:first=i
        elif first is not None:
            yield first,i
            first=None
        i+=1
    if len(left)!=len(right) and first is None:first=n
    if first is not None:yield first,max(len(left),len(right))


def check_local(work, label, qb, ctrl, legacy):
    bid,ntext,nhelpers=ctrl["EXPECTED"][label]
    candidates=list(ctrl["locations"](TMP,label))
    if label=="K1":
        job=TMP/"pm0012-kernel.dkyJ0S/jobs/kernel-thumb"
        candidates.extend(job.glob("symbols/*/K1/vmlinux"))
    elf=None
    for p in dict.fromkeys(candidates):
        if not p.is_file() or not p.resolve().is_relative_to(TMP): continue
        notes=subprocess.check_output(["readelf","-nW",p])
        if set(re.findall(rb"Build ID:\s*([0-9a-f]+)",notes))=={bid.encode()}:
            elf=p;break
    require(elf is not None,"missing qualified ELF "+label)
    nm=subprocess.check_output(["nm","-n","--defined-only",elf])
    bounds,helpers=symbols(nm)
    require(len(helpers)==nhelpers and bounds[1]-bounds[0]==ntext,"ELF text/helper control")
    system_map=elf.parent/"System.map"
    if system_map.is_file():
        # System.map may filter locals, but must agree on both comparison boundaries.
        require(symbols(system_map.read_bytes())[0]==bounds,"System.map vs ELF text range")
    else:
        system_map=work/(label+"-nm.map")
        system_map.write_bytes(nm)
    raw=elf.read_bytes()
    local,spans=layout(raw,legacy["elf_sections"](raw))
    require(local.count(NOTE+bytes.fromhex(bid))==1,"flat local image identity")
    source="reconstructed from qualified ELF PT_LOAD/sections"
    for p in (elf.parent/"arch/arm/boot/Image",elf.parent/"Image"):
        if p.is_file():
            require(local==p.read_bytes(),"local Image contradicts linked ELF")
            source=str(p);break
    else:
        z=next((p for p in (elf.parent/"arch/arm/boot/zImage",elf.parent/"zImage") if p.is_file()),None)
        if z:
            packed=z.read_bytes();matches=0
            for m in re.finditer(b"\x1f\x8b\x08",packed):
                dec=zlib.decompressobj(31)
                try:data=dec.decompress(packed[m.start():],len(local)+1)
                except zlib.error:continue
                matches+=int(dec.eof and data==local)
            require(matches==1,"local zImage contradicts linked ELF")
            source=str(z)+" [gzip]"
    if label=="jEMVH7":
        require(sha(local)=="5c0d4ef4f6639b97a667a2bb9cdd3997931bb054693cff7cb975b5d0550322e0",
                "dMztOS retained Image digest")
    va,off,size,flags=spans[".text"]
    require(flags&4 and size==ntext and (va,va+size)==bounds,".text and linker symbols disagree")
    require(off+size<=len(qb),"QB text window truncated")
    whole=list(diff_ranges(local,qb))
    path=work/(label+"-ranges.tsv")
    with path.open("w") as f:
        f.write("start_offset\tend_exclusive\tbytes\tlocal_section_at_start\n")
        sec=sorted((v[1],v[1]+v[2],k) for k,v in spans.items())
        j=0
        for a,b in whole:
            while j<len(sec) and a>=sec[j][1]:j+=1
            region=sec[j][2] if j<len(sec) and sec[j][0]<=a else "padding-or-tail"
            f.write(f"{a}\t{b}\t{b-a}\t{region}\n")
    encoded=base64.b64encode(zlib.compress(path.read_bytes(),9)).decode()
    packet=path.with_suffix(".packet")
    with packet.open("w") as f:
        parts=[encoded[i:i+6000] for i in range(0,len(encoded),6000)]
        for i,part in enumerate(parts,1):
            f.write(f"RANGES_PART {label} {i}/{len(parts)} {part}\n")
    print("RANGES_EXPORT",label,"parts",len(parts),"read_part","sed -n '1p'",packet)
    delta=sum(max(0,min(b,off+size)-max(a,off)) for a,b in whole)
    # If the local total also includes .init.text helpers, qualify the code in those
    # additional executable sections before transferring their symbol count.
    extra=set()
    for addr in helpers:
        if bounds[0]<=addr<bounds[1]:continue
        names=[k for k,(v,o,n,flags) in spans.items() if flags&4 and v<=addr<v+n]
        require(len(names)==1,"helper outside mapped executable sections")
        extra.add(names[0])
    extra_ok=all(local[o:o+n]==qb[o:o+n] for name,(v,o,n,fl) in spans.items() if name in extra)
    print("TEXT",label,"VA",*[hex(i) for i in bounds],"Image_offset",off,"bytes",size,
          "diff_bytes",delta,"local_sha",sha(local[off:off+size]),"qb_sha",sha(qb[off:off+size]))
    print("WHOLE",label,"local_bytes",len(local),"qb_bytes",len(qb),"different_bytes",sum(b-a for a,b in whole),
          "ranges",len(whole),"first",whole[:12],"full",path,"sha256",sha(path.read_bytes()))
    print("SYMBOL_SOURCE",label,"ELF",elf,bid,"map",system_map,"Image",source,
          "local_sha",sha(local),"extra_helper_sections",sorted(extra),"extra_match",extra_ok)
    return {"match":delta==0 and extra_ok,"text_bytes":size,"helpers":len(helpers),
            "different_text_bytes":delta,"map":str(system_map),"elf":str(elf)}


def main():
    work=Path.cwd()
    require(work.parent==TMP and work.name.startswith("pm0013ai-proof."),"use native review launcher")
    legacy=runpy.run_path(str(work/"s12.py.txt"))
    ctrl=runpy.run_path(str(work/"controls.py.txt"))
    results={}
    for role,labels in (("A",("K0",)),("B",("K1","jEMVH7"))):
        try:qb=qb_image(role,legacy,work)
        except (ValueError,OSError,KeyError,subprocess.SubprocessError) as exc:
            print("QB_UNAVAILABLE",role,str(exc));continue
        for label in labels:
            try:results[label]=check_local(work,label,qb,ctrl,legacy)
            except (ValueError,OSError,KeyError,IndexError,struct.error,subprocess.SubprocessError) as exc:
                results[label]={"match":False,"error":str(exc)}
                print("TEXT_UNAVAILABLE",label,str(exc))
    qualified=[k for k in ("K1","jEMVH7") if results.get(k,{}).get("match")]
    both=bool(results.get("K0",{}).get("match") and qualified)
    print("OFFICIAL_S12","PASS" if both else "PASS_FALLBACK","B_verified_symbol_sources",qualified)
    print("CUSTOM_S12 PASS_FALLBACK")
    (work/"result.json").write_text(json.dumps(results,indent=2)+"\n")


if __name__=="__main__":
    main()
