"""Replace just the backpack in the current master, preserving the original textures."""
from pathlib import Path
import bpy,json,struct,copy
P=Path(__file__).resolve().parents[1]
work=P/'qa/pack-build'
assert bpy.app.background
def unpack(file):
 b=file.read_bytes()
 n=struct.unpack_from('<I',b,12)[0]
 return json.loads(b[20:20+n]),bytearray(b[n+28:])
def bag(doc):
 nodes=[n for n in doc['nodes'] if n.get('extras',{}).get('itemId')=='bag']
 return next(n for n in nodes if 'children' in n),next(n['mesh'] for n in nodes if 'mesh' in n)
source,payload=unpack(work/'models/office.glb')
src,index=bag(source)
def update(filename):
 doc,b=unpack(P/'models'/filename)
 original=copy.deepcopy(doc)
 parent,idx=bag(doc)
 parent['translation']=src['translation']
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
 assert check['images']==original['images']
 assert all(x==check['meshes'][i] for i,x in enumerate(original['meshes']) if i!=idx)
 assert all(n==check['nodes'][i] for i,n in enumerate(original['nodes']) if n.get('extras',{}).get('itemId')!='bag')
 print(filename,len(check['meshes'])-1,'unchanged meshes',len(check['images']),'images')
for f in ['office.glb','会客区.glb']:update(f)
sc=bpy.context.scene
ob=next(o for o in sc.objects if o.get('itemId')=='bag' and o.type=='MESH')
with bpy.data.libraries.load(str(work/'blender/office.blend')) as (old,new):
 new.meshes=['bag_body']
ob.data=new.meshes[0]
for i,mat in enumerate(ob.data.materials):
 base=mat.name.rsplit('.',1)[0]
 if base in bpy.data.materials:ob.data.materials[i]=bpy.data.materials[base]
x,z,y=src['translation']
ob.parent.location=(x,-y,z)
bpy.context.view_layer.update()
bpy.ops.wm.save_as_mainfile(filepath=str(work/'office.blend'),compress=True)
