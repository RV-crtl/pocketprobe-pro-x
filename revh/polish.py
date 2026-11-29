"""Portable mechanical preview models, labels and consistent revision metadata. No copper edits."""
from pathlib import Path
import re,sys,json,uuid,csv,collections
r=Path(sys.argv[1]);h=r/'hardware';m=h/'models';m.mkdir(exist_ok=True)
def box(x,y,z,w,d,height,c):
 return f'Transform {{ translation {x/2.54:.6f} {-y/2.54:.6f} {z/2.54:.6f} children [ Shape {{ appearance Appearance {{ material Material {{ diffuseColor {c[0]} {c[1]} {c[2]} specularColor 0.35 0.35 0.35 shininess 0.45 }} }} geometry Box {{ size {w/2.54:.6f} {d/2.54:.6f} {height/2.54:.6f} }} }} ] }}'
metal=(.68,.7,.72);dark=(.09,.1,.12);gold=(.75,.61,.30);white=(.86,.85,.78)
models={
 'USB4105':[
  box(0,0,.35,7.35,8.94,.45,metal),
  box(0,0,2.95,7.35,8.94,.35,metal),
  *[box(0,y,1.65,7.35,.35,2.6,metal) for y in (-4.30,4.30)],
  box(-3.35,0,1.65,.65,8.1,2.2,dark),
  box(1.6,0,1.65,4.1,6.5,.65,dark),
  *[box(-3.8,y,.16,1.0,.2,.2,gold) for y in [-3.2,-2.4,-1.75,-1.25,-.75,-.25,.25,.75,1.25,1.75,2.4,3.2]]
 ],
 'JST_VH':[
  box(0,0,.75,7.86,8.5,1.5,white),
  *[box(x,0,5.6,1.0,8.5,8.2,white) for x in (-3.43,3.43)],
  *[box(0,y,5.6,5.86,1.0,8.2,white) for y in (-3.75,3.75)],
  *[box(x,0,4.4,1.0,1.0,6,gold) for x in (-1.98,1.98)]
 ],
 'TL3342':[
  box(0,0,.55,6.4,5.2,1.1,dark),
  box(0,0,1.2,5.2,5.0,.3,metal),
  box(0,0,1.95,3.1,3.1,1.2,dark),
  *[box(x,y,.18,1.7,1.0,.3,metal) for x in (-3.15,3.15) for y in (-1.9,1.9)]
 ]}
for k,v in models.items():(m/('RevH_'+k+'.wrl')).write_text('#VRML V2.0 utf8\n# Approximate envelope; not a vendor mechanical model.\n'+'\n'.join(v)+'\n')
mapnames={'USB_C_Receptacle_GCT_USB4105-xx-A_16P_TopMnt_Horizontal.step':'USB4105','JST_VH_B2P-VH_1x02_P3.96mm_Vertical.step':'JST_VH','SW_SPST_TL3342.step':'TL3342'}
def repl(t):
 for old,new in mapnames.items():
  t=re.sub(r'\(model "[^"]*'+re.escape(old)+r'" \(offset \(xyz [^)]*\)\) \(scale \(xyz [^)]*\)\) \(rotate \(xyz [^)]*\)\)\)', '(model "\${KIPRJMOD}/models/RevH_'+new+'.wrl" (offset (xyz 0 0 0)) (scale (xyz 1 1 1)) (rotate (xyz 0 0 0)))'.replace('\\$','$'),t)
 return t
pcb=h/'PocketProbeX.kicad_pcb';s=pcb.read_text();s=repl(s)
assert s.count('RevH_')==9,s.count('RevH_')
# User-facing identifiers in clear PCB areas. Final DRC must approve these.
labels=[('UP',154.0,138.0,.85,0),('UART / I2C',149.0,152.0,.75,0),('5V IN',133.0,77.0,.8,0),('USB HOST',150.0,88.0,.8,0),('microSD',114.0,104.0,.8,1)]
# Only add UP and rear SD legend at clear positions; remaining connector legends live on the case panel.
labels=[('UP',154.0,138.0,.85,0),('microSD',114.0,104.0,.8,1)]
for t,x,y,size,side in labels:
 mirror=' (justify mirror)' if side else ''
 line=f'(gr_text "{t}" (at {x} {y}) (layer "{["F","B"][side]}.SilkS") (effects (font (size {size} {size}) (thickness .14)){mirror}))'
 s=s.rstrip()[:-1]+'\n'+line+'\n)\n'
pcb.write_text(s)
for f in [h/'PocketProbeX.pretty'/('J2.kicad_mod'),h/'PocketProbeX.pretty'/('J19.kicad_mod')]+[h/'PocketProbeX.pretty'/f'SW{i}.kicad_mod' for i in range(2,9)]:
 t=repl(f.read_text());assert 'RevH_' in t;f.write_text(t)
manifest=json.loads((m/'manifest.json').read_text())
for ref,key,body,height in [('J2','USB4105',[7.35,8.94],3.125),('J19','JST_VH',[7.86,8.5],9.7)]+[(f'SW{i}','TL3342',[6.4,5.2],2.55) for i in range(2,9)]:
 manifest[ref]={'file':'RevH_'+key+'.wrl','height_mm':height,'body_mm':body,'source':'generated approximate envelope; not vendor CAD'}
(m/'manifest.json').write_text(json.dumps(manifest,indent=2))
for f in h.glob('*.kicad_sch'):
 t=f.read_text().replace('(rev "E")','(rev "H")').replace('workstation | Rev E','workstation | Rev H').replace('Engineering candidate - native verification pending','Design review - not fabrication approved');f.write_text(t)
# Refresh grouped planning BOM from current per-reference BOM; never imply interchangeable MPNs.
with (h/'BOM.csv').open() as f:rows=list(csv.DictReader(f))
groups=collections.defaultdict(list)
for x in rows:groups[x['Value']].append(x)
with (h/'BOM_grouped.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['Value / selection description','Quantity','References','Estimated extended USD','Qualification'])
 for value,g in sorted(groups.items()):
  w.writerow([value,len(g),' '.join(x['Ref'] for x in g),f"{sum(float(x['Estimated USD']) for x in g):.3f}",'Confirm exact MPN, footprint, tolerances and supplier availability'])
(h/'PocketProbeX.kicad_prl').unlink(missing_ok=True)
print('Added 9 portable approximate model instances, refreshed schematic revision and BOM.')
