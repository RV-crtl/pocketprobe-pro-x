"""Rev I: rounded profile, measured route consolidation, clearance-checked artwork."""
import sys,re,json,math,uuid,collections
from pathlib import Path
from shapely.geometry import Point,LineString,box
from shapely.ops import unary_union
from shapely.strtree import STRtree
root=Path(sys.argv[1]);hw=root/'hardware';pcb=hw/'PocketProbeX.kicad_pcb';s=pcb.read_text()
def blocks(tag,t=s,d=1):
 i='\t'*d
 return list(re.finditer(r'(?ms)^'+i+r'\('+tag+r'(?=\s).*?^'+i+r'\)\n',t))
def f(t,n):return re.search(r'\('+n+r' ([^)]*)\)',t)[1]
def xy(t,n):return tuple(map(float,f(t,n).split()[:2]))
def uid(t):return str(uuid.uuid5(uuid.NAMESPACE_URL,'ppx-revi/'+t))
def fmt(a):return ' '.join(f'{v:.6f}' for v in a)
def prim(tag,body,l,w):
 return f'\t({tag} {body} (stroke (width {w}) (type default)) (layer "{l}") (uuid "{uid(tag+body+l)}"))\n'
def line(a,b,l,w=.18):return prim('gr_line',f'(start {fmt(a)}) (end {fmt(b)})',l,w)
def arc(a,m,b,l,w=.05):return prim('gr_arc',f'(start {fmt(a)}) (mid {fmt(m)}) (end {fmt(b)})',l,w)
R=5.;k=R*(1-1/math.sqrt(2));e='Edge.Cuts'
outline=[line((105,75),(191,75),e,.05),arc((191,75),(196-k,75+k),(196,80),e),line((196,80),(196,154),e,.05),arc((196,154),(196-k,159-k),(191,159),e),line((191,159),(105,159),e,.05),arc((105,159),(100+k,159-k),(100,154),e),line((100,154),(100,80),e,.05),arc((100,80),(100+k,75+k),(105,75),e)]
profile=box(105,80,191,154).buffer(R,quad_segs=64)
old=[m for m in blocks('gr_rect') if '"Edge.Cuts"' in m[0]]
assert len(old)==1 and xy(old[0][0],'start')==(100,75) and xy(old[0][0],'end')==(196,159)
L=['F.Cu','In1.Cu','In2.Cu','In3.Cu','In4.Cu','B.Cu'];pads=[];body=[[],[]];vias=[];tr=[]
for m in blocks('footprint'):
 t=m[0];a=xy(t,'at');side=0 if f(t,'layer')=='"F.Cu"' else 1
 ang=f(t,'at').split();assert len(ang)==2 or float(ang[2])==0
 for p in blocks('pad',t,2):
  z=p[0];q=xy(z,'at');q=(a[0]+q[0],a[1]+q[1]);w,h=xy(z,'size')
  g=box(q[0]-w/2,q[1]-h/2,q[0]+w/2,q[1]+h/2)
  ls=range(6) if '"*.Cu"' in z or '"F&B.Cu"' in z else [0 if '"F.Cu"' in z else 5]
  n=re.search(r'\(net "([^"]+)"\)',z);n=n[1] if n else None
  if 'np_thru_hole circle' in z:g=Point(q).buffer(w/2)
  pads.append((n,tuple(ls),q,g))
 for p in blocks('fp_rect',t,2):
  z=p[0]
  if '.Fab"' not in z:continue
  c,d=xy(z,'start'),xy(z,'end')
  body[side].append(box(min(c[0],d[0])+a[0],min(c[1],d[1])+a[1],max(c[0],d[0])+a[0],max(c[1],d[1])+a[1]))
for m in blocks('via'):
 t=m[0];vias.append((f(t,'net').strip('"'),xy(t,'at'),float(f(t,'size'))))
for m in blocks('segment'):
 t=m[0];tr.append((f(t,'net').strip('"'),f(t,'layer').strip('"'),xy(t,'start'),xy(t,'end'),float(f(t,'width')),t))
assert len(tr)>3000
before=sum(math.dist(a,b) for n,l,a,b,w,t in tr)
terms=collections.defaultdict(set);G=collections.defaultdict(dict)
for n,ls,a,g in pads:
 for l in ls:terms[(n,L[l])].add(a)
for n,a,w in vias:
 for l in L:terms[(n,l)].add(a)
for i,(n,l,a,b,w,t) in enumerate(tr):G[(n,l)][i]=(a,b,w)
def adjlist(g):
 adj=collections.defaultdict(set)
 for i,(a,b,w) in g.items():adj[a].add(i);adj[b].add(i)
 return adj
def replace(g,adj,i,j,a,c,w,k):
 for h in (i,j):
  A,B,_=g.pop(h);adj[A].discard(h);adj[B].discard(h)
 g[k]=(a,c,w);adj[a].add(k);adj[c].add(k)
