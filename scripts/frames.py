import cv2 as c,numpy as np,subprocess,csv
out=csv.writer(open('references/references.csv','w',newline='',encoding='utf-8-sig'))
out.writerow(['video','pts','key','zone','objects','use','confidence'])
for n,end in [(1,32),(2,153)]:
 f=f'input/video{n}.mp4'
 ts=sorted(float(x.split(',')[0]) for x in subprocess.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','packet=pts_time','-of','csv=p=0',f]).decode().splitlines() if x)
 cap=c.VideoCapture(f); rows=[];best={}; prev=None
 for i,t in enumerate(ts):
  if not cap.grab():break
  if i%5:continue
  _,a=cap.retrieve(); b=c.resize(a,(144,256),interpolation=c.INTER_AREA)
  g=c.cvtColor(b,c.COLOR_BGR2GRAY)
  if prev is not None and c.absdiff(prev,g).mean()>65:print('cut?',n,t)
  prev=g
  k=int(t); score=c.Laplacian(g,c.CV_64F).var()*(1-(g>250).mean())
  if score>best.get(k,[0])[0]:best[k]=score,t,a
  if i%15==0:
   c.putText(b,str(round(t,2)),(2,20),0,.5,(0,255,255),2);rows.append(b)
  if k-1 in best:
   _,u,img=best.pop(k-1);id=f'{n}_{k-1}'
   c.imwrite('references/'+id+'.jpg',img,[1,97])
   z='主桌 电脑与摆件' if n==1 else next(v for l,v in [(10,'入口 门'),(26,'会客 沙发冰箱'),(38,'窗边 椅'),(66,'办公 桌椅'),(73,'茶几 茶具'),(86,'隔断 白板'),(110,'储物 车柜'),(135,'会客 茶几沙发'),(200,'顶面 梁灯')] if u<l)
   out.writerow([f,u,id,*z.split(),'形状与布局','中'])
 for j in range(0,len(rows),40):
  r=rows[j:j+40];r+=[np.zeros_like(b)]*(40-len(r));c.imwrite(f'references/s{n}_{j}.jpg',np.vstack([np.hstack(r[i:i+8]) for i in range(0,40,8)]))
