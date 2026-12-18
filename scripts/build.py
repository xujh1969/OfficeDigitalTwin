import bpy,bmesh,json,sys,math,random
from math import sin,cos,pi,radians
from mathutils import Vector,Matrix
from pathlib import Path
P=Path(__file__).resolve().parents[1]
gray='--gray' in sys.argv or globals().get('gray',False)
stage='gray' if gray else 'office'
def read(n):return json.loads((P/'data'/(n+'.json')).read_text('utf8'))
m=read('resolved')['original'];S=m['sillHeight'];random.seed(7)
sc=bpy.data.scenes.get('ODT.'+stage) or bpy.data.scenes.new('ODT.'+stage)
bpy.context.window.scene=sc
for o in list(sc.objects):
 if o.get('ODT'):bpy.data.objects.remove(o,do_unlink=True)
sc.unit_settings.system='METRIC'
mats={}
for key,color in read('materials').items():
 mat=bpy.data.materials.get('ODT.'+key) or bpy.data.materials.new('ODT.'+key)
 mat.diffuse_color=[(v/255)**2.2 for v in bytes.fromhex(color)]+[.23 if key=='glass' else 1]
 mat.roughness={'wood':.245,'dark':.32,'oak':.39,'seat':.43,'leather':.396,'steel':.22,'glass':.077,'leaf':.41,'green':.46,'gold':.29,'nylon':.43,'flask':.34,'screenB':.14,'phoneScreen':.1,'kraft':.86,'liquor':.24,'label':.3,'stone':.5,'enamel':.23,'chestnut':.32,'mane':.29,'cloud':.3,'teak':.36,'copper':.4}.get(key,.72)
 mat.metallic=.88 if key in ['steel','gold'] else 0
 mat.use_nodes=True
 bs=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
 bs.inputs['Base Color'].default_value=mat.diffuse_color
 bs.inputs['Roughness'].default_value=mat.roughness
 bs.inputs['Metallic'].default_value=mat.metallic
 if key=='glass':bs.inputs['Alpha'].default_value=.135
 if key=='glassfrost':bs.inputs['Alpha'].default_value=.5
 if key=='fridgelight':
  bs.inputs['Emission Color'].default_value=mat.diffuse_color;bs.inputs['Emission Strength'].default_value=1
 mats[key]=mat
