"""Native geometry repair. No rule exclusions or severity changes."""
import sys,json,subprocess,collections,re,math
from pathlib import Path
p=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
# Rev H pre-native board and footprint are both legacy one-line pad records.
# Shorten ONLY the peg-facing end of four coincident GND lands, preserving the opposite toe.
for f in [p,p.parent/'PocketProbeX.pretty/J2.kicad_mod']:
 s=f.read_text()
 pattern=r'(\(pad "(?:A1|A12|B1|B12)" smd roundrect \(at )-3\.68 ([+-]?3\.2)\) \(size 1\.15 0\.6\)'
 s,n=re.subn(pattern,r'\g<1>-3.74 \2) (size 1.03 0.6)',s)
 assert n==4,(f,n)
 f.write_text(s)
# The battery connector already has a plated GND barrel: delete its colliding redundant via.
s=p.read_text()
s,n=re.subn(r'(?m)^\(via \(at 155\.3000 115\.0000\) [^\n]*\)\n','',s)
if n==0:s,n=re.subn(r'(?m)^\(via \(at 155\.3(?:0*)? 115(?:\.0*)?\) [^\n]*\)\n','',s)
assert n==1,n
p.write_text(s)
def native(i):
 f=out/('pass_%02d.json'%i)
 subprocess.run(['kicad-cli','pcb','drc','--format','json','--refill-zones','--save-board','--schematic-parity','-o',str(f),str(p)],check=True)
 r=json.loads(f.read_text())
 print('PASS',i,'violations',dict(collections.Counter(v['type'] for v in r['violations'])),'unconnected',len(r['unconnected_items']),'parity',len(r['schematic_parity']),flush=True)
 return r
# Parse native-written top-level copper blocks, deleting only native-identified orphan UUIDs.
# No in-process SWIG reload; avoid KiCad 10 object lifetime bug.
def remove(ids):
 s=p.read_text()
 def edit(m):
  u=re.search(r'\(uuid "([^"]+)"\)',m[0])
  return '' if u and u[1].lower() in ids else m[0]
 result,n=re.subn(r'(?ms)^\t\((?:segment|via)\n.*?^\t\)\n',edit,s)
 removed=s.count('\n\t(segment\n')+s.count('\n\t(via\n')-result.count('\n\t(segment\n')-result.count('\n\t(via\n')
 p.write_text(result);return removed
for i in range(24):
 r=native(i)
 ids={str(it.get('uuid','')).lower() for v in r['violations'] if v['type'] in ('track_dangling','via_dangling') for it in v.get('items',[]) if it.get('description','').startswith(('Track ','Via '))}
 if not ids:break
 n=remove(ids)
 print('removed',n,'native-identified orphan copper items',flush=True)
 if not n:break
(out/'drc.json').write_text(json.dumps(r,indent=2))
subprocess.run(['kicad-cli','pcb','drc','--refill-zones','--save-board','--schematic-parity','-o',str(out/'drc.rpt'),str(p)],check=True)
print((out/'drc.rpt').read_text())
