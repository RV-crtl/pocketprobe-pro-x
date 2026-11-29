"""Apply auditable Rev F review changes to the checksum-verified Rev E archive."""
import json, re, sys, shutil
from pathlib import Path
root=Path(sys.argv[1])
hw=root/"hardware"
pcb=hw/"PocketProbeX.kicad_pcb"
s=pcb.read_text()
nc={"J2":{"A8":"SBU1","B8":"SBU2"},"U1":{"EN":"","PG":""},"U3":{"3":"PC14","4":"PC15","56":"PB3"},"U5":{"2":"ALERT"},"U12":{"15":"IO3","16":"IO46","24":"IO47","25":"IO48","26":"IO45","28":"IO35","29":"IO36","30":"IO37"},"U13":{"J2.4":"NC"}}
names={}; n=149
for ref,pins in nc.items():
    for pin,signal in pins.items():
        n+=1
        names[(ref,pin)]=(n,f"unconnected-({ref}-"+(signal+"-" if signal else "")+f"Pad{pin})")
lines=[]; ref=None; done=set()
for line in s.splitlines():
    if line.startswith("(footprint "): ref=None
    m=re.search(r'\(fp_text reference "([^"]+)"',line)
    if m: ref=m.group(1)
    m=re.match(r'\s*\(pad "([^"]+)"',line)
    if m and (ref,m.group(1)) in names:
        key=(ref,m.group(1)); assert "(net " not in line, key
        number,name=names[key]
        line=line.rstrip()[:-1]+f' (net {number} "{name}"))'
        done.add(key)
    if ref=="J9" and '(fp_text value ' in line:
        line=line.replace(r"0\u201324 V / 0.5 A","0-24 V / 0.5 A")
    # Remove undersized internal reference labels, keep functional labels where they fit.
    if line.startswith('(gr_text '):
        if re.search(r'\(size 0\.62 0\.62\)',line):
            if line.endswith(')))))'): lines.append(')')
            continue
        if '(layer "B.SilkS")' in line and ('PocketProbe' in line or 'POCKETPROBE' in line):
            continue
        line=line.replace('(size 0.65 0.65)','(size 0.8 0.8)').replace('(size 0.75 0.75)','(size 0.8 0.8)').replace('REV E /','REV F /')
    lines.append(line)
assert len(done)==17, (len(done),done)
s="\n".join(lines)+"\n"
pos=s.index("(footprint ")
s=s[:pos]+''.join(f'(net {i} "{name}")\n' for i,name in names.values())+s[pos:]
pcb.write_text(s)
# Normalize the current-input value to match both representations.
for f in hw.glob("*.kicad_sch"):
    text=f.read_text()
    new=text.replace(r"0\u201324 V / 0.5 A","0-24 V / 0.5 A").replace("0–24 V / 0.5 A","0-24 V / 0.5 A")
    if new!=text: f.write_text(new)
pro=hw/"PocketProbeX.kicad_pro"
j=json.loads(pro.read_text())
j["board"]["design_settings"]["rules"]["min_through_hole_diameter"]=0.25
j["net_settings"]={"meta":{"version":4},"classes":[{"name":"Default","clearance":0.13,"track_width":0.15,"via_diameter":0.5,"via_drill":0.25,"microvia_diameter":0.3,"microvia_drill":0.1,"pcb_color":"rgba(0, 0, 0, 0.000)","schematic_color":"rgba(0, 0, 0, 0.000)","wire_width":6,"bus_width":12}],"net_colors":None,"netclass_assignments":None,"netclass_patterns":[]}
pro.write_text(json.dumps(j,indent=2)+"\n")
# Face-mounted display aperture: concept, to be matched against actual panel.
scad=root/"mechanical/enclosure_concept.scad"
s=scad.read_text().replace("Rev E concept","Rev F review concept").replace("translate([18,6,-1])cube([51,34,5]);","translate([31.5,8.5,-1])cube([29,29,5]);")
scad.write_text(s)
for name in ["ppx_ui.h","ppx_ui.c","test_ui.c"]:
    shutil.copy(Path(__file__).parent/name, root/("tests" if name.startswith("test") else "firmware")/name)
shutil.copy(Path(__file__).parent/"REVIEW.md",root/"docs/REV_F_REVIEW.md")
print("Applied 17 intentional NC assignments; normalized J9 value; provisional netclass; front display aperture and silk cleanup.")