merges=0
for key,g in G.items():
 adj=adjlist(g);q=collections.deque(adj);k=max(g,default=0)+1
 while q:
  p=q.popleft();ids=adj[p]
  if len(ids)!=2 or p in terms[key]:continue
  i,j=sorted(ids);a,b,w=g[i];c,d,v=g[j]
  if w!=v:continue
  a=b if a==p else a;c=d if c==p else c
  if a==c:continue
  u=(a[0]-p[0],a[1]-p[1]);v=(c[0]-p[0],c[1]-p[1])
  if abs(u[0]*v[1]-u[1]*v[0])>1e-8 or u[0]*v[0]+u[1]*v[1]>=0:continue
  replace(g,adj,i,j,a,c,w,k);k+=1;merges+=1;q.extend([a,c])
# Shorten only low-speed control nets; no change to RF, analogue, clock, USB, power or ground.
low={'CAPTURE_KEY','KEY_BACK','KEY_OK','KEY_NEXT','KEY_PREV','ESP_BOOT','ESP_EN','STM_RESET','STM_BOOT','LED_STM','HOST_EN','HOST_FAULT','CAN_STBY','OHM_EN','OUT_ENABLE','AFE_ENABLE','UART_OE','PWM_OE','RS_DIR'}
shortcuts=0
for key in sorted(G):
 n,l=key
 if n not in low or 'merge-only' in sys.argv:continue
 li=L.index(l);g=G[key]
 foreign=[p for m,ls,a,p in pads if li in ls and m!=n]+[Point(a).buffer(w/2) for m,a,w in vias if m!=n]
 foreign += [LineString([a,b]).buffer(w/2) for (m,ll),gg in G.items() if m!=n and ll==l for a,b,w in gg.values()]
 tree=STRtree(foreign);adj=adjlist(g);idx=max(g,default=0)+1
 occupied=[p for m,ls,a,p in pads if li in ls and m==n]+[Point(a).buffer(w/2) for m,a,w in vias if m==n]
 for p in sorted(adj):
  ids=adj[p]
  if len(ids)!=2 or p in terms[key]:continue
  i,j=sorted(ids);a,b,w=g[i];c,d,v=g[j]
  if w!=v:continue
  a=b if a==p else a;c=d if c==p else c
  oldlen=math.dist(a,p)+math.dist(p,c);newlen=math.dist(a,c)
  if newlen<.2 or oldlen-newlen<.07 or oldlen>9:continue
  dx,dy=abs(a[0]-c[0]),abs(a[1]-c[1])
  if min(dx,dy)>1e-6 and abs(dx-dy)>1e-6:continue
  new=LineString([a,c]).buffer(w/2)
  if not profile.buffer(-.55).covers(new):continue
  if any(new.distance(foreign[k])<.15 for k in tree.query(new.buffer(.15))):continue
  lost=unary_union([LineString([a,p]).buffer(w/2),LineString([p,c]).buffer(w/2)]).difference(new.buffer(1e-7))
  if any(lost.intersects(q) for q in occupied):continue
  if any(lost.intersects(LineString([aa,bb]).buffer(ww/2)) for h,(aa,bb,ww) in g.items() if h not in (i,j)):continue
  replace(g,adj,i,j,a,c,w,idx);idx+=1;shortcuts+=1
after=sum(math.dist(a,b) for g in G.values() for a,b,w in g.values())
original={(n,l,a,b,w):t for n,l,a,b,w,t in tr};newtracks=[]
for (n,l),g in sorted(G.items()):
 for a,b,w in g.values():
  t=original.get((n,l,a,b,w)) or original.get((n,l,b,a,w))
  if not t:t=f'\t(segment (start {fmt(a)}) (end {fmt(b)}) (width {w}) (layer "{l}") (net {json.dumps(n)}) (uuid "{uid(str((n,l,a,b,w)))}"))\n'
  newtracks.append(t)
obs=[list(body[0]),list(body[1])]
for n,ls,a,g in pads:
 for side,li in enumerate((0,5)):
  if li in ls:obs[side].append(g.buffer(.35))
def textbound(t,a,z):
 w=len(t)*z*.83+.6;h=z*1.4+.5
 return box(a[0]-w/2,a[1]-h/2,a[0]+w/2,a[1]+h/2)
for m in blocks('gr_text'):
 t=m[0];side=1 if '"B.SilkS"' in t else 0
 label=re.match(r'\s*\(gr_text "([^"]+)"',t)[1];a=xy(t,'at');z=xy(t,'size')[0]
 obs[side].append(textbound(label,a,z))
art=[];accepted=[]
def safe(g,d):return profile.buffer(-.65).covers(g) and not any(g.intersects(h) for h in obs[d])
def label(t,a,z,d):
 g=textbound(t,a,z)
 if not safe(g,d):return False
 layer=['F.SilkS','B.SilkS'][d];mirror=' (justify mirror)' if d else ''
 art.append(f'\t(gr_text {json.dumps(t)} (at {fmt(a)} 0) (layer "{layer}") (uuid "{uid(t+str(a)+layer)}") (effects (font (size {z} {z}) (thickness .15)){mirror}))\n')
 obs[d].append(g);accepted.append(t);return True
