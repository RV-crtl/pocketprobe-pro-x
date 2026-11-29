"""Rebuild explicit same-net junctions on the 16 affected nets, retaining the native clearance profile."""
import re,math,json,collections,uuid,sys
from pathlib import Path
import networkx as nx
from shapely.geometry import Point,LineString,box
from shapely.ops import nearest_points
from shapely.strtree import STRtree
from itertools import combinations
P=Path(sys.argv[1]);s=P.read_text()
L=['F.Cu','In1.Cu','In2.Cu','In3.Cu','In4.Cu','B.Cu']
names={int(n):v for n,v in re.findall(r'^\(net (\d+) "([^"]+)"\)',s,re.M)};netid={v:n for n,v in names.items()}
problem={netid[n] for n in 'CAN_H DAC_OUT DIG1 DIG3 DIG6 GND I_IN KEY_BACK KEY_OK PC_DM PC_DP PER_MOSI RS_A RS_RX UART_OUT USB_PC_VBUS'.split()}
# Correct the hole conflicts before graph normalization, in both board and library.
for f in [P,P.parent/'PocketProbeX.pretty/J2.kicad_mod']:
 t=f.read_text()
 t,k=re.subn(r'(\(pad "(?:A1|A12|B1|B12)" smd roundrect \(at )-3\.68 ([+-]?3\.2)\) \(size 1\.15 0\.6\)',r'\g<1>-3.74 \2) (size 1.03 0.6)',t)
 assert k==4,(f,k);f.write_text(t)
s=P.read_text();s,k=re.subn(r'(?m)^\(via \(at 155\.3(?:0*)? 115(?:\.0*)?\) [^\n]*\)\n','',s);assert k==1,k
def val(line,tag):return re.search(r'\('+tag+r' ([^)]*)\)',line)[1]
def xy(line,tag):return tuple(map(float,val(line,tag).split()[:2]))
def pt(a):return Point(a)
def rnd(a):return tuple(round(x,6) for x in a)
T=[];V=[];D=[];fp=None;ref=None
for ln in s.splitlines():
 if ln.startswith('(footprint '):
  m=re.match(r'\(footprint "PocketProbeX:([^"]+)"',ln);ref=m[1] if m else None;fp=None
 if ref and ln.startswith('(at '):fp=xy(ln,'at')
 if ref and fp and ln.startswith('(pad '):
  m=re.match(r'\(pad "([^"]*)" (\S+) (\S+)',ln);n=re.search(r'\(net (\d+)',ln);n=int(n[1]) if n else -1
  a=xy(ln,'at');a=(fp[0]+a[0],fp[1]+a[1]);w,h=xy(ln,'size');x,y=a;typ=m[2];shape=m[3];ls=list(range(6)) if typ!='smd' else [0 if '"F.Cu"' in ln else 5]
  if shape=='circle':g=pt(a).buffer(w/2)
  elif shape in ('oval','roundrect'):
   r=min(w,h)/2 if shape=='oval' else min(w,h)*float(val(ln,'roundrect_rratio'))
   if abs(w-2*r)<1e-9 and abs(h-2*r)<1e-9:g=pt(a).buffer(r)
   elif abs(w-2*r)<1e-9:g=LineString([(x,y-h/2+r),(x,y+h/2-r)]).buffer(r)
   elif abs(h-2*r)<1e-9:g=LineString([(x-w/2+r,y),(x+w/2-r,y)]).buffer(r)
   else:g=box(x-w/2+r,y-h/2+r,x+w/2-r,y+h/2-r).buffer(r)
  else:g=box(x-w/2,y-h/2,x+w/2,y+h/2)
  D.append((n,ls,a,g,ref+'.'+m[1]))
 if ln.startswith('(segment '):T.append((int(val(ln,'net')),L.index(val(ln,'layer').strip('"')),xy(ln,'start'),xy(ln,'end'),float(val(ln,'width')),val(ln,'uuid'),ln))
 if ln.startswith('(via '):V.append((int(val(ln,'net')),xy(ln,'at'),float(val(ln,'size')),val(ln,'uuid'),ln))
