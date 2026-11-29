import sys,json,re,uuid,base64,gzip,collections,csv
from pathlib import Path
root=Path(sys.argv[1]);hw=root/'hardware';v=root/'validation';pcb=hw/'PocketProbeX.kicad_pcb';s=pcb.read_text()
d=json.loads(gzip.decompress(base64.b64decode((Path(__file__).parent/'patch.b64').read_text())))
p=json.loads((v/'placement.json').read_text());p['board_mm']=[96,84];p['holes']=[[3,3],[93,3],[3,81],[93,81]]
names=sorted({q['net'] for a in p['parts'] for q in a['pads'] if q['net']});assert len(names)==149
nets={name:int(i) for i,name in re.findall(r'^\(net (\d+) "([^"]+)"\)',s,re.M)}
L=['F.Cu','In1.Cu','In2.Cu','In3.Cu','In4.Cu','B.Cu'];Q=lambda x:json.dumps(x,ensure_ascii=False)
def uid(x):return str(uuid.uuid5(uuid.NAMESPACE_URL,'ppx-revh/'+x))
def xy(x,y):return f'{100+x:.4f} {75+y:.4f}'
def coord(a):return xy(a[0]/1000,a[1]/1000)
def key(n,l,a,b,w):return (n,l,*sorted((tuple(a),tuple(b))),w)
rem=collections.Counter(key(*x) for x in d['r']);vr=collections.Counter((n,tuple(a)) for n,a in d['vr'])
rev={i:n for n,i in nets.items()};ni={n:i for i,n in enumerate(names)}
def point(line,token):
 m=re.search(r'\('+token+r' ([\d.]+) ([\d.]+)\)',line)
 return (round((float(m[1])-100)*1000),round((float(m[2])-75)*1000))
def number(line,token):return re.search(r'\('+token+r' ([\d.]+)\)',line)[1]
lines=[]
for line in s.rstrip()[:-1].splitlines():
 if line.startswith('(segment '):
  n=ni[rev[int(number(line,'net'))]];l=L.index(re.search(r'\(layer "([^"]+)"\)',line)[1])
  k=key(n,l,point(line,'start'),point(line,'end'),round(float(number(line,'width'))*1000))
  if rem[k]:rem[k]-=1;continue
 if line.startswith('(via '):
  k=(ni[rev[int(number(line,'net'))]],point(line,'at'))
  if vr[k]:vr[k]-=1;continue
 if line.startswith('(gr_text '):continue
 if line.startswith('(gr_rect ') and '"Edge.Cuts"' in line:line=line.replace('(end 188 139)','(end 196 159)')
 if line.startswith('(footprint "MountingHole"'):
  h=int(re.search(r'reference "H(\d)"',line)[1]);line=re.sub(r'\(at [\d.]+ [\d.]+\)',f'(at {xy(*p["holes"][h-1])})',line,count=1)
 if line.startswith('(zone (net ') and '(polygon ' in line and 'In1.Cu' in line or line.startswith('(zone (net ') and '(polygon ' in line and 'In4.Cu' in line:
  if '(keepout ' not in line:line=line.replace('187.5','195.5').replace('138.5','158.5')
 lines.append(line)