# Screens and framed prints carry real images: screens glow, prints only take the colour.
# screenB stays a plain dark panel because that monitor is powered off.
for key,(file,emit) in {'screenA':('screen-files.png',1),'phoneScreen':('phone-home.png',1),'photoA':('photo0.png',0),'photoB':('photo1.png',0),'label':('liquor-label.png',0),'platesign':('platesign.png',0)}.items():
 mat=mats[key];nt=mat.node_tree;bs=next(n for n in nt.nodes if n.type=='BSDF_PRINCIPLED')
 tex=nt.nodes.new('ShaderNodeTexImage');tex.image=bpy.data.images.load(str(P/'assets'/'textures'/file),check_existing=True)
 if emit:
  bs.inputs['Base Color'].default_value=(.012,.014,.018,1)
  nt.links.new(tex.outputs['Color'],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=emit
 else:
  nt.links.new(tex.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.42
# Textured faces get planar UVs: 0 = faces looking along X (u from y), 1 = faces looking along Y (u from x), 2 = along Z.
TEXUV={'screenA':0,'photoA':1,'photoB':1,'phoneScreen':2,'label':1,'platesign':0}
cache={}
def part(shape,p,size,c=None,r=0,rot=None,segs=3):
 c=c or M
 key=shape,tuple(size),r,segs
 if key not in cache:
  bm=bmesh.new()
  if shape=='box':bmesh.ops.create_cube(bm,size=1)
  elif shape=='ball':bmesh.ops.create_uvsphere(bm,u_segments=16,v_segments=10,radius=.5)
  else:bmesh.ops.create_cone(bm,cap_ends=True,cap_tris=False,segments=24,radius1=.5,radius2=r/2,depth=1)
  bmesh.ops.scale(bm,vec=size,verts=list(bm.verts))
  bm.normal_update()
  # profile=.5 is required: without it Blender's bevel falls back to a square profile, which turns every
  # rounded edge into a staircase of flat plates instead of an arc.
  if shape=='box' and r:bmesh.ops.bevel(bm,geom=list(bm.edges),offset=min(r,min(size)*.47),segments=segs,profile=.5,affect='EDGES')
  bm.verts.index_update()
  cache[key]=[v.co.copy() for v in bm.verts],[tuple(v.index for v in f.verts) for f in bm.faces]
  bm.free()
 vs,fs=cache[key];i=len(V)
 V.extend((Vector(p)+(rot@v if rot else v))*.001 for v in vs)
 F.extend(tuple(i+j for j in f) for f in fs);C.extend([(c,shape=='ball')]*len(fs))
def B(x,y,z,a,b,h,c=None,r=0,rot=None,segs=3):part('box',(x,y,z),(a,b,h),c,r,rot,segs)
def O(x,y,z,a,b,h,c=None,rot=None):part('ball',(x,y,z),(a,b,h),c,0,rot)
def D(x,y,z,d,h,c=None,t=1):part('rod',(x,y,z),(d,d,h),c,t)
def R(a,axis='X'):return Matrix.Rotation(radians(a),3,axis)
def line(a,b,d,c=None,t=1,soft=False):
 u=Vector(b)-Vector(a)
 part('ball' if soft else 'rod',(Vector(a)+Vector(b))/2,(d,d,u.length),c,t,u.to_track_quat('Z','Y').to_matrix())
def path(points,d,c=None):
 for a,b in zip(points,points[1:]):line(a,b,d,c)
def ring(x,y,z,r,t,c=None,axis='Z',n=36):
 path([(x+(0 if axis=='X' else r*cos(a)),y+(r*cos(a) if axis=='X' else r*sin(a) if axis=='Z' else 0),z+(0 if axis=='Z' else r*sin(a))) for a in [2*pi*j/n for j in range(n+1)]],t,c)
def start():
 global V,F,C
 V=[];F=[];C=[]
def flush(name,soft=False):
 if not V:return
 mesh=bpy.data.meshes.new(name);mesh.from_pydata(V,[],F);mesh.update()
 colors=list(dict.fromkeys(c for c,s in C))
 for c in colors:mesh.materials.append(mats[c])
 for f,(c,s) in zip(mesh.polygons,C):f.material_index=colors.index(c);f.use_smooth=s or soft
 for c in colors:
  if c not in TEXUV:continue
  axis=TEXUV[c];mi=colors.index(c)
  # Curved labels wrap around a cylinder, so they take UVs over a wider band of normals than flat panels.
  ps=[p for p in mesh.polygons if p.material_index==mi and abs(p.normal[axis])>(.30 if c=='label' else .9)]
  if not ps:continue
  ua,vb=(1,2) if axis==0 else (0,2) if axis==1 else (0,1)
  us=[mesh.vertices[v].co[ua] for p in ps for v in p.vertices];vs=[mesh.vertices[v].co[vb] for p in ps for v in p.vertices]
  u0,u1,v0,v1=min(us),max(us),min(vs),max(vs)
  uv=mesh.uv_layers[0] if mesh.uv_layers else mesh.uv_layers.new(name='UVMap')
  for p in ps:
   flip=(p.normal[axis]>0) if axis==1 else (p.normal[axis]<0)
   for li in p.loop_indices:
    co=mesh.vertices[mesh.loops[li].vertex_index].co
    u=(co[ua]-u0)/(u1-u0);v=(co[vb]-v0)/(v1-v0)
    uv.data[li].uv=(1-u if flip else u,v)
 if soft:mesh.set_sharp_from_angle(angle=radians(40))
 ob=bpy.data.objects.new(name,mesh);col.objects.link(ob);ob.parent=root;ob['ODT']=True;ob['itemId']=id
 if soft:
  # Bevels and tubes read as round instead of faceted; large faces keep flat normals.
  m=ob.modifiers.new('wn','WEIGHTED_NORMAL');m.keep_sharp=True;m.weight=60;m.mode='FACE_AREA'
 start()
# Smooth sectional surfaces in millimetres. Adjacent rings share vertex normals.
def surface(rows,c=None,loop=True,cap=False,flip=False):
 i=len(V);n=len(rows[0])
 for row in rows:V.extend(Vector(p)*.001 for p in row)
 def face(ids):
  F.append(tuple(reversed(ids)) if flip else tuple(ids));C.append((c or M,True))
 for j in range(len(rows)-1):
  for a in range(n if loop else n-1):
   u=i+j*n+a;v=i+j*n+(a+1)%n;face((u,v,v+n,u+n))
 if cap:
  face(range(i+n-1,i-1,-1));face(range(i+n*(len(rows)-1),i+n*len(rows)))
def tube(points,r,c):
 pts=list(map(Vector,points));rings=[];normal=Vector((1,0,0))
 for j,p in enumerate(pts):
  direction=(pts[min(len(pts)-1,j+1)]-pts[max(j-1,0)]).normalized()
  if abs(normal.dot(direction))>.995:normal=direction.orthogonal()
  side=direction.cross(normal).normalized();normal=side.cross(direction)
  rings.append([p+r*(normal*cos(a*pi/6)+side*sin(a*pi/6)) for a in range(12)])
 surface(rings,c,cap=True)
def bend(points,r,c,rounding=40):
 pts=list(map(Vector,points));curve=[pts[0]]
 for a,b,d in zip(pts,pts[1:],pts[2:]):
  l=min(rounding,(a-b).length*.46,(d-b).length*.46)
  u=b+(a-b).normalized()*l;v=b+(d-b).normalized()*l
  for j in range(8):
   t=j/7;curve.append(u*(1-t)**2+2*t*(1-t)*b+v*t*t)
 tube(curve+[pts[-1]],r,c)
def lathe(profile,c=None,n=40):
 surface([[(r*cos(a*2*pi/n),r*sin(a*2*pi/n),z) for a in range(n)] for r,z in profile],c,cap=True)
def power(u,e):return math.copysign(abs(u)**e,u)
def pad(pos,dims,c,tilt=0,curve=0,taper=0,ex=.22,wrinkle=0):
 # Superelliptic cross sections with a bowed centre and pressed edge folds.
 rows=[];rot=R(tilt);w0,d0,h0=[a*.5 for a in dims]
 for j in range(17):
  a=(j/16-.5)*pi*.9999;z=power(sin(a),ex);s=cos(a)**ex
  row=[]
  for i in range(48):
   b=i*pi/24;x=s*power(cos(b),ex);y=s*power(sin(b),ex)
   crease=wrinkle*sin(33*x+2*y)*abs(y)**7*(.5+.5*sin(11*x+2))
   row.append(Vector(pos)+rot@Vector((w0*x*(1+taper*y),d0*y-curve*x*x,h0*z+crease)))
  rows.append(row)
 surface(rows,c,cap=True)
def loungeChair(guest):
 if guest:
  # A continuous cantilever bent forward under the shell with a single rear crossbar.
  bend([(-232,128,367),(-232,-241,367),(-232,-196,14),(-232,201,14),(232,201,14),(232,-196,14),(232,-241,367),(232,128,367)],14,'steel',66)
  for x in [-232,232]:
   for y in [-160,153]:B(x,y,4,33,66,8,'black',3)
  for y in [-151,117]:B(0,y,371,488,41,18,'black',7)
 pad((0,-47,417),(553,547,114),M,-4,0,-.045,.38)
 pad((0,-59,454),(521,516,69),M,-4,0,-.044,.40,1.4)
 pad((0,224,683),(523,96,558),M,-15,41,-.018,.32)
 for s in [-1,1]:
  rows=[]
  for z,x,front,rear,r in [(367,228,-220,120,8),(388,243,-263,146,21),(430,252,-276,160,24),(493,261,-245,168,25),(603,274,-193,192,25),(636,278,-176,197,24),(646,278,-166,194,20),(653,278,-154,188,13),(656,278,-142,181,6)]:
   rows.append([(s*x+r*power(cos(i*pi/16),.36),(front+rear)/2+(rear-front)*.5*power(sin(i*pi/16),.30),z) for i in range(32)])
  surface(rows,M,cap=True)
  bend([(s*268,-206,551),(s*280,-170,654),(s*280,171,654)],1.6,'tan',23)
  bend([(s*255,130,485),(s*255,253,940),(s*222,226,952)],1.3,'tan',24)
  if guest:line((s*229,104,364),(s*229,155,408),18,'steel')
 if not guest:pad((0,319,1074),(548,151,291),M,-9,44,0,.27)
def sofaBody():
 n=3 if id=='sofa1' else 2;b=d/2;span=(w-385)/n;inner=w/2-190
 # Base and back panel stop inside the armrests: each end of the sofa is then one flat outer face,
 # with only the back cushions rising behind the arm, as in the reference footage.
 B(0,0,192,inner*2+20,d-12,198,M,52,segs=6)
 B(0,b-124,489,inner*2-20,108,640,M,50,segs=6)
 for s in [-1,1]:
  x=s*(w/2-93)
  for y in [-b+78,b-78]:B(x,y,51,58,62,102,'steel',8)
  # The arm is a plain rectangular block with a chamfered edge, as in the reference footage: no raised modules.
  B(x,0,389,193,d,584,M,22,segs=6)
 for i in range(n):
  x=(i-(n-1)/2)*span
  pad((x,-74,354),(span+3,d-145,190),M,-1,0,0,.30,6)
  pad((x,b-166,637),(span+2,193,(h-637)*2),M,-8,12,0,.30,3)
  for sign in [-1,1]:
   xx=x+sign*(span*.5-13)
   bend([(xx,-b+20,343),(xx,-b+34,426),(xx,-b+82,442),(xx,137,439)],1.5,'black',42)
   bend([(xx,b-287,463),(xx,b-235,h-36),(xx,b-181,h-7)],1.4,'black',33)
def foliage():
 big=id=='bigplant';t=h*(.36 if big else .37);r=w*(.402 if big else .454)
 lathe([(r*.66,0),(r*.68,9),(r*.68,21),(r*.76,t*.25),(r*.91,t*.73),(r,t-23),(r*1.02,t-7),(r,t),(r*.94,t),(r*.92,t-12)])
 D(0,0,t-13,r*1.86,4,'dark')
 if big:
  ring(0,0,t+194,136,16,'red')
  for s in [-1,1]:line((0,133,t+196),(s*68,199,t+46),26,'red',.7)
 for i in range(23 if big else 19):
  a=i*2.4;u,v=cos(a),sin(a);l=random.uniform(.57,1)*(h-t);ext=w*random.uniform(.29,.72)
  def stem(f):return Vector((u*ext*(.23+.77*f**1.6),v*ext*(.23+.77*f**1.6),t-16+l*f*.91))
  tube([stem(j/7) for j in range(8)],4 if big else 2.1,'green')
  for j in range(8 if big else 3):
   f=.33+j*(.65/(7 if big else 2));ang=a+(-1)**j*1.14;start=stem(f)
   along=Vector((cos(ang),sin(ang),0));across=Vector((-sin(ang),cos(ang),0))
   length=random.uniform(100,149) if big else random.uniform(75,126)
   spread=length*(.235 if big else .385);rise=random.uniform(.33,1.1) if big else random.uniform(-.05,.76)
   rows=[]
   for q in range(10):
    x=q/9;wide=spread*(.015+sin(pi*x)**.71)*(1 if big else 1.36-.84*x)
    mid=start+along*length*x+Vector((0,0,length*x*(rise-.68*x)))
    rows.append([mid+across*wide*y+Vector((0,0,wide*(.27*abs(y)-.19*y*y+.13*y*sin(a)))) for y in [-1,-.53,0,.53,1]])
   color='green' if (i+j)%3 else 'leaf'
   surface(rows,color,False);surface(rows,color,False,flip=True)
def vessel():
 if k=='杯':
  r=w/2
  lathe([(r*.5,0),(r*.52,4),(r*.5,7),(r*.76,h*.24),(r*.95,h*.73),(r,h-1),(r-1,h),(r-3,h-1),(r-5,h*.67),(r*.57,11),(r*.28,8)])
 elif k=='壶':
  r=w/2;z=h*.695
  lathe([(r*.71,0),(r*.87,6),(r*.92,19),(r*.91,39),(r*.72,z*.83),(r*.56,z*.96),(r*.56,z)])
  lathe([(r*.62,z),(r*.61,z+6),(r*.5,z+13),(r*.2,z+18)],'steel')
  if id=='jug':D(0,0,z+24,76,18,'black')
  else:O(0,0,z+24,42,42,23,'black')
  bend([(r*.63,0,28),(r*1.33,0,28),(r*1.48,0,z+6),(r*.43,0,z+4)],11,'black',27)
  line((-r*.63,0,39),(-r*1.13,0,z*.77),51,M,.5)
  line((-r*1.13,0,z*.76),(-r*1.44,0,z*.89),25,M,.79)
  line((-r*1.44,0,z*.89),(-r*1.455,0,z*.896),16,'black')
def model():
 if gray and k not in ['墙','顶板','窗','门','隔断','地面']:
  B(0,0,h/2,w,d,h,'fabric');return
 if k=='顶板':
  B(0,0,h/2,w,d,h)
  for a in [-2030,0,2030]:B(0,a,-194,w,286,390)
  for a in [-1180,1180]:line((-w/2,a,-29),(w/2,a,-29),24,'steel')
 elif k=='斜墙':
  # Solid corner block: its hypotenuse is the chamfered wall face, the rest fills the corner behind it.
  if id=='chamfer2':pts=[(-w,-60),(100,-60),(100,d),(0,d),(-w,0)]
  else:pts=[(w,0),(0,d),(-100,d),(-100,-60),(w,-60)]
  surface([[(x,y,0) for x,y in pts],[(x,y,h) for x,y in pts]],M,cap=True)
 elif k=='窗':
  B(0,0,S/2,w,d,S,'wall');B(0,40,S-22,w,155,44,'paper')
  B(0,0,h-240,w,d,480,'wall');B(0,0,(S+h-480)/2,w,9,h-S-480)
  for x in [-w/2,-w*.33,w*.33,w/2]:
   B(x,0,(S+h-480)/2,48,66,h-S-480,'dark')
   B(x,36,(S+h-480)/2,34,13,h-S-480,'steel')
  for z in [S+16,h-480]:B(0,0,z,w,55,32,'dark')
  for a in [-1,1]:
   B(a*w*.415,0,1635,w*.17,62,40,'dark')
   B(a*w*.415,36,963,147,22,16,'steel',5)
  for x in [427,440]:
   line((x,82,h-505),(x,82,1160),2,'black')
   for z in range(1160,h-505,18):D(x,82,z,4,5,'black')
  B(0,56,h-515,w,98,86,'wall',6)
 elif k=='隔断':
  for i in range(7):B(w*(i/6-.5),0,h/2,40,d,h,'black')
  for z in [35,580,h-30]:B(0,0,z,w,d,43,'black')
  for z in range(50,h-40,29):B(0,0,z,w,23,26,'steel',0,R(24))
 elif k=='门':
  for x in [-w/2+15,w/2-15]:B(x,0,h/2,30,d,h,'black')
  B(-w/2+48,-(w-60)/2,(h-30)/2,48,w-60,h-30,M,4)
  for z in [607,970,1310]:B(-w/2+73,-(w-60)/2,z,3,w-60,6,'dark')
  x=-w/2+115;B(x,-w+165,1000,88,46,143,'black',9);B(x+38,-w+215,1040,26,138,22,'black',6)
  # Name plate on the room-facing side of the open leaf: dark plate, gold lettering, thin gold band along the bottom.
  B(-w/2+76,-471,2051,8,300,140,'platesign',3)
 elif k=='灯':
  B(0,0,44,w,d,74,'steel',6);B(0,0,6,w-9,d-9,12,'light',4)
  for y in [-525,525]:D(0,y,h/2,5,h,'black')
 elif k=='空调':
  B(0,0,h/2,w,d,h,M,58);B(0,-128,54,w-100,45,46,'black',8)
  for i in range(3):B(0,-155,36+i*15,w-110,9,6)
 elif k=='地面':
  B(0,0,-1,w,d,2)
  for i in range(12):
   for j in range(12):
    B(w*((i+.5)/12-.5),d*((j+.5)/12-.5),h/2,w/12-1,d/12-1,h,'rug' if (i+j)%2 else 'weave')
 elif k=='砖':
  for i in range(8):B((i-3.5)*w/8,0,h/2,w/8-3,d,h)
 elif k in ['桌','侧桌','茶几','柜','矮柜','架','冰箱']:
  a,b=w/2,d/2
  if k in ['桌','侧桌']:
   B(0,0,h-32,w,d,64,M,14);B(0,0,h-69,w-30,d-30,12,'dark',4)
   if k=='桌':
    B(-a+95,0,465,56,d-110,690,'dark',9);B(-a+55,0,482,31,d-485,576,M,13)
    B(0,b-77,(h-75)/2,w-100,68,h-75,M,9)
    B(50,-b+278,400,w-303,512,800,'dark',12)
    flush('deskFixed')
    for i in range(3):
     z=176+246*i;B(a-75,-b+278,z,38,488,238,M,8)
     B(a-40,-b+278,z+55,40,153,19,'steel',8)
     # The drawer box reaches 520 mm back, so 270 mm stays inside the carcass when the web slides it out 240 mm.
     B(a-355,-b+278,z-71,520,448,24,'dark',3)
     for s in (-1,1):B(a-355,-b+278+s*212,z-10,520,22,190,'dark',3)
     B(a-604,-b+278,z-10,22,446,190,'dark',3)
     flush('slide'+str(i))
    D(-370,294,h+1,77,4,'black')
   else:
    B(a-63,0,(h-75)/2,64,d-62,h-75,M,9);B(0,b-65,480,w-90,47,612,'dark',7)
  elif k=='架':
   B(0,0,h-10,w,d,20,M,4)
   for y in [b-10,10-b]:B(0,y,h/2,w,18,h,M,4)
  elif k=='茶几':
   # Low tea table, 1460 long x 684 deep x 465 high, symmetric front/back: from either long side it reads
   # "drawer under an open cubby | open middle bay with the tea caddy | full-height cupboard door".
   # A centre spine splits the front and back halves, so each face owns its own drawer and door while the
   # middle bay stays open front-to-back. Local +y is the window end.
   zt=h-40;zb=40;zf=84;ih=zt-zf;zm=(zf+zt)/2
   B(0,0,h-20,w,d,40,M,12)                       # top slab (top face at 465)
   B(0,0,zb+22,w-28,d-28,44,M,10)                # lower shelf (top face 84, 40 plinth below)
   for x in [a-62,62-a]:
    for y in [b-62,62-b]:D(x,y,23,58,46,'steel')
   for y in [-b+15,b-15]:B(0,y,zm,w-24,30,ih,M,6)       # end panels
   for y in [-280,280]:B(0,y,zm,w-24,24,ih,M,6)         # full-depth bay dividers
   for y in [-496,496]:B(0,y,zm,24,408,ih,M,5)          # centre spine, side bays only
   # Both faces share the same layout: the +y bay is a drawer on either side (cubby shelf above each),
   # the -y bay is a cupboard door on either side.
   B(-174,496,205,324,408,18,M,4);B(174,496,205,324,408,18,M,4)   # cubby shelf above both drawers
   for sx in (-1,1):
    x=sx*(a-9)
    B(x,496,140,18,396,106,M,3)                        # drawer front on both faces
    part('rod',(sx*345,496,140),(46,46,6),'steel',0,R(90,'Y'))      # round knob base
    part('rod',(sx*353,496,140),(26,26,20),'steel',0,R(90,'Y'))     # knob
   for sx in (-1,1):
    x=sx*(a-10)
    B(x,-496,zm,20,396,330,M,4)                        # cupboard door on both faces
    for dz in (-138,138):B(sx*(a+2),-496,zm+dz,4,344,16,M,4)         # raised frame lines
    for dy in (-172,172):B(sx*(a+2),-496+dy,zm,4,16,274,M,4)
    B(sx*(a+7),-302,zm,14,14,126,'steel',5)            # vertical pull beside the middle bay
  else:
   if k=='冰箱':
    # Hollow carcass: steel outside, white liner inside. Fridge compartment on top with glass shelves and a lamp,
    # freezer compartment below with three translucent drawers. Both doors are separate meshes hinged on local +x.
    t=40;zc=h*.47;y0=-b+32;y1=b;yc=(y0+y1)/2;dy=y1-y0;iw=w-2*t;idp=dy-t
    B(0,y1-t/2,h/2,w,t,h,'steel',5)
    for s in (-1,1):B(s*(a-t/2),yc,h/2,t,dy,h,'steel',5)
    B(0,yc,h-t/2,w,dy,t,'steel',5);B(0,yc,t/2,w,dy,t,'steel',5)
    B(0,yc,zc,w-2*t,dy-t,34,'steel',3)
    B(0,y1-t-4,h/2,iw-8,8,h-2*t-8,'white')
    for s in (-1,1):B(s*(a-t-4),yc,h/2,8,idp-8,h-2*t-8,'white')
    for z in (h-t-4,t+4,zc+21,zc-21):B(0,yc,z,iw-8,idp-8,8,'white')
    for f in (.24,.48,.72):
     z=zc+18+(h-t-zc-18)*f
     B(0,yc-8,z,iw-24,idp-40,8,'glassfrost',2);B(0,y0+16,z,iw-24,14,20,'white',2)
    B(0,y0+74,h-t-16,iw-90,70,12,'fridgelight',3)
    fh=(zc-18-t-48)/3;yd=idp-40;ym=yc-8
    for i in range(3):
     z=t+24+fh*i+fh/2
     B(0,ym,z-fh/2+5,iw-30,yd,10,'glassfrost',2)
     for s in (-1,1):B(s*(a-t-22),ym,z,10,yd,fh-14,'glassfrost',2)
     for y in (ym-yd/2+5,ym+yd/2-5):B(0,y,z,iw-30,10,fh-14,'glassfrost',2)
     B(0,ym-yd/2-4,z+fh/2-30,iw-90,10,26,'white',3)
    flush('fridgeShell')
    for nm,z0,z1 in (('doorU',zc+8,h),('doorL',0,zc-8)):
     zm=(z0+z1)/2;dz=z1-z0
     B(0,y0-17,zm,w-4,34,dz,'steel',8)
     B(0,y0-36,zm+(-dz/2+20 if nm=='doorU' else dz/2-20),w-16,20,30,'gold',5)
     if nm=='doorU':
      B(234,y0-36,h-172,104,6,154,'blue',3);B(234,y0-41,h-184,91,4,109,'white',1)
     flush(nm)
     ob=list(col.objects)[-1];o=Vector((a-2,y0-34,zm))*.001
     ob.data.transform(Matrix.Translation(-o));ob.location=o
    return
   B(0,16,h/2,w,d-32,h,M,12)
   for i in ([0] if k in ['矮柜'] else [-1,1]):
    for z,l in ([(h*.235,h*.47),(h*.735,h*.53)] if k=='冰箱' else [(h*.18,h*.36),(h*.68,h*.64)]):
     B(i*w/4,-b+14,z,w-4 if not i else w/2-4,34,l-8,M,6)
     if k=='矮柜':
      B(0,-b-10,z,185,24,116,'gold',6);B(0,-b-25,z,139,12,80,'dark',3);D(0,0,h-21,12,20)
     elif k!='冰箱':B(i*48,-b-16,z,22,43,131,'gold' if k=='矮柜' else 'steel',7)
 elif k in ['椅子','转椅','沙发','凳','垫','包']:
  if k=='垫':
   # Ordinary pillow: rectangular face with soft corners, lens-shaped thickness that is plump in the middle.
   w0,d0,h0=w*.5,d*.56,h*.5;rot=R(-6);rows=[]
   for j in range(17):
    a=(j/16-.5)*pi*.9999;y=d0*sin(a);s=cos(a)
    rows.append([Vector((0,0,h0))+rot@Vector((w0*s*power(cos(b),.36),y,h0*s*power(sin(b),.36))) for b in [i*pi/24 for i in range(48)]])
   surface(rows,M,cap=True);return
  if k=='包' and id=='bag':
   # B19–21. The front faces +Y, so the bottle is on the viewer's right.
   first=len(V)
   def shell(profile,front=False):
    rows=[]
    for z,rx,cy,ry in profile:
     row=[]
     for i in range(72):
      angle=i*pi/36;u=power(cos(angle),.47);v=power(sin(angle),.47)
      x=rx*u;y=cy+ry*v
      # Soft creases fan out from each side of the loaded pocket.
      if front:
       y+=max(0,v)*(9*sin(.053*z+5*u)+5*cos(.099*z-6*u))*abs(u)**1.6*sin(pi*z/226)
       y-=max(0,v)*14*math.exp(-((u+.22+z*.0015)/.078)**2)*max(0,(z-110)/115)
       z1=z-13*(1-u*u)*max(0,(z-150)/72)
      else:
       y+=max(0,v)*(5*cos(u*6+z*.026)+3*sin(u*11-z*.034))
       y-=max(0,v)*12*math.exp(-((z-383-16*u)/17)**2)
       x+=u*6*sin(z*.052+u)*math.exp(-((z-264)/97)**2)
       z1=z-26*(1-abs(u)**1.35)*max(0,(z-357)/67)
      row.append((x,y,z1))
     rows.append(row)
    surface(rows,'nylon',cap=True)
    return rows
   body=shell([(0,112,1,54),(5,134,0,68),(19,148,0,74),(38,152,0,76)]+
     [(z,152-.018*z,0,76-.022*z) for z in range(50,390,10)]+
     [(390,142,0,67),(405,138,0,64),(418,130,0,55),(425,117,0,38),(426,108,0,16)])
   pocket=shell([(8,113,55,13),(16,135,63,26),(38,149,67,36)]+[(z,149-z*.018,68,36+5*sin(z/53)) for z in range(46,221,6)]+[(224,145,68,30)],True)
   tube(pocket[-1]+[pocket[-1][0]],2.2,'black')
   for side in (0,36):
    tube([r[side] for r in body],2.8,'black')
    tube([r[side] for r in pocket],2,'black')
   # Zipped laptop compartment, top piping, flat pulls and woven handle.
   for y in [-37,17]:
    seam=[(-150,y,145),(-145,y,391),(-128,y,425),(-104,y,426),(0,y,397),(104,y,426),(128,y,425),(145,y,391),(150,y,145)]
    bend(seam,4,'black',27)
    bend([(x,y+3,z+1) for x,y,z in seam],1.2,'fabric',27)
   for y,z in [(-37,391),(17,370)]:
    B(-148,y,z,9,13,19,'steel',3);B(-154,y+3,z-22,5,10,32,'black',2,R(12))
   for z,r in [(350,4),(354,1)]:
    tube([(x,71-17*(x/142)**6,z-4*cos(x/46)) for x in range(-136,137,8)],r,'black')
   B(-92,74,348,38,6,11,'leather',3);B(97,74,351,26,5,7,'steel',2)
   for j in range(6):
    bend([(-68,-21+j*4,397),(-42,-21+j*4,447),(39,-21+j*4,447),(68,-21+j*4,397)],2.7,'black',29)
   for sign in [-1,1]:
    pad((sign*79,-82,240),(65,32,310),'black',-3,3,0,.46)
    bend([(sign*67,-58,373),(sign*92,-107,275),(sign*103,-98,105),(sign*127,-61,33)],9,'black',42)
    B(sign*102,-103,112,41,13,26,'leather',5)
   # Only the exposed portion of the blue travel cup is visible above the gusset.
   for z,r,l,c in [(216,35,126,'flask'),(282,34,4,'black'),(299,36,30,'flask'),(314,33,3,'flask')]:
    D(-165,2,z,r*2,l,c)
   B(-192,25,227,10,12,18,'paper',2,R(-40,'Z'))
   rows=[]
   for z in range(24,211,6):
    r=70+min(0,z-117)*.39+4*sin(z*.086)
    rows.append([(-135-r*power(cos(i*pi/32),.64),62*power(sin(i*pi/32),.67),z) for i in range(-16,17)])
   surface(rows,'nylon',False,flip=True)
   tube(rows[-1],3,'black')
   for i in range(first,len(V)):
    v=V[i];v.y-=v.z*.245
   return
  if k in ['包','凳']:
   pad((0,0,h*.5),(w,d,h),M,ex=.22)
   B(0,0,h*.63,w+3,d+3,8,'black' if k=='包' else M,3)
   if k=='包':path([(-w*.32,0,h*.8),(-w*.22,0,h*1.21),(w*.22,0,h*1.21),(w*.32,0,h*.8)],16)
   if k=='凳':B(0,0,h-60,w+4,d+4,120,M,47)
   return
  if k=='沙发':return sofaBody()
  if k=='椅子':return loungeChair(True)
  c='white' if id=='mesh' else 'steel'
  D(0,0,256,85,310,'black');D(0,0,151,62,182,c)
  for i in range(5):
   a=2*pi*i/5;x,y=cos(a)*w*.46,sin(a)*w*.46
   line((0,0,152),(x,y,77),43,c,.65);D(x,y,63,23,40,c)
   for j in [-12,12]:O(x+j,y,33,24,65,66,'black')
  if id=='brown':return loungeChair(False)
  mesh=id=='mesh'
  pad((0,-39,421),(w-56,d-89,122),M,-3,0,-.04,.40,2.3)
  for sign in [-1,1]:
   x=sign*(w/2-34)
   if mesh:
    bend([(x,-146,400),(x,-195,666),(x,145,666),(x,182,494)],19,c,43)
   else:
    tube([(x,17+226*cos(i*.11),527+148*sin(i*.11)) for i in range(-6,39)],14,c)
    pad((x,33,668),(64,358,45),'black',5,0,0,.42)
  if mesh:
   pad((0,202,735),(w-24,79,478),c,-9,62,0,.34)
   pad((0,162,735),(w-60,48,432),M,-9,60,0,.32)
  else:
   pad((0,247,849),(615,125,904),M,-10,61,0,.38)
   pad((0,199,827),(478,114,641),'black',-10,52,0,.34)
   for j in range(10):
    pad((0,103+10.4*j,561+57*j),(454,83,63),M,-10,51,0,.43)
   pad((0,278,1174),(565,155,243),M,-10,48,0,.40)
   for j in range(8):pad((0,-232+54*j,468),(403,57,39),M,-3,0,0,.43)
 elif k in ['屏','悬臂']:
  s=1 if k=='屏' else -1
  if s==1:D(0,0,11,226,22);D(-45,0,111,52,202,'steel')
  else:
   # Leaning arm: a round base and short post on the desk, a slanted boom up to the black VESA plate behind the panel.
   D(48,274,7,150,14,'black');B(48,336,15,40,24,2,'steel',1)
   D(48,274,58,44,104,'black')
   line((30,274,116),(66,274,116),54,'black')
   B(46,186,258,44,340,27,'black',6,R(121.7,'X'))
   line((30,98,400),(64,98,400),56,'black')
   B(48,50,400,22,96,30,'steel',5)
   line((40,0,400),(58,0,400),46,'black')
   B(36,0,400,8,104,104,'black',3)
   for sy in (-1,1):
    for sz in (-1,1):
     line((30,sy*40,400+sz*40),(42,sy*40,400+sz*40),30,'black');line((42,sy*40,400+sz*40),(45,sy*40,400+sz*40),13,'steel')
  B(0,0,h-179,39,d,358,M,12);B(s*20,0,h-176,5,d-58,300,'screenA' if s>0 else 'screenB',2)
  B(-s*23,0,h-186,18,154,126,M,8)
  if s==1:path([(-s*34,37,h-203),(-s*77,73,104),(-s*102,114,20),(-s*119,210,7)],6,'black')
  else:bend([(34,37,h-203),(66,96,104),(60,210,20),(46,300,5)],3,'black',60)
 elif k=='键盘':
  B(0,0,6,w,d,12,M,5)
  for i in range(6):
   for j in range(22):
    if j in [14,18] or i==5 and 4<j<10:continue
    B((i-2.5)*26,(j-10.5)*20+(50 if i==5 and j==4 else 0),18,22,117 if i==5 and j==4 else 17,14,'leather',3)
 elif k=='遥控':
  # Slim remote: display window at one end, round d-pad in the middle, keypad at the other end.
  B(0,0,h/2,w,d,h,M,6)
  B(-w*.30,0,h,w*.22,d*.62,2,'dark',1)
  D(-w*.04,0,h+1,34,4,'dark');D(-w*.04,0,h+2,19,4,M)
  B(-w*.04,d*.32,h,9,9,3,'red',1)
  for i in range(4):
   for j in range(2):B(w*.14+i*w*.085,(j-.5)*d*.38,h,11,13,3,'black',1)
 elif k in ['手机','插座','订书机']:
  B(0,0,h/2,w,d,h,M,7)
  if k=='手机':B(0,0,h,142,69,2,'phoneScreen',1)
  elif k=='订书机':B(0,0,h-8,w,57,26,'white',11,R(-6,'Y'))
  else:
   for i in range(5):
    for j in [-1,1]:B((i-2)*w*.18,j*10,h,9,7,3,'black',1)
  if id in ['phone','strip']:
   flush(id+'Device')
   if id=='strip':
    l=325
    bend([(w/2,0,h/2),(l-9,0,1),(l+12,1,-14),(l+49,-52,-430),(l+40,-113,-705),(l+114,-185,-845),(4610-root.location.x*1000,-4350-root.location.y*1000,-870)],3,'paper',90)
 elif k=='鼠标':O(0,0,18,w,d,43);B(18,0,37,19,8,8,'steel',4)
 elif k in ['台灯','麦克风']:
  D(0,0,11,w,22)
  bend([(0,0,16),(0,0,h*.55),(-9,0,h*.77),(-45,0,h*.91),(-105,0,h*.94)],9.5 if k=='台灯' else 4.5,None,60)
  O(-112,0,h*.92,w*.55,w*.47,61 if k=='台灯' else 28)
  if k=='台灯':D(-112,0,h*.92-24,75,10,'light')
 elif k=='机箱':
  B(0,0,h/2,w,d,h,M,14);B(0,-d/2,h/2,w-34,5,h-52,'leather',2)
  for z in [105,259,413]:
   line((235,0,z),(241,0,z),149,'leather');ring(243,0,z,63,9,'violet','X');ring(244,0,z,48,4,'violet','X')
 elif k=='U枕':
  rows=[]
  for i in range(55):
   a=radians(32+296*i/54)
   taper=math.sqrt(max(.005,1-max(0,1-min(i,54-i)/6)**2))
   rows.append([((w*.31+w*.19*taper*cos(j*pi/12))*cos(a),(d*.31+d*.19*taper*cos(j*pi/12))*sin(a),h*.5*(1-taper*sin(j*pi/12))) for j in range(24)])
  surface(rows,M,cap=True)
  tube([(w*.5*cos(radians(i)),d*.5*sin(radians(i)),h*.47) for i in range(55,310,4)],1.5,'seat')
  B(-w*.46,25,h*.54,58,21,4,'paper',1,R(18,'Y'))
 elif k=='滚珠':
  # 颈部按摩器：两条带弧度的长柄在顶部汇成拱，中段分叉托住两个灰色滚珠。
  for s in [-1,1]:
   bend([(-150,s*50,15),(-70,s*66,15),(20,s*72,15),(95,s*52,16),(120,0,17)],13,'leaf',60)
   bend([(10,s*72,16),(42,s*52,19),(62,s*34,22)],9,'leaf',40)
   O(66,s*33,24,62,62,62,'fabric')
  line((66,-33,24),(66,33,24),10,'leaf')
 elif k=='马':
  # A08 side silhouette and A28 rear view. Fuse the anatomical masses before adding glaze details.
  def stroke(points,c=M):
   pts=[Vector(p) for p in points];rows=[]
   for i in range(len(pts)-1):
    a,b,u,v=pts[max(i-1,0)],pts[i],pts[i+1],pts[min(i+2,len(pts)-1)]
    for j in range(5 if i==len(pts)-2 else 4):
     t=j/4
     rows.append(b+.5*t*(u-a+t*(2*a-5*b+4*u-v+t*(3*(b-u)+v-a))))
   normal=Vector((1,0,0));rings=[]
   for j,p in enumerate(rows):
    tangent=(rows[min(j+1,len(rows)-1)]-rows[max(j-1,0)]).xyz.normalized()
    side=tangent.cross(normal).normalized();normal=side.cross(tangent)
    rings.append([p.xyz+p.w*(normal*cos(k*pi/8)+side*sin(k*pi/8)) for k in range(16)])
   surface(rings,c,cap=True)
  O(0,-4,179,90,196,109,M,R(26))
  O(0,-72,143,86,90,86);O(0,57,210,88,96,114,M,R(-28))
  O(0,54,268,63,84,154,M,R(-11))
  O(0,74,311,52,66,98,M,R(-23))
  O(0,91,334,47,61,52,M,R(-12))
  O(0,117,319,33,85,34,M,R(-34))
  O(0,144,299,35,35,27,M,R(-32))
  for sign in (-1,1):
   x=sign*26;dy=sign*10
   O(x,-71,138,51,79,100,M,R(-22))
   O(x,55,214,42,65,95,M,R(27))
   stroke([(x,-74,151,21),(x,-53,112,17),(x,-92+dy,78,12),(x,-85+dy,69,7),(x,-52+dy,44,7),(x,-50+dy,35,8)])
   if sign<0:leg=[(x,64,212,19),(x,93,223,14),(x,130,227,9),(x,139,210,6),(x,148,181,6),(x,142,172,7)]
   else:leg=[(x,56,211,18),(x,76,210,15),(x,100,195,10),(x,98,172,7),(x,94,157,6),(x,87,153,7)]
   stroke(leg)
   stroke([(sign*13,89,347,8),(sign*15,84,362,7),(sign*19,81,378,1)])
   O(sign*13,94,321,29,39,45,M,R(-17))
   O(sign*23,60,266,22,47,131,M,R(-20))
   O(sign*29,54,214,34,45,93,M,R(-35))
   O(sign*15,99,342,16,29,16,M,R(-12))
  mesh=bpy.data.meshes.new('cast');mesh.from_pydata(V,[],F);mesh.update()
  cast=bpy.data.objects.new('cast',mesh);col.objects.link(cast)
  bpy.context.view_layer.objects.active=cast
  mesh.remesh_voxel_size=.0022
  bpy.ops.object.voxel_remesh()
  smooth=cast.modifiers.new('polish','SMOOTH');smooth.factor=.86;smooth.iterations=11
  dec=cast.modifiers.new('reduce','DECIMATE');dec.ratio=.32
  baked=cast.evaluated_get(bpy.context.evaluated_depsgraph_get()).data
  start();V.extend(v.co.copy() for v in baked.vertices)
  F.extend(tuple(f.vertices) for f in baked.polygons);C.extend([(M,True)]*len(F))
  bpy.data.objects.remove(cast,do_unlink=True);bpy.data.meshes.remove(mesh)
  from mathutils.bvhtree import BVHTree
  neck=BVHTree.FromPolygons(V,F)
  for sign in (-1,1):
   O(sign*20,106,339,7,11,6,'enamel',R(-28))
   stroke([(sign*23,99,343,1),(sign*22,105,344,2),(sign*18,113,338,.6)])
   stroke([(sign*14,138,291,.3),(sign*14,146,292,.6),(sign*10,156,294,.7),(0,160,296,.5)],'mane')
   O(sign*23,107,340,1.4,1.4,1.4,'paper')
   O(sign*15,149,303,5,11,6,'mane',R(22))
   O(sign*14,89,366,7,5,18,'mane',R(21))
   D(sign*26,-49+sign*10,27,20,17,'mane',.74)
   y,z=(138,167) if sign<0 else (82,148)
   line((sign*26,y-6,z-7),(sign*26,y+6,z+7),20,'mane',.68)
   for j in range(8):
    y=76-j*7+3*sin(j*2);z=351-j*13+2*sign
    for strand in range(3):
     x=sign*(13+strand*3+j*.75);offset=4*strand
     stroke([(0,y,z,7),(x,y-16+offset,z-2,7),(x*1.28,y-21+offset,z-15,7),(x*1.29,y-14+offset,z-27,5),(x*1.12,y-22+offset,z-42-7*sin(j),.6)],'mane')
   stroke([(0,102,355,5),(sign*9,116,351,6),(sign*10,125,340,1)],'mane')
  for j in range(-2,3):
   x=j*6
   stroke([(0,-101,158,7),(x,-128,163+j*3,9),(x,-143,139+j*4,11),(x,-133,112+j*5,10),(x,-115,97+j*5,6),(x,-108,81+j*5,1)],'mane')
  for z in (274,269):
   cord=[]
   for i in range(49):
    a=i*pi/24;direction=Vector((cos(a),sin(a),0))
    point=neck.ray_cast(Vector((0,.056,.001*(z-10*sin(a)))),direction)[0]
    cord.append(point*1000+direction*1.8)
   tube(cord,3.1,'red')
  O(0,cord[12].y+2,260,14,8,16,'gold')
  # Lacquered base and porcelain cloud scrolls.
  first=len(V);lathe([(58,0),(63,3),(63,11),(60,15),(54,20)],'enamel')
  for v in V[first:]:v.y*=1.75
  stroke([(0,-13,17,17),(0,23,43,31),(0,7,97,31),(0,35,132,39),(0,43,157,24)],'cloud')
  for sign in (-1,1):
   for y,z,r in [(43,125,30),(5,96,26),(28,58,23),(-53,19,19),(66,22,21),(-12,22,21)]:
    O(sign*25,y,z,r*1.5,2*r,2*r,'cloud' if z>40 else 'red')
    stroke([(sign*(25+.68*r),y+r*(1-i/29)*cos(i*.36),z+r*(1-i/29)*sin(i*.36),r*(.17-i*.004)) for i in range(28)],'paper' if z>40 else 'gold')
 elif k=='数显':
  B(0,0,h/2,w,d,h,M,6);B(0,6,h,w-14,d-24,2,'fabric',1)
  for i in [-1,0,1]:B(i*15,-23,h,10,4,2,'steel')
 elif k=='龙头':
  # Automatic water tap at the tray edge beside the bucket: black column with chrome bands, flat steel spout
  # reaching in over the induction panel (local -y is the spout direction).
  D(0,0,28,58,56,'black');D(0,0,60,52,10,'steel');D(0,0,96,48,64,'black')
  D(0,0,132,52,10,'steel');D(0,0,166,46,60,'black');D(0,0,198,52,8,'steel')
  B(0,-58,202,36,184,16,'steel',7);B(0,-146,193,34,30,12,'steel',5)
  D(0,20,205,28,14,'black')
 elif k=='线':
  if id=='phone.cable':
   # Loose charging lead: separate item, so the handset keeps its own outline.
   l=100
   bend([(w/2,0,h/2),(l-9,0,1),(l+12,1,-14),(l+49,-52,-430),(l+40,-113,-705),(l+114,-185,-845),(4610-root.location.x*1000,-4350-root.location.y*1000,-870)],3,'paper',90)
  else:tube([(40*cos(i*.15),i*8-380,6) for i in range(96)],4,M)
 elif k=='夹':
  B(0,0,9,w,d,18,M,3)
  for y in [-12,12]:path([(0,y,12),(-38,y,24),(-39,0,24)],2,'steel')
 elif k=='底托':
  D(0,0,64,w,40)
  for j in range(5):O(192*cos(j*1.257),192*sin(j*1.257),24,44,51,48,'black')
 elif k=='盆栽':foliage()
 elif k=='风扇':
  D(0,0,22,410,44);D(0,0,457,48,898);D(0,0,981,29,469,'steel')
  z=h-248
  line((0,-69,z),(0,157,z),121)
  for i in range(6):ring(0,-76,z,42+i*40,4,M,'Y')
  for i in range(36):
   x,y=242*cos(i*pi/18),242*sin(i*pi/18)
   path([(0,-79,z),(x,-75,z+y),(x,35,z+y),(0,61,z)],3)
  flush('grille')
  for i in range(5):
   a=i*2*pi/5;O(125*cos(a),-15,z+125*sin(a),198,37,100,'leather',R(-72*i,'Y'))
  flush('rotor')
  ob=list(col.objects)[-1]
  ob.data.transform(Matrix.Translation((0,0,-z*.001)));ob.location.z=z*.001
 elif k=='白板':
  B(0,0,1450,w,39,1020,'black',13);B(0,0,1450,w-32,45,985,M,9)
  for s in [-1,1]:
   x=s*(w/2-22);B(x,0,859,37,42,1590,'black',4);B(x,0,81,57,d,44,'black',7)
   for y in [-215,215]:O(x,y,34,41,70,68,'black')
  B(0,-55,924,780,85,12,'steel');O(-550,-31,1830,65,23,54,'black')
 elif k=='车':
  for x in [-531,531]:
   ring(x,0,337,314,46,M,'Y',56);ring(x,0,337,286,13,'steel','Y',48)
   line((x,-69,337),(x,69,337),46,'steel')
   for i in range(28):line((x,28*(-1)**i,337),(x+285*cos(i*pi/14),0,337+285*sin(i*pi/14)),3,'steel')
  q=(-93,0,307);s=(-240,0,802);f=(355,0,859);j=(388,0,702)
  path([q,s,f,j,q],49);line(q,j,63)
  for y in [-47,47]:
   path([s,(-531,y,337),q],24);line(j,(531,y,337),41,'steel')
  line(s,(-279,0,943),36,'steel');O(-309,0,960,263,149,78)
  path([f,(344,0,971),(428,0,995)],31);path([(382,-251,1044),(428,0,995),(382,251,1044)],25)
  line((39,0,425),(164,0,542),68,'steel');line((164,0,542),(184,0,560),43,'gold')
  path([(382,-241,1044),(316,-172,908),(340,-102,775),(467,-41,493)],6,'black')
  for r in [45,75,98]:ring(-93,-61,307,r,9,'steel','Y')
  path([(-93,-68,406),(-531,-68,380),(-556,-68,302),(-93,-68,209)],6,'steel')
  for i in [-1,1]:
   line((-93,i*78,307),(-93+i*128,i*83,307+i*91),21,'steel')
   B(-93+i*128,i*123,307+i*91,75,107,21,M,3)
 elif k=='头盔':
  # Hung from the handlebar by its straps, opening upward: the shell hangs below, the liner and pads show inside.
  A='blue' if id=='helmet2' else 'red';n=40
  def dome(x,y):
   r=min(.999,math.hypot(x/(128 if x>0 else 148),y/112))
   return 150*sin(math.acos(r**(1/.7)))
  def shell(k,zi):
   rows=[]
   for j in range(13):
    a=j/12*pi/2;r=max(.02,cos(a)**.7)
    rows.append([(k*r*(128 if cos(u)>0 else 148)*cos(u),k*r*112*sin(u),zi-150*sin(a)) for u in [2*pi*i/n for i in range(n)]])
   return rows
  surface(shell(1,0),M,flip=True)
  surface(shell(.93,-6),'paper',flip=False)
  surface([[((128 if cos(u)>0 else 148)*1.012*cos(u),112*1.012*sin(u),z) for u in [2*pi*i/n for i in range(n)]] for z in (-11,9)],A)
  O(0,0,-34,196,168,18,'blue')
  for i in range(-2,3):
   L=78*(1-abs(i)*.2)
   for sx in (-1,1):
    xa,xb=(18,18+L) if sx>0 else (-18-L,-18)
    surface([[(x,i*36-8+j*4,-dome(x,i*36-8+j*4)-2.5) for x in [xa+(xb-xa)*k/6 for k in range(7)]] for j in range(5)],'black',loop=False,flip=True)
    surface([[(x,i*36-8+j*4,-dome(x,i*36-8+j*4)*.93+6) for x in [xa+(xb-xa)*k/6 for k in range(7)]] for j in range(5)],'black',loop=False)
  B(124,0,-14,36,150,9,'black',4,R(12,'Y'))
  objs={o['id']:o for o in read('objects')};bk=objs['bike'];br=radians(bk['rotation'])
  dx=(root.location.x-bk['position'][0]*.001)*1000;dy=(root.location.y-bk['position'][1]*.001)*1000
  ly=max(-251,min(251,-dx*sin(br)+dy*cos(br)))
  bar=Vector(bk['position'])*.001+Matrix.Rotation(br,3,'Z')@Vector((428-46*abs(ly)/251,ly,995+49*abs(ly)/251))*.001
  rr=radians(-objs[id]['rotation']);c,s=cos(rr),sin(rr);off=(bar-root.location)*1000
  bx,by,bz=off.x*c-off.y*s,off.x*s+off.y*c,off.z
  for sd in (-1,1):bend([(sd*96,0,-8),(sd*64,0,bz*.5),(bx,by,bz+6)],3.5,'black',40)
 elif k=='球包':
  lathe([(152,0),(163,15),(165,47),(154,69),(146,233),(161,645),(168,758),(155,831)])
  pad((-139,2,355),(154,253,521),'red',-3,0,0,.47)
  pad((-148,8,663),(126,298,214),M,7,0,0,.38)
  for i in range(6):
   y=(i-2.5)*47;top=963+48*(i%3)
   line((-34,y,788),(-59,y,top),16,'steel')
   O(-77,y,top,103,45,52,'black',R(25,'Y'))
  rows=[]
  for z,r,x in [(769,169,0),(842,183,23),(1113,171,2),(1268,155,-16),(1323,105,-85)]:
   rows.append([(x+r*cos(a*.036-2.39),r*.96*sin(a*.036-2.39),z+6*sin(a*.108)) for a in range(134)])
  surface(rows,M,False);surface(rows,M,False,flip=True)
  for s in [0,-1]:tube([row[s] for row in rows],6,'red')
  pad((-66,0,1273),(298,267,98),M,0,0,0,.42)
  for z in [55,761]:ring(0,0,z,166,14,'black')
  bend([(-158,-106,180),(-219,-71,484),(-185,9,618)],7,'paper',68)
  bend([(-61,139,234),(-130,180,530),(-89,165,783)],35,'black',93)
 elif k=='茶盘':
  # Teak-framed tray, narrower than the tabletop: a large grey stone slab fills the middle, the water end
  # (-y local) carries a black induction panel, the +y end is left for the loose tea tools.
  w2,d2=w*.5,d*.5;bd=34
  B(0,0,26,w-40,d-40,52,'dark',4)
  for sg in (-1,1):
   B(sg*(w2-bd/2),0,40,bd,d,80,M,9)
   B(0,sg*(d2-bd/2),40,w-bd*2,bd,80,M,8)
   for t in (-1,1):
    B(sg*(w2-18),t*(d2-18),81.5,40,40,5,'gold',6)
    B(sg*(w2-18),t*(d2-18),83,17,17,2.4,'dark',1.5)
  B(0,96,65,w-bd*2-4,600,30,'stone',3)
  B(0,-300,66,w-bd*2-4,192,32,'black',4)
  for x in (-105,98):
   ring(x,-300,83,76 if x<0 else 86,1.2,'gold');ring(x,-300,83,70 if x<0 else 80,.8,'gold')
  for i in range(7):D(-48+i*16,-212,82.8,4 if i%2 else 2.4,1,'gold')
  for i in range(3):
   a=i*2.1;line((86+13*cos(a),-246+13*sin(a),82.8),(86+30*cos(a),-246+30*sin(a),82.8),1.8,'gold')
 elif k=='咖啡机':
  # Front faces local -Y. The projecting grip points toward the sofa after placement.
  B(0,0,14,190,260,28,M,12,segs=6)
  B(0,56,140,173,145,254,M,16,segs=6)
  B(0,103,149,175,55,226,'enamel',13)
  B(0,2,241,182,251,92,M,16,segs=7)
  B(0,0,285,164,220,6,'steel',3)
  for i in range(12):B(0,i*17-94,288,110,4,4,'steel',1.9)
  B(0,-124,242,112,6,64,'enamel',3)
  line((0,-126,239),(0,-139,239),39,M)
  ring(0,-139,239,18,.8,'steel','Y')
  B(0,-139,253,1.5,1,7,'white')
  for i in range(-2,3):
   a=i*.58;line((22*sin(a),-128,239+22*cos(a)),(25*sin(a),-128,239+25*cos(a)),1.3,'paper')
  for z in [221,232]:line((-43,-126,z),(-43,-129,z),3,'green' if z==221 else 'red')
  line((88,-71,252),(102,-71,252),27,'enamel')
  B(0,-77,190,113,92,25,'enamel',11)
  B(0,-124,191,39,3,10,'steel',1.4)
  B(0,-126,191,34,2,8,M,1)
  for i in range(-4,5):B(i*3,-127,191,1.7,1,4 if i%3 else 5,'steel',.4)
  for z,r,l in [(173,76,15),(152,56,30),(135,38,6)]:D(0,-78,z,r,l,'steel',1.1)
  for x in [-10,10]:D(x,-78,129,7,11,'steel')
  line((0,-95,156),(0,-127,156),22,'steel')
  line((0,-120,156),(0,-236,150),28,'enamel',1.18)
  line((0,-235,150),(0,-239,150),31,M,.88)
  bend([(69,-92,201),(69,-92,183),(111,-98,177),(111,-98,99)],3,'steel',12)
  line((111,-98,172),(111,-98,156),10,'enamel')
  B(0,-73,28,174,102,5,'enamel',2)
  for i in range(10):B(0,-113+i*9,31,144,3,2,'steel',.9)
  first=len(V)
  lathe([(24,32),(29,35),(34,53),(39,108),(37,109),(32,55),(26,40),(2,40)],'glass')
  for v in V[first:]:v.y-=.078
  D(0,-78,62,54,52,'mane',1.22);D(0,-78,89,56,4,'chestnut',1.24);D(0,-78,91,58,1.6,'chestnut',1.24)
 elif k=='消毒容器':
  # Flat stainless drum with a clear lid and a bar handle.
  D(0,0,h*.4,w*.96,h*.8,'steel')
  D(0,0,h*.82,w*.9,6,'steel')
  D(0,0,h*.88,w,10,'glass')
  path([(-w*.28,0,h*.9),(-w*.28,0,h+16),(w*.28,0,h+16),(w*.28,0,h*.9)],7,'steel')
 elif k in ['杯','壶']:vessel()
 elif k in ['罐','工具','桶','筒','瓶','花器']:
  if id=='bottle':
   # 六神驱蚊花露水喷雾瓶：直筒微锥高瓶（下粗上细、平顶），顶面接竖纹喷头座、喷雾泵头和透明保护盖。
   lathe([(22.0,0),(24.3,2.4),(24.9,6.5),(24.5,45),(23.7,100),(22.7,152),(22.1,161.5),(21.4,164.2),(20.0,165.2),(17.0,165.2)],'liquor')
   lathe([(12.4,165.0),(13.4,165.8),(13.4,167.0),(12.7,167.8),(12.7,181.0),(12.0,182.4),(9.5,182.6),(8.0,182.6)],'liquor')
   for i in range(30):
    a=i*pi/15
    line((12.72*cos(a),12.72*sin(a),168.6),(12.72*cos(a),12.72*sin(a),180.8),1.25,'liquor')
   ring(0,0,181.8,12.3,1.3,'liquor')
   D(0,0,184.4,13.6,5.2,'white')
   lathe([(6.3,186.6),(7.4,187.6),(7.4,191.6),(6.6,194.4),(5.2,196.4),(4.0,197.6),(2.0,198.2),(0,198.2)],'glassfrost')
   D(0,2.4,199.2,3.4,2.2,'steel')
   lathe([(9.2,182.4),(10.0,183.6),(10.0,206.4),(9.4,209.0),(8.0,210.4),(4.5,210.8),(0,210.8)],'glassfrost')
   rows=[[((24.95-(z-6.5)*.0152+.55)*sin(a),(24.95-(z-6.5)*.0152+.55)*cos(a),z) for a in [radians(-66+i*132/18) for i in range(19)]] for z in (14,55,98,148)]
   surface(rows,'label',loop=False,flip=True)
   return
  if id=='water':
   lathe([(139,0),(155,9),(160,29),(160,64),(154,74),(154,119),(162,130),(162,153),(156,162),(156,287),(163,297),(163,322),(157,337),(153,368),(142,393),(116,416),(72,432),(40,440),(35,461),(35,494)])
   D(0,0,489,87,38,'blue');D(0,0,468,94,9,'white')
   bend([(0,0,505),(0,44,559),(22,212,566),(16,338,558)],4,'white',55)
   return
  if id=='bin':
   lathe([(116,0),(120,7),(144,303),(148,317),(148,330),(143,330),(138,318),(115,15),(100,12)])
   for j in range(26):
    a=j*pi/13;line((117*cos(a),117*sin(a),8),(145*cos(a),145*sin(a),303),4,'black')
   ring(0,0,310,147,11,'black')
   return
  if id=='teabin':
   # Round oak tea caddy: softly bulging staves, two steel hoops, a darker lipped lid and a brass knob.
   hb=h-40
   lathe([(w*.455,0),(w*.49,8),(w*.50,hb*.3),(w*.495,hb*.72),(w*.465,hb-2),(w*.46,hb)],'oak')
   for z in (hb*.2,hb*.76):ring(0,0,z,w*.50,12,'steel')
   lathe([(w*.475,hb),(w*.505,hb+4),(w*.505,hb+14),(w*.47,hb+18),(w*.40,hb+18)],'teak')
   D(0,0,hb+20,w*.94,4,'teak')
   D(0,0,hb+25,w*.17,6,'gold')
   O(0,0,hb+33,w*.115,w*.115,14,'gold')
   return
  if k=='花器':
   for i in [-1,1]:
    for j in [-1,1]:D(132*i,132*j,228,16,456,'steel')
   D(0,0,456,408,22,'oak')
  l=465 if k=='花器' else 0
  height=h-l if k not in ['工具','壶'] else h*.66
  D(0,0,l+height/2,w*.79,height,M,1.22)
  D(0,0,l+height+1,w*.86,3,'dark')
  ring(0,0,l+height,w*.47,6,'gold' if k=='花器' else M)
  if k=='花器':
   for i in range(24):
    u=pi*i/12;O(185*cos(u),185*sin(u),h,40,41,28,'gold');O(175*cos(u),175*sin(u),629+34*sin(4*u),19,19,29,'dark')
  if k in ['罐','筒','瓶']:D(0,0,height*.98,w,18,'black' if k=='筒' else 'gold')
  if k=='工具':
   for i in range(5):line((i*11-22,0,96),(i*18-36,10*(-1)**i,h-i*9),11,'dark')
 elif k in ['书','相框','盒','纸箱']:
  if k=='相框':B(0,0,h/2,w,d,h,M,5);B(0,-d/2,h/2,w-36,6,h-36,'photoB' if id=='frame0' else 'photoA')
  elif k=='书':
   B(0,0,h/2,w-3,d-3,h-3,'paper',2)
   for z in [1,h-1]:B(0,0,z,w,d,2)
   B(0,d/2,h/2,w,4,h)
  elif k=='纸箱':
   # Open kraft carton: four walls, a floor, a dark interior and two flaps folded outward.
   t=8
   B(0,0,3,w,d,6,M,2)
   for i in (-1,1):
    B(i*(w/2-t/2),0,h/2,t,d,h,M,2);B(0,i*(d/2-t/2),h/2,w-2*t,t,h,M,2)
    B(0,i*d*.62,h+46,w,7,132,M,0,R(-i*43))
   B(0,0,h-70,w-2*t,d-2*t,3,'dark')
  else:
   B(0,0,h/2,w,d,h,M,7);B(0,0,h,w-12,d-12,3,'dark')
   B(0,0,h,w*.47,d*.28,19,'paper',6)
 elif k=='打气筒':
  # Floor pump by the bike's rear wheel: foot plate, black barrel, steel collar, T-handle, gauge and a hose curling down.
  B(0,0,9,w*.82,d*.66,18,'black',7);B(0,0,22,w*.32,d*.34,10,'dark',4)
  D(0,0,330,50,h*.9,'black')
  D(0,0,64,58,34,'steel');D(0,0,96,58,8,'steel')
  D(0,0,h-52,22,46,'steel')
  line((-w*.42,0,h-22),(w*.42,0,h-22),26,'black')
  for sg in (-1,1):B(sg*w*.42,0,h-22,34,40,38,'black',11)
  O(0,-24,118,52,16,52,'steel');O(0,-30,118,42,10,42,'paper')
  bend([(22,6,h-70),(58,18,h-108),(76,34,h-240),(52,62,h-410),(80,96,h-560),(128,108,h-640),(186,118,h-662)],5,'black',55)
  B(192,120,h-662,34,22,14,'steel',4)
 elif k=='鞋':
  for x in [-62,62]:O(x,0,17,109,d,34);O(x,45,48,109,112,70)
 else:B(0,0,h/2,w,d,h,M,2)
# Upholstered seating gets weighted normals so bevels and tubes read as round, not faceted.
SOFT={'沙发','转椅','椅子','凳'}
for a in read('objects'):
 id,k,M=a['id'],a['category'],a['material'];w,d,h=a['dimensionsMm']
 cn='ODT.'+stage+a['zone'];col=sc.collection.children.get(cn)
 if not col:col=bpy.data.collections.new(cn);sc.collection.children.link(col)
 root=bpy.data.objects.new(id,None);col.objects.link(root);root['itemId']=id;root['ODT']=True;root.empty_display_size=.04
 root.location=Vector(a['position'])*.001;root.rotation_euler.z=radians(a['rotation'])
 start();model();flush('lead_'+id if id in ['phone','strip'] else id+'_body',k in SOFT)
bpy.context.view_layer.update()
for area in (bpy.context.screen.areas if bpy.context.screen else []):
 if area.type=='VIEW_3D':
  s=area.spaces.active;s.overlay.show_overlays=False;s.shading.color_type='MATERIAL';s.shading.show_cavity=True;s.shading.show_shadows=True
  v=s.region_3d;v.view_perspective='ORTHO';v.view_location=(2.8,-3,1);v.view_distance=10;v.view_rotation=Vector((4,-6,-6)).to_track_quat('-Z','Y')
assert len([o for o in sc.objects if o.get('ODT') and not o.parent])==len(read('objects'))
bpy.data.libraries.write(str(P/'blender'/(stage+'.blend')),{sc},compress=True)
bpy.ops.export_scene.gltf(filepath=str(P/'models'/(stage+'.glb')),use_active_scene=True,export_extras=True,export_format='GLB',export_apply=True)

if not gray:
 for ix,col in enumerate(sc.collection.children):
  if not col.name.startswith('ODT.'+stage):continue
  for o in sc.objects:o.select_set(col in list(o.users_collection))
  bpy.ops.export_scene.gltf(filepath=str(P/'models'/(col.name.split(stage)[1]+'.glb')),use_selection=True,export_extras=True,export_format='GLB',export_apply=True)
 for o in sc.objects:o.select_set(False)
