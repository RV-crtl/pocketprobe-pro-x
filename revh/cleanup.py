import sys,json,subprocess,collections
from pathlib import Path
import pcbnew
p=Path(sys.argv[1]);out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
for i in range(16):
 f=out/'drc.json'
 cmd=['kicad-cli','pcb','drc','--format','json','--refill-zones','--save-board','--schematic-parity','-o',str(f),str(p)]
 subprocess.run(cmd,check=True);r=json.loads(f.read_text());viol=r.get('violations',[])
 print('PASS',i,'violations',dict(collections.Counter(v['type'] for v in viol)),'unconnected',len(r.get('unconnected_items',[])),'parity',len(r.get('schematic_parity',[])),flush=True)
 # Remove only native-identified orphan tracks/vias; no DRC exclusions.
 ids={str(it.get('uuid','')).lower() for v in viol if v['type'] in ('track_dangling','via_dangling') for it in v.get('items',[])}
 if not ids:break
 board=pcbnew.LoadBoard(str(p));removed=0
 for t in list(board.GetTracks()):
  if t.m_Uuid.AsString().lower() in ids:board.Remove(t);removed+=1
 print('removed native orphan copper',removed,flush=True)
 if not removed:break
 pcbnew.SaveBoard(str(p),board)
subprocess.run(['kicad-cli','pcb','drc','--refill-zones','--save-board','--schematic-parity','--exit-code-violations','-o',str(out/'drc.rpt'),str(p)])