print('route removal residual',sum(rem.values()),sum(vr.values()))
assert sum(rem.values())<=2 and sum(vr.values())==0
s='\n'.join(lines)+'\n)\n'
for a in p['parts']:
 ref=a['ref']
 if ref not in d['p']:continue
 x,y,side,body,box,pads=d['p'][ref];a.update(x=x,y=y,side=side,body=body,box=box)
 old=a['pads'];a['pads']=[]
 for no,dx,dy,w,h,dr,slot,n in pads:
  q=dict(no=no,dx=dx,dy=dy,w=w,h=h,d=dr,x=x+dx,y=y+dy,side=side,ref=ref,net=n)
  if slot:q['drillxy']=slot
  a['pads'].append(q)
 m=re.search(r'(?ms)^\(footprint "PocketProbeX:'+ref+r'" .*?(?=^\(footprint |^\(segment )',s);assert m,ref
 orig=m[0];at=re.search(r'(?m)^\(at .*$',orig)[0]
 if ref not in {'J2','J19','SW2','SW3','SW4','SW5','SW6','SW7','SW8'}:
  new=re.sub(r'(?m)^\(at [^)]*\)',f'(at {xy(x,y)})',orig,count=1)
 else:
  def fp(board):
   layer='B' if board and side else 'F';flip=-1 if side and not board else 1
   z=[f'(footprint {Q("PocketProbeX:"+ref if board else ref)} '+('' if board else '(version 20240108) (generator pcbnew) ')+f'(layer "{layer}.Cu")']
   if board:z.append(re.sub(r'^\(at [^)]*\)',f'(at {xy(x,y)})',at,count=1))
   z.append('(attr '+('through_hole' if ref=='J19' else 'smd')+')')
   mirror=' (justify mirror)' if layer=='B' else ''
   value=re.search(r'\(fp_text value ("[^"]+")',orig)[1]
   for typ,txt in [('reference',Q(ref if board else 'REF**')),('value',value)]:
    z.append(f'(fp_text {typ} {txt} (at 0 0) (layer "{layer}.Fab") '+('hide ' if typ=='value' else '')+f'(effects (font (size .8 .8) (thickness .12)){mirror}))')
   for b,lay,width in [(body,'Fab',.1),(box,'CrtYd',.05)]:
    z.append(f'(fp_rect (start {b[0]} {b[1]*flip}) (end {b[2]} {b[3]*flip}) (stroke (width {width}) (type default)) (fill none) (layer "{layer}.{lay}"))')
   for q in a['pads']:
    no=q['no'];n=q['net'];dx=q['dx'];dy=q['dy']*flip;w=q['w'];h=q['h'];dr=q['d'];slot=q.get('drillxy')
    np=no.startswith('NP');no='' if np else 'S1' if no.startswith('S1') and ref=='J2' else no[0] if ref.startswith('SW') else no
    typ='np_thru_hole' if np else 'thru_hole' if dr else 'smd'
    shape='circle' if np or (ref=='J19' and no=='2') else 'oval' if slot else 'roundrect' if ref in ('J2','J19') else 'rect'
    if ref=='J2' and no in ('A8','B8'):n='unconnected-(J2-SBU'+('1' if no=='A8' else '2')+'-Pad'+no+')'
    layers='"*.Cu" "*.Mask"' if dr else f'"{layer}.Cu" "{layer}.Paste" "{layer}.Mask"'
    drill=f'(drill oval {slot[0]} {slot[1]}) ' if slot else f'(drill {dr}) ' if dr else ''
    rr=' (roundrect_rratio 0.25)' if shape=='roundrect' else ''
    net=f' (net {nets[n]} {Q(n)})' if board and n else ''
    z.append(f'(pad {Q(no)} {typ} {shape} (at {dx} {dy}) (size {w} {h}) {drill}(layers {layers}){rr}{net})')
   model,offset,rot= ('Connector_USB.3dshapes/USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal.step','0 0 0','0 0 90') if ref=='J2' else ('Connector_JST.3dshapes/JST_VH_B2P-VH_1x02_P3.96mm_Vertical.step','-1.98 0 0','0 0 0') if ref=='J19' else ('Button_Switch_SMD.3dshapes/SW_SPST_TL3342.step','0 0 0','0 0 0')
   z.append(f'(model "\${{KICAD10_3DMODEL_DIR}}/{model}" (offset (xyz {offset})) (scale (xyz 1 1 1)) (rotate (xyz {rot})))'.replace('\\$','$'))
   return '\n'.join(z)+')\n'
  new=fp(True);(hw/'PocketProbeX.pretty'/(ref+'.kicad_mod')).write_text(fp(False))
 s=s[:m.start()]+new+s[m.end():]
add=[]
for i,(n,l,a,b,w) in enumerate(d['a']):add.append(f'(segment (start {coord(a)}) (end {coord(b)}) (width {w/1000}) (layer "{L[l]}") (net {nets[names[n]]}) (uuid {uid("t"+str(i))}))')
for i,(n,a) in enumerate(d['va']):add.append(f'(via (at {coord(a)}) (size .5) (drill .25) (layers "F.Cu" "B.Cu") (net {nets[names[n]]}) (uuid {uid("v"+str(i))}))')
# Label clear areas only; anchor near the relevant connector. No rule changes.
obs={0:[],1:[]};parts={a['ref']:a for a in p['parts']}
for a in p['parts']:
 x,y=a['x'],a['y'];b=a['box'];obs[a['side']].append((x+b[0],y+b[1],x+b[2],y+b[3]))
 for q in a['pads']:
  if q['d']:obs[1-a['side']].append((q['x']-q['w']/2-.3,q['y']-q['h']/2-.3,q['x']+q['w']/2+.3,q['y']+q['h']/2+.3))
