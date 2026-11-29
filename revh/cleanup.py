"""Native geometry repair. No rule exclusions or severity changes."""
import sys,json,subprocess,collections,re,math
from pathlib import Path
p=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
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
for i in range(8):
 r=native(i)
 ids={str(it.get('uuid','')).lower() for v in r['violations'] if v['type'] in ('track_dangling','via_dangling') for it in v.get('items',[]) if it.get('description','').startswith(('Track ','Via '))}
 if not ids:break
 old=p.read_text()
 n=remove(ids)
 print('removed',n,'native-identified orphan copper items',flush=True)
 if not n:break
(out/'drc.json').write_text(json.dumps(r,indent=2))
subprocess.run(['kicad-cli','pcb','drc','--refill-zones','--save-board','--schematic-parity','-o',str(out/'drc.rpt'),str(p)],check=True)
print((out/'drc.rpt').read_text())
