"""Rev G deterministic local rip-up, reroute, move and library sync."""
import base64,gzip,json,re,sys,uuid
from pathlib import Path
root=Path(sys.argv[1]);hw=root/"hardware";pcb=hw/"PocketProbeX.kicad_pcb"
p=json.loads(gzip.decompress(base64.b64decode((Path(__file__).parent/"route_patch.b64").read_text())))
s=pcb.read_text();nets={name:int(i) for i,name in re.findall(r'^\(net (\d+) "([^"]+)"\)',s,re.M)}
layers=["F.Cu","In1.Cu","In2.Cu","In3.Cu","In4.Cu","B.Cu"]
def xy(a): return f"{100+a[0]:.4f} {75+a[1]:.4f}"
def uid(s):return uuid.uuid5(uuid.NAMESPACE_URL,"ppx-revg/"+s)
rt,rv=set(p["rt"]),set(p["rv"]);t=v=0;lines=[];ref=None
for line in s.splitlines():
    if line.startswith("(footprint "):
        m=re.match(r'\(footprint "PocketProbeX:([^"]+)"',line);ref=m.group(1) if m else None
    if ref in p["moves"] and line.startswith("(at "):
        line=re.sub(r'^\(at [^)]*\)',f'(at {xy(p["moves"][ref]["to"])})',line,count=1)
    if line.startswith("(segment "):
        i=t;t+=1
        if i in rt:continue
    if line.startswith("(via "):
        i=v;v+=1
        if i in rv:continue
    if line.startswith('(gr_text "CH1"') or line.startswith('(gr_text "LOGIC 8"'):
        continue
    line=line.replace("REV F /","REV G /")
    lines.append(line)
assert (t,v)==(3120,518),(t,v)
s="\n".join(lines)
pos=s.index("(zone ")
add=[]
for i,(n,l,a,b,w) in enumerate(p["at"]):
    add.append(f'(segment (start {xy(a)}) (end {xy(b)}) (width {w}) (layer "{layers[l]}") (net {nets[n]}) (uuid {uid("t"+str(i))}))')
for i,(n,a) in enumerate(p["av"]):
    add.append(f'(via (at {xy(a)}) (size 0.5) (drill 0.25) (layers "F.Cu" "B.Cu") (net {nets[n]}) (uuid {uid("v"+str(i))}))')
s=s[:pos]+"\n".join(add)+"\n"+s[pos:]
pcb.write_text(s+"\n")
# Fix source library symbol value, not ERC settings.
f=hw/"PocketProbeX.kicad_sym"
f.write_text(f.read_text().replace("0–24 V / 0.5 A","0-24 V / 0.5 A"))
# KiCad backside flip is y-mirroring here: canonical front footprint must be inverse of board instance.
# Only these mismatches were reported natively; symmetric geometries need no edit.
for ref in "C3 FB1 R2 D101 R6 R8 R9 R10 R11 R16 R26 R36 R77 R79 R82 J16 C41 R89 C43 D124 C47".split():
    f=hw/"PocketProbeX.pretty"/(ref+".kicad_mod")
    def flip(m):
        y=-float(m[3]);return f"({m[1]} {m[2]} {y:g}"
    f.write_text(re.sub(r'\((at|start|end) (-?[\d.]+) (-?[\d.]+)',flip,f.read_text()))
# Update geometry source so package records same physical coordinates.
val=root/"validation"
placement=json.loads((val/"placement.json").read_text())
for item in placement["parts"]:
    if item["ref"] in p["moves"]:
        item["x"],item["y"]=p["moves"][item["ref"]]["to"]
        for pad in item["pads"]:pad["x"],pad["y"]=item["x"]+pad["dx"],item["y"]+pad["dy"]
(val/"placement.json").write_text(json.dumps(placement))
route=json.loads((val/"final_route.json").read_text())
t=[a for i,a in enumerate(route["tracks"]) if i not in rt]
w=[a for i,a in enumerate(route["track_widths_mm"]) if i not in rt]
v=[a for i,a in enumerate(route["vias"]) if i not in rv]
for n,l,a,b,ww in p["at"]:t.append([n,l,a,b]);w.append(ww)
v+=p["av"]
route.update(tracks=t,track_widths_mm=w,vias=v)
(val/"final_route.json").write_text(json.dumps(route))
(val/"rev_g_changes.json").write_text(json.dumps({"removed_tracks":len(rt),"added_tracks":len(p["at"]),"removed_vias":len(rv),"added_vias":len(p["av"]),"moves":p["moves"],"native_check_required":True},indent=2))
print("Rev G",len(t),"tracks",len(v),"vias; three passives relocated")