for side in (0,1):
 for x,y in p['holes']:obs[side].append((x-2.5,y-2.5,x+2.5,y+2.5))
def label(t,x,y,size,side,r=5):
 for dx,dy in [(0,0)]+[(i,j) for a in range(1,r+1) for i,j in [(0,a),(0,-a),(a,0),(-a,0),(a,a),(-a,a),(a,-a),(-a,-a)]]:
  xx,yy=x+dx,y+dy;w=len(t)*size*.72;h=size*1.4;b=(xx-w/2,yy-h/2,xx+w/2,yy+h/2)
  if b[0]<.5 or b[1]<.5 or b[2]>95.5 or b[3]>83.5 or any(b[0]<a[2] and b[2]>a[0] and b[1]<a[3] and b[3]>a[1] for a in obs[side]):continue
  obs[side].append(b);mirror=' (justify mirror)' if side else ''
  add.append(f'(gr_text {Q(t)} (at {xy(xx,yy)}) (layer "{["F","B"][side]}.SilkS") (effects (font (size {size} {size}) (thickness .14)){mirror}))');return
 print('no label room',t)
for t,x,y,z,side,r in [
 ('POCKETPROBE PRO X',48,57,1.4,0,8),('REV H | FIELD INSTRUMENT',48,60,0.85,0,6),
 ('CAPTURE',25,74,.9,0,2),('BACK',38,74,.9,0,2),('OK',60,74,.9,0,2),('DOWN',49,79,.8,0,1),('UP',49,59,.9,0,2),
 ('CH1',7,31,.85,0,3),('CH2',7,38,.85,0,3),('OHMS',8,45,.85,0,3),
 ('USB-C DATA',83,21,.8,0,3),('LOGIC 8',86,38,.9,0,4),('5V IN',39,7,.8,0,4),
 ('USB HOST',52,17,.8,0,4),('LAN',69,28,.8,0,4),('POWER',55.5,25,.8,0,4),
 ('CURRENT',13,77,.9,0,3),('GENERATOR',30,77,.9,0,3),('UART / I2C',48,78,.8,0,3),('RS485',66,77,.9,0,3),('CAN-FD',77,77,.9,0,3),
 ('POCKETPROBE PRO X',45,72,1.65,1,8),('ISOLATED LOW ENERGY ONLY',48,77,.9,1,5),('NO MAINS / NO CAT RATING',48,80,.9,1,2),
 ('BATTERY 5V',53,46,.9,1,5),('RESET',70,69,.9,1,2),('BOOT',80,69,.9,1,2),('microSD',7,27,.8,1,4),('DISPLAY',39.5,51,.8,0,3)
 ]:label(t,x,y,z,side,r)
s=s.rstrip()[:-1]+'\n'+'\n'.join(add)+'\n)\n';pcb.write_text(s)
(v/'placement.json').write_text(json.dumps(p))
# Update purchasing notes without changing electrical values/schematic identity.
mpn={'J2':'GCT USB4105-GF-A; 16-contact right-facing receptacle; 4 shell stakes','J19':'JST B2P-VH; VHR-2N mating housing; regulated 5V pack only','SW2':'E-Switch TL3342 series 4-pad tactile','SW3':'E-Switch TL3342 series 4-pad tactile','SW4':'E-Switch TL3342 series 4-pad tactile','SW5':'E-Switch TL3342 series 4-pad tactile','SW6':'E-Switch TL3342 series 4-pad tactile','SW7':'E-Switch TL3342 series 4-pad tactile','SW8':'E-Switch TL3342 series 4-pad tactile'}
f=hw/'BOM.csv'
with f.open() as fp:rows=list(csv.reader(fp))
for row in rows[1:]:
 if row[0] in mpn:row[-1]=mpn[row[0]]
with f.open('w',newline='') as fp:csv.writer(fp).writerows(rows)
print('Rev H applied',len(d['p']),'moved parts',len(d['a']),'added segments',len(d['va']),'added vias')
