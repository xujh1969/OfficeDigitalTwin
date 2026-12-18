import csv,cv2 as c,numpy as np,json,pathlib,struct
from PIL import Image,ImageDraw,ImageFont
P=pathlib.Path
items=json.load(open('data/objects.json',encoding='utf8'))
ids={a['id'] for a in items}
assert len(ids)==len(items) and all(a['description'] for a in items)
b=P('models/office.glb').read_bytes()
assert b[:4]==b'glTF' and len(b)==struct.unpack_from('<I',b,8)[0]
g=json.loads(b[20:20+struct.unpack_from('<I',b,12)[0]])
assert ids=={n['extras']['itemId'] for n in g['nodes'] if 'itemId' in n.get('extras',{})}
assert all(v.get('byteOffset',0)+v['byteLength']<=g['buffers'][0]['byteLength'] for v in g['bufferViews'])
assert not g.get('images')
for n in g['nodes']:
 if n['name'].startswith('deskFixed') and 'mesh' in n:
  acc=[g['accessors'][p['attributes']['POSITION']] for p in g['meshes'][n['mesh']]['primitives']]
  hi=np.max([a['max'] for a in acc],0);lo=np.min([a['min'] for a in acc],0)
  out=[float(round(x*1000,3)) for x in [(hi-lo)[2],(hi-lo)[0],hi[1]]]
  m=json.load(open('input/measurements.json',encoding='utf8'))
  assert out==[m['deskLength'],m['deskDepth'],m['deskHeight']],out
  print('desk',out)
  P('qa/desk.json').write_text(json.dumps(out))
table={r['key']:r['pts'] for r in csv.DictReader(open('references/references.csv',encoding='utf-8-sig'))}
cams=[
 [3,[.65,1.55,-.52],[2.27,.29,3.5],75,[(0,0,1,.4)]],
 [14,[1.04,1.54,2.62],[.73,.6,5.04],70,[(0,0,.9,.27)]],
 [42,[4.69,1.42,5.21],[4.92,.34,3.60],70,[(0,0,1,.19)]],
 [64,[1.82,1.59,4.78],[1.72,.34,3.05],70,[(0,0,1,.22)]],
 [68,[2,1.47,4.21],[1.48,.36,3],68,[(0,0,1,.36),(0,.79,1,1)]],
 [89,[2.12,1.47,.98],[3.75,.79,.32],69,[(0,.37,1,.96)]]]
P('references/local').mkdir(exist_ok=True)
for i,p,t,f,rect in cams:
 a=c.imread(f'references/2_{i}.jpg')
 for x,y,u,v in rect:
  roi=a[int(y*1920):int(v*1920),int(x*1080):int(u*1080)]
  roi[:]=c.resize(c.resize(roi,(14,14),interpolation=c.INTER_AREA),roi.shape[1::-1],interpolation=c.INTER_NEAREST)
 c.imwrite(f'references/local/{i}.jpg',a)
 if P(f'qa/render{i}.png').exists():c.imwrite(f'qa/overlay{i}.jpg',c.addWeighted(a,.5,c.imread(f'qa/render{i}.png'),.5,0))
P('references/local/views.json').write_text(json.dumps([[i,p,t,f,table['2_'+str(i)]] for i,p,t,f,_ in cams]))
im=Image.new('RGB',(1900,1640),'#faf8f4');draw=ImageDraw.Draw(im)
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',18)
draw.text((50,25),'入口  0 → +X  5740 mm　｜　↓ −Y 室内 5980 mm　｜　窗朝图下方',font=font,fill='#153936')
for j,a in enumerate(items):
 x,y,z=a['position'];w,d,h=a['dimensionsMm']
 if abs(a['rotation'])==90:w,d=d,w
 x=55+x*.15;y=115-y*.15
 if z<50 and a['id']!='hall':
  draw.rectangle((x-w*.075,y-d*.075,x+w*.075,y+d*.075),outline='#49796b',width=3)
 if a['zone']!='建筑' and a['id'] not in ['ac','light0','light1']:draw.text((x,y),str(j+1),font=font,fill='#87331d',anchor='mm')
 draw.text((975+(j//34)*285,55+44*(j%34)),f"{j+1:02} {a['name']} {a['id']}",font=font,fill='#153936')
im.save('qa/index.png')