def mark(t,x,y,z,d,dx,dy):
 for i,j in [(0,0),(dx,0),(-dx,0),(0,dy),(0,-dy),(dx,dy),(-dx,dy)]:
  if label(t,(x+i,y+j),z,d):return
def path(points,d,w=.18):
 g=LineString(points).buffer(w/2+.25)
 if not safe(g,d):return
 art.extend(line(a,b,['F.SilkS','B.SilkS'][d],w) for a,b in zip(points,points[1:]));obs[d].append(g)
for a in [
 ('5V IN',139,83,.8,0,2,2),('USB HOST',150,89,.8,0,2,1.5),('UART / I2C',148,146,.75,1,2,2),
 ('ANALOG',112,102,.9,0,0,2),('CONTROL',148,140,.8,1,2,2),('STM32 / ESP32',126,94,.9,1,2,2),
 ('SERVICE',175,135,1.,1,0,1.5),('REGULATED 5V ONLY',153,124,.8,1,3,2),
 ('PPX',110,140,2.4,0,2,2),('FIELD LAB',110,144,.85,0,2,2),('01 / ANALOG',110,148,.8,0,2,1),
 ('02 / DIGITAL',186,139,.9,0,2,2),('03 / BUS I/O',186,143,.9,0,2,2),('PRO X',183,149,1.5,0,2,2),
 ('REV I',128,137,1.5,1,2,2),('6 LAYER',128,141,.9,1,2,2),('DESIGN PROTOTYPE',128,145,.85,1,2,2),
 ('SIGNAL / MEASURE / DEBUG',179,128,.8,1,2,2),('LOGIC',187,104,.9,0,2,1.5),
 ('CH1',103,102,.8,1,2,1.5),('CH2',103,110,.8,1,2,1.5),('5V',139,84,.8,1,2,1.5)]:mark(*a)
for d,pts,w in [
 (0,[(105,136),(105,132),(111,132)],.28),(0,[(105,146),(105,150),(111,150)],.28),
 (0,[(180,136),(180,132),(190,132),(192,134)],.28),(0,[(192,145),(192,151),(184,151)],.28),
 (0,[(115,137),(117,137),(117,140),(119,140),(119,135),(121,135)],.25),
 (0,[(134,135.5),(131,135.5),(129.5,137)],.22),(0,[(164,135.5),(167,135.5),(168.5,137)],.22),
 (1,[(111,132),(115,132),(117,134),(141,134)],.28),(1,[(111,149),(115,149),(117,147),(141,147)],.28),
 (1,[(110,137),(114,137),(114,141),(119,141),(119,136),(124,136)],.25),
 (1,[(170,126),(174,126),(174,122),(178,122),(178,130),(182,130),(182,124),(188,124)],.28),
 (1,[(161,148),(165,148),(167,150),(189,150)],.22),(1,[(161,153),(166,153),(168,151),(189,151)],.22),
 (1,[(109,90),(109,96),(111,98)],.22),(0,[(182,98),(190,98),(192,100)],.22),(0,[(108,154),(106,152),(106,149)],.2)]:path(pts,d,w)
for x in range(106,192,2):path([(x,157.3),(x,158.0)],0,.15)
for y in range(80,153,3):path([(194.5,y),(195.1,y)],1,.15)
s=s.replace('REV H | FIELD INSTRUMENT','REV I | FIELD INSTRUMENT')
# Correct model variable escaping, without changing the geometry.
var='$'+'{KIPRJMOD}'
for fp in [pcb]+list((hw/'PocketProbeX.pretty').glob('*.kicad_mod')):
 t=s if fp==pcb else fp.read_text()
 t=t.replace(chr(92)*2+var,var).replace(chr(92)+var,var)
 if fp==pcb:s=t
 else:fp.write_text(t)
s=re.sub(r'(?ms)^\t\(gr_rect\n.*?^\t\)\n',lambda m:'' if '"Edge.Cuts"' in m[0] else m[0],s)
s=re.sub(r'(?ms)^\t\(segment\n.*?^\t\)\n','',s)
s=s.rstrip()[:-1]+'\n'+''.join(outline)+''.join(art)+''.join(newtracks)+')\n'
pcb.write_text(s)
for fp in hw.glob('*.kicad_sch'):fp.write_text(fp.read_text().replace('(rev "H")','(rev "I")'))
report={'revision':'I','board_envelope_mm':[96,84],'corner_radius_mm':R,'board_area_before_mm2':96*84,'board_area_after_mm2':round(96*84-(4-math.pi)*R*R,3),'tracks_before':len(tr),'tracks_after':len(newtracks),'collinear_merges':merges,'low_speed_shortcuts':shortcuts,'track_length_before_mm':round(before,3),'track_length_after_mm':round(after,3),'shortening_mm':round(before-after,3),'vias_before':len(vias),'vias_after':len(vias),'component_positions_changed':0,'artwork_objects_added':len(art),'added_labels':accepted,'rule_changes':False}
out=root/'validation/revi';out.mkdir(parents=True,exist_ok=True);(out/'optimization.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report,indent=2))