result={};report={}
for n in sorted(problem):
 tracks=[(l,a,b,w,u) for m,l,a,b,w,u,ln in T if m==n];vias=[(a,w,u) for m,a,w,u,ln in V if m==n];pads=[(ls,a,g,k) for m,ls,a,g,k in D if m==n]
 graph=nx.Graph();plane=n in (1,68);rootnode=('plane',);terminals=set();splits=[{rnd(a),rnd(b)} for l,a,b,w,u in tracks]
 lines=[LineString([a,b]) for l,a,b,w,u in tracks];polys=[l.buffer(w/2) for l,(_,a,b,w,u) in zip(lines,tracks)];bridges=[]
 def node(l,a):return (l,*rnd(a))
 def edge(l,a,b,w):
  if rnd(a)==rnd(b):return
  A,B=node(l,a),node(l,b)
  if graph.has_edge(A,B):graph[A][B]['width']=max(w,graph[A][B]['width'])
  else:graph.add_edge(A,B,width=w,kind='track')
 def project(i,p):
  q=rnd(lines[i].interpolate(lines[i].project(pt(p))).coords[0]);splits[i].add(q);return q
 for i,j in combinations(range(len(tracks)),2):
  l,a,b,w,u=tracks[i];l2,c,d,w2,u2=tracks[j]
  if l!=l2 or not polys[i].intersects(polys[j]):continue
  A,B=nearest_points(lines[i],lines[j]);q,r=rnd(A.coords[0]),rnd(B.coords[0]);splits[i].add(q);splits[j].add(r)
  if q!=r:bridges.append((l,q,r,min(w,w2)))
  for jx,xx in [(i,c),(i,d),(j,a),(j,b)]:
   if lines[jx].distance(pt(xx))<1e-7:splits[jx].add(rnd(xx))
 for k,(ls,a,g,label) in enumerate(pads):
  term=('pad',k);terminals.add(term);graph.add_node(term)
  for l in ls:
   A=node(l,a);graph.add_edge(term,A,kind='virtual')
   if plane and len(ls)==6:graph.add_edge(term,rootnode,kind='virtual');terminals.add(rootnode)
   for i,(l2,b,c,w,u) in enumerate(tracks):
    if l==l2 and g.intersects(polys[i]):bridges.append((l,project(i,a),rnd(a),min(w,.15)))
 for k,(a,w,u) in enumerate(vias):
  term=('via',k);graph.add_node(term);disk=pt(a).buffer(w/2)
  for l in range(6):
   graph.add_edge(term,node(l,a),kind='virtual')
   for i,(l2,b,c,ww,uu) in enumerate(tracks):
    if l==l2 and disk.intersects(polys[i]):bridges.append((l,project(i,a),rnd(a),min(ww,.15)))
  for ls,b,g,label in pads:
   if g.intersects(disk):
    for l in ls:bridges.append((l,rnd(a),rnd(b),.15))
  if plane:graph.add_edge(term,rootnode,kind='virtual');terminals.add(rootnode)
 for i,j in combinations(range(len(pads)),2):
  ls,a,g,k=pads[i];ls2,b,h,k2=pads[j]
  if set(ls)&set(ls2) and g.intersects(h):graph.add_edge(('pad',i),('pad',j),kind='virtual')
 for i,(l,a,b,w,u) in enumerate(tracks):
  ss=sorted(splits[i],key=lambda x:lines[i].project(pt(x)))
  for a,b in zip(ss,ss[1:]):edge(l,a,b,w)
 for l,a,b,w in bridges:edge(l,a,b,w)
 for comp in list(nx.connected_components(graph)):
  if not comp&terminals:graph.remove_nodes_from(comp)
 assert nx.number_connected_components(graph)==1,(names[n],nx.number_connected_components(graph))
 q=collections.deque(v for v in graph if v not in terminals and graph.degree(v)<=1)
 while q:
  v=q.popleft()
  if v not in graph or v in terminals or graph.degree(v)>1:continue
  nb=list(graph[v]);graph.remove_node(v);q.extend(w for w in nb if w not in terminals and graph.degree(w)<=1)
 out=[]
 for a,b,v in graph.edges(data=True):
  if v['kind']=='track':out.append([a[0],list(a[1:]),list(b[1:]),v['width']])
 used=[list(a) for k,(a,w,u) in enumerate(vias) if ('via',k) in graph and graph.degree(('via',k))>=2]
 result[n]={'t':out,'v':used};report[names[n]]=(len(tracks),len(out),len(vias),len(used))
 print('normalized',names[n],report[names[n]])
# Check all rebuilt traces and vias against foreign copper using actual pad geometry.
G=[[] for _ in L]
for n,ls,a,g,k in D:
 for l in ls:G[l].append((n,g,k))
for n,l,a,b,w,u,ln in T:
 if n not in problem:G[l].append((n,LineString([a,b]).buffer(w/2),u))
for n,a,w,u,ln in V:
 if n not in problem:
  for l in range(6):G[l].append((n,pt(a).buffer(w/2),u))
for n,r in result.items():
 for l,a,b,w in r['t']:G[l].append((n,LineString([a,b]).buffer(w/2),names[n]))
 for a in r['v']:
  for l in range(6):G[l].append((n,pt(a).buffer(.25),names[n]))
conflicts=[]
for l,gl in enumerate(G):
 tree=STRtree([v[1] for v in gl])
 for n,g,k in gl:
  if n not in problem:continue
  for j in tree.query(g.buffer(.13)):
   m,h,k2=gl[j]
   if n!=m and g.distance(h)<.1299:conflicts.append((L[l],names.get(n),names.get(m),k,k2,g.distance(h)))
assert not conflicts,conflicts[:20]
print('independent cross-net clearance conflicts',len(conflicts))
drop={ln for n,l,a,b,w,u,ln in T if n in problem}|{ln for n,a,w,u,ln in V if n in problem}
lines=[ln for ln in s.splitlines() if ln not in drop]
s='\n'.join(lines);pos=s.index('(zone ')
U=lambda z:str(uuid.uuid5(uuid.NAMESPACE_URL,'ppx-revh-normalized/'+z))
fmt=lambda a:f'{a[0]:.6f} {a[1]:.6f}'
add=[]
for n,r in result.items():
 for i,(l,a,b,w) in enumerate(r['t']):add.append(f'(segment (start {fmt(a)}) (end {fmt(b)}) (width {w}) (layer "{L[l]}") (net {n}) (uuid {U(str(n)+"/t/"+str(i))}))')
 for i,a in enumerate(r['v']):add.append(f'(via (at {fmt(a)}) (size .5) (drill .25) (layers "F.Cu" "B.Cu") (net {n}) (uuid {U(str(n)+"/v/"+str(i))}))')
P.write_text(s[:pos]+'\n'.join(add)+'\n'+s[pos:]+'\n')
out=P.parent.parent/'validation/revh';out.mkdir(parents=True,exist_ok=True);(out/'junction_normalization.json').write_text(json.dumps(report,indent=2))
