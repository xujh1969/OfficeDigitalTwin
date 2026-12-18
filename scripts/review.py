import cv2 as c,json,numpy as np
from pathlib import Path
items=json.loads(Path('data/objects.json').read_text('utf8'))
ids=[a['id'] for a in items]
out=Path('references/details');out.mkdir(exist_ok=True)
for key,boxes in {
'1_8':{'horse':(54,49,132,160),'mic':(74,140,137,213),'tower':(105,225,220,390)},
'1_28':{'horse':(66,85,162,252),'plant':(125,188,220,390)},
'2_16':{'bigplant':(76,36,200,300),'plantbase':(88,259,176,313)},
'2_43':{'chair':(43,25,220,309),'lumbar':(106,124,171,207)},
'2_42':{'chair':(72,15,220,309)},
'2_63':{'guest0':(0,4,164,195),'guest1':(5,121,220,390)},
'2_90':{'bike':(0,87,220,390),'saddlebag':(41,177,112,239)},
'2_89':{'helmet':(142,148,194,221),'bike':(0,110,220,390)},
'2_106':{'tube':(42,72,119,390),'vine':(95,95,220,390)},
'2_68':{'kettle':(90,171,160,255),'cup1':(121,136,162,178),'tray':(0,32,220,302)},
'2_14':{'fridge':(61,48,184,245),'fan':(122,81,186,241),'carton':(64,1,154,66)},
'2_128':{'frame0':(35,50,91,128),'frame1':(101,54,176,135),'sofa1':(0,120,220,337)},
'2_34':{'meter1':(1,177,69,231),'meter2':(116,204,187,262),'clip':(28,316,76,374)},
'1_23':{'monitor.base':(0,58,220,288),'stand':(28,235,214,341),'card':(64,227,120,271)}
}.items():
 img=c.imread('references/'+key+'.jpg');a=img.copy()
 for id,box in boxes.items():
  x,y,r,b=[round(i*1080/220) for i in box]
  c.imwrite(str(out/(id+'-'+key+'.png')),img[y:b,x:r])
  c.rectangle(a,(x,y),(r,b),(30,190,255),5);c.putText(a,str(ids.index(id)+1),(x+4,y+52),0,1.7,(30,190,255),5)
 c.imwrite('qa/marks'+key+'.jpg',a)
v=json.loads(Path('qa/visibility.json').read_text())
assert not v['bad'] and set(v['views'])==set(ids)
Path('data/item_views.json').write_text(json.dumps(v['views'],indent=1))
pairs=[]
for i in [3,14,42,64,68,89]:
 pairs.append(np.hstack([c.resize(c.imread(f),(216,384)) for f in [f'references/local/{i}.jpg',f'qa/render{i}.png']]))
c.imwrite('qa/pairs.jpg',np.vstack([np.hstack(pairs[:3]),np.hstack(pairs[3:])]))
