"""Replace just tea accessories and the horse in the current master, preserving the original textures."""
from pathlib import Path
import bpy,json,struct,copy
P=Path(__file__).resolve().parents[1]
work=P/'qa/tea-build'
assert bpy.app.background
def unpack(file):
 b=file.read_bytes()
 n=struct.unpack_from('<I',b,12)[0]
 return json.loads(b[20:20+n]),bytearray(b[n+28:])
def item(doc,key):
 nodes=[n for n in doc['nodes'] if n.get('extras',{}).get('itemId')==key]
 return next(n for n in nodes if 'children' in n),next(n['mesh'] for n in nodes if 'mesh' in n)
source,payload=unpack(work/'models/office.glb')
items={a['id']:a for a in json.loads((work/'data/objects.json').read_text('utf8'))}
shapes=['horse','tray','coffee']
def update(filename):
 doc,b=unpack(P/'qa/tea-original'/filename)
 original=copy.deepcopy(doc)
 changed=set()
 def attribute(i):
  a=copy.deepcopy(source['accessors'][i])
  v=source['bufferViews'][a['bufferView']].copy()
  start=v.get('byteOffset',0)
  b.extend(bytes(-len(b)%4))
  v['byteOffset']=len(b)
  b.extend(payload[start:start+v['byteLength']])
  a['bufferView']=len(doc['bufferViews'])
  doc['bufferViews'].append(v)
  doc['accessors'].append(a)
  return len(doc['accessors'])-1
 for key,a in items.items():
  if filename not in ['office.glb',a['zone']+'.glb']:continue
  src,index=item(source,key)
  parent,idx=item(doc,key)
  parent['translation']=src['translation']
  if 'rotation' in src:parent['rotation']=src['rotation']
  else:parent.pop('rotation',None)
  if key not in shapes:continue
  changed.add(idx)
  mesh=copy.deepcopy(source['meshes'][index])
  mesh['name']=doc['meshes'][idx]['name']
  for prim in mesh['primitives']:
   mat=source['materials'][prim['material']]
   if mat['name'] not in [x['name'] for x in doc['materials']]:doc['materials'].append(mat)
   prim['material']=[x['name'] for x in doc['materials']].index(mat['name'])
   prim['indices']=attribute(prim['indices'])
   prim['attributes']={k:attribute(v) for k,v in prim['attributes'].items()}
  doc['meshes'][idx]=mesh
 b.extend(bytes(-len(b)%4))
 doc['buffers'][0]['byteLength']=len(b)
 j=json.dumps(doc,separators=(',',':')).encode()
 j+=b' '*(-len(j)%4)
 out=work/filename
 out.write_bytes(struct.pack('<4sIII4s',b'glTF',2,len(j)+len(b)+28,len(j),b'JSON')+j+struct.pack('<I4s',len(b),b'BIN\0')+b)
 check,data=unpack(out)
 assert check.get('images',[])==original.get('images',[])
 assert all(x==check['meshes'][i] for i,x in enumerate(original['meshes']) if i not in changed)
 assert all(n==check['nodes'][i] for i,n in enumerate(original['nodes']) if n.get('extras',{}).get('itemId') not in items)
 print(filename,len(check['meshes'])-len(changed),'unchanged meshes',len(check.get('images',[])),'images')
for f in ['office.glb','茶具区.glb','主办公桌.glb']:update(f)
sc=bpy.context.scene
from math import radians
from mathutils import Vector
with bpy.data.libraries.load(str(work/'blender/office.blend')) as (old,new):
 new.meshes=[key+'_body' for key in shapes]
for key,a in items.items():
 ob=next(o for o in sc.objects if o.get('itemId')==key and o.type=='MESH')
 ob.parent.location=Vector(a['position'])*.001
 ob.parent.rotation_euler.z=radians(a['rotation'])
 if key not in shapes:continue
 old=ob.data
 ob.data=new.meshes[shapes.index(key)]
 if not old.users:bpy.data.meshes.remove(old)
 ob.data.name=key+'_body'
 for i,mat in enumerate(ob.data.materials):
  if mat.name.endswith('.001'):ob.data.materials[i]=bpy.data.materials[mat.name[:-4]]
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(work/'office.blend'),compress=True)
