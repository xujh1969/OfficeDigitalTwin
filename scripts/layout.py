import json,pathlib
P=pathlib.Path('data')
def read(f):return json.loads(f.read_text('utf8'))
def save(f,v):(P/(f+'.json')).write_text(json.dumps(v,ensure_ascii=False,indent=1),'utf8')
m=read(pathlib.Path('input/measurements.json'))
X,Y,H,L,D,T,E,S,W,A=[m[k] for k in 'roomAlongGlass roomPerpendicular slabHeight deskLength deskDepth deskHeight returnExtension sillHeight doorWidth doorHeight'.split()]
assert D+E==m['returnLength']
R=m['returnDepth'] or 500
save('resolved',dict(original=m,returnWidth=R,basis='B46 接缝与椅面宽度近似，门按洞口暂定',leaf=W-60,frame=30,opening=W))
save('scene_layout',dict(origin='门洞靠沙发侧墙脚',axes='+X 沿隔断指向柜，-Y 室内，Z向上',unit='mm',bounds=[[0,-Y,0],[X,0,H]],desk=[3820,-3690,T]))
save('materials',{k:v for k,v in zip('wall beam glass black leather steel wood oak seat tan fabric green leaf white blue red gold paper dark violet rug light weave screenA screenB photoA photoB kraft glassfrost fridgelight phoneScreen liquor label platesign nylon flask stone enamel chestnut mane cloud teak copper'.split(),'eeeae3 787977 b5d9e6 202127 302e31 b3b7bb 873426 ba7949 765348 b68461 92918c 366128 80ad33 f5f2e8 236ba4 a52d30 c59955 e8dcc4 421d19 bb44ff 796f5f fff6dc 796f5f 0b0d10 0b0d10 e8dcc4 e8dcc4 b08a5e d5e7ee fff2cc 0b0d10 8fd6d2 8fd6d2 1b1c1f 27272c 4977aa 8d867c 141518 96562a 441f1b cbe0df bd8741 7e4426'.split())})
save('camera_views',dict(入口=[[1.08,1.62,1.09],[2.85,1.17,4.19]],桌前=[[2.18,1.55,3.86],[3.9,1.1,3.68]],桌后=[[5.37,1.62,4.84],[3.77,1.03,3.48]],茶几=[[1.48,1.65,4.55],[1.45,.49,3]],窗边=[[2.1,1.62,3.98],[3.36,1.48,6.27]],储物角=[[3.16,1.51,1.96],[5.46,1,1.86]]))
items=[]
def add(id,name,kind,mat,x,y,z,w,d,h,detail,angle=0):
 items.append(dict(id=id,name=name,zone=zone,category=kind,material=mat,position=[x,-y,z],dimensionsMm=[w,d,h],rotation=angle,node=id,viewId=id,description=detail+'。',shapeSource=ref+'，背面遮挡按同类补全',sizeSource='实测约束' if id in ['desk','door','floor'] else '估算',evidence=[ref],aliases=id.split('.')))
zone='建筑';ref='B02/26/140/151'
# Both window-side corners are cut at 45°: the 1466 mm chamfer faces carry the air conditioner and the fridge
# on the west side and the vase on the east side, and each has a structural column where it meets the side wall.
C=1037
add('floor','拼花地毯','地面','rug',X/2,Y/2,-45,X,Y,45,'灰褐纹理交替铺设，覆盖办公室地面')
for id,x,y,w,d in [('west',-50,(Y-C)/2,100,Y-C),('east',X+50,(Y-C)/2,100,Y-C)]:
 add(id,'白墙·'+id,'墙','wall',x,y,0,w,d,H,'白色墙面围合室内空间')
add('chamfer','斜角墙·西','斜墙','wall',0,Y,0,C,C,H,'靠窗西侧转角为梯形斜切面，空调与冰箱都靠这一面')
add('chamfer2','斜角墙·东','斜墙','wall',X,Y,0,C,C,H,'靠窗东侧转角为对称的梯形斜切面')
add('col','转角立柱·西','立柱','wall',150,Y-C+150,0,300,300,H,'西侧斜角面与西墙交接处的结构立柱')
add('col2','转角立柱·东','立柱','wall',X-150,Y-C+150,0,300,300,H,'东侧斜角面与东墙交接处的结构立柱')
add('roof','外露顶板','顶板','beam',X/2,Y/2,H,X,Y,100,'灰色顶面下露出横梁和线管')
add('window','分格窗','窗','glass',X/2,Y+30,0,X-2200,60,H,'深色窗框分隔采光面，窗台上沿实测 '+str(S)+' 毫米')
add('door','木门','门','oak',W/2,0,0,W,60,A,'木色门扇带横缝和黑把手，门上挂副总经理门牌，供进出')
add('blind','百叶隔断','隔断','steel',(X+W)/2,-35,0,X-W,70,A,'黑色竖框内有水平百叶，用于遮挡走廊视线')
add('lintel','门上梁','墙','beam',X/2,0,A,X,150,H-A,'隔断上方灰梁连接顶面')
add('hall','走廊地砖','砖','paper',X/2,-700,-50,X,1400,50,'浅色地砖连接门口')
zone='机电'
for i in range(2):add('light'+str(i),'条灯 '+str(i+1),'灯','light',1700+i*2450,3000,H-760,140,1460,760,'细线吊装的长条灯提供照明')
add('ac','壁挂空调','空调','white',635,5345,2350,960,310,315,'白色机身下方有送风口，安装在斜角墙面上',135)
zone='主办公桌';ref='A00–30 / B37–64'
x,y=3550,3010
add('desk','主办公桌','桌','wood',x,y,0,D,L,T,'红棕漆面下有挡板和银把手抽屉，供办公')
add('return','侧桌','侧桌','wood',x+D/2+E/2,y-L/2+R/2,0,E,R,T,'窄台面接主桌形成 L 形工作区')
add('chair','高背转椅','转椅','leather',4760,3190,0,720,710,1300,'横向分段软包配弧形扶手，面向键盘',-90)
add('lumbar','腰靠','垫','fabric',4900,3190,480,410,135,325,'灰色靠垫支撑腰部',-90)
for i in range(2):add('guest'+str(i),'访客椅 '+str(i+1),'椅子','seat',2320,1920+i*856,0,614,656,958,'棕色包面和外撇扶手配弯管悬臂脚，面向茶几供访客就座',-84 if i==0 else -102)
add('tower','电脑机箱','机箱','black',3850,2350,0,470,228,520,'黑机箱正面有三圈紫光风扇')
add('outlet','地插','插座','gold',4340,3670,0,140,210,12,'金色盖板嵌在地毯中供电')
def desk(s):
 for row in s.splitlines():
  id,name,k,m,*a=row.split();add(id,name,k,m,*map(int,a[:2]),T+int(a[2]),*map(int,a[3:6]),a[6],int(a[7]) if len(a)>7 else 0)
desk("""mat 黑桌垫 垫板 black 3885 3010 0 430 1010 5 深色长垫承托键鼠
keys 全尺寸键盘 键盘 black 3860 3010 5 175 465 27 多排黑键带数字区用于输入
mouse 鼠标 鼠标 black 3880 2660 5 112 66 41 圆弧黑壳用于移动指针
phone 手机 手机 black 4010 3290 5 151 76 10 深色屏幕朝上，可点击点亮
phone.cable 手机充电线 线 paper 4010 3290 5 151 76 10 白色充电线从手机尾部垂到桌下地插
stand 木质增高架 架 wood 3500 3100 0 288 645 128 木色横板抬高屏幕，下方可放文件
monitor.base 底座显示器 屏 white 3500 3100 128 235 610 470 圆脚白背屏朝向转椅，屏幕显示浏览器里的DeepSeek页面
monitor.arm 悬臂显示器 悬臂 white 3140 3030 0 120 620 593 黑色斜臂从桌面圆盘底座升起，接到屏背的黑色VESA十字板
lamp 弯杆台灯 台灯 paper 3570 3620 0 175 175 440 浅黄色弯颈可向桌面补光
mic 鹅颈麦克风 麦克风 black 3820 2380 0 110 110 330 细黑杆从圆座伸出用于拾音
horse 马形摆件 马 copper 3340 2210 0 180 310 380 栗色骏马扬蹄，深色鬃尾，脚下饰有卷云和红金纹样
plant 桌角盆栽 盆栽 white 3140 1960 0 208 208 335 白盆中伸出亮绿心形叶片装饰桌角
plant2 侧桌绿植 盆栽 white 4920 1980 0 225 225 390 白盆绿叶向收纳盒一侧散开
organizer 收纳盒 盒 fabric 4900 2210 0 240 120 102 浅色盒口收集零散文具
pillow 棕色U形枕 U枕 tan 3890 3790 0 315 320 112 棕色环状软枕用于颈部支撑
pad 浅色软垫 U枕 paper 3530 2500 0 245 245 116 浅米色厚垫靠近麦克风，可能作支撑
remote 遥控器 遥控 white 3730 3560 0 180 58 20 白壳排列多组按键用于控制设备
strip 插排 插座 white 3810 3630 0 280 60 31 窄长白色多孔电源座
roller 颈部按摩器 滚珠 leaf 3830 4060 0 301 170 65 浅绿色带弧度的双柄在顶部汇成拱，中段分叉托住两个灰色滚珠
tissue 纸巾盒 盒 gold 3710 2460 0 140 196 80 黄橙色长盒供抽取纸巾
bottle 六神花露水 瓶 liquor 3470 2700 0 50 50 211 青绿色直筒微锥高瓶，平顶接竖纹喷头座、半透明泵头和透明保护盖
pack 蓝色包装 书 blue 3510 3490 0 185 110 34 蓝白色软包装放在架旁
papers 架下文件 书 paper 3500 3150 0 240 320 44 架下多层纸页暂按一叠收纳
book1 深色笔记本 书 black 3960 3970 80 198 145 21 深色封皮装订记录页
book2 浅色册子 书 paper 3960 3970 101 180 132 13 浅色薄册叠在深色本上
book3 金色书册 书 gold 3390 3990 0 300 390 31 金色大开本平放桌端
redbook 红色书本 书 red 4650 2130 0 218 152 53 红封面配厚白色书芯供阅读""".replace('3960 3970 80','3970 4032 0').replace('3960 3970 101','3970 4032 21').replace('3830 4060','3660 4100'))
zone='会客区';ref='B11–37 / B112–136'
add('sofa1','墙边长沙发','沙发','leather',448,2750,0,2590,876,890,'黑皮三段靠背，两侧宽扶手供休息',90)
add('sofa2','窗下沙发','沙发','leather',2570,5510,0,2150,860,855,'黑色双人座沿窗摆放供休息',180)
add('ottoman','脚凳','凳','leather',360,1110,0,650,525,432,'方形黑皮矮凳供搁脚')
add('fridge','双门冰箱','冰箱','steel',726,5094,0,717,790,1790,'上下分门的银灰色冷藏设备，上冷藏下冷冻，门可打开',135)
add('carton','纸箱','纸箱','kraft',726,5094,1790,415,352,348,'冰箱顶牛皮纸箱敞口收纳',135)
add('fan','落地扇','风扇','black',520,4380,0,490,446,1460,'圆形防护网罩内有深色扇叶，用于送风',120)
add('bigplant','落地绿植','盆栽','white',1058,5626,0,470,470,1660,'高白花盆上方多束直立绿枝装饰窗角')
add('brown','窗边高背椅','转椅','seat',4320,5490,0,730,715,1220,'棕色高背软座配放射金属脚供休息',165)
add('vase','花纹容器','花器','paper',4947,5367,0,410,410,763,'浅色花口器皿置于细金属架上收纳')
for i in range(2):add('frame'+str(i),'相框 '+str(i+1),'相框','oak',119,2110+i*798,890,270,45,359,'浅木窄边框用于展示照片，画面已替代',90)
for row in ['book 书刊 书 paper 463 1548 681 295 191 32 扶手上的浅色读物','bag 黑色双肩包 包 black 3200 5415 445 305 198 447 黑色双肩电脑包靠在窗下沙发上，前袋带折痕，侧袋露出蓝色杯身','cushion 白色靠垫 垫 white 2000 5588 448 460 180 405 白色靠垫倚在窗下沙发靠背上 180','darkpad 黑色抱枕 垫 black 373 3575 449 540 185 236 黑色长条抱枕倚在长沙发靠背上 90','shoes 拖鞋 鞋 paper 852 2800 0 237 245 84 浅色鞋面成对放在沙发前']:
 id,name,k,m,*a=row.split();add(id,name,k,m,*map(int,a[:6]),a[6],int(a[7]) if len(a)>7 else 0)
zone='茶具区';ref='B66–72 / B114'
add('tea','低茶几','茶几','wood',1470,2880,0,684,1460,465,'红木色低茶几，正反两面对称：每面一端是抽屉（上方为开放格）、另一端是柜门，中段贯通开放，承放茶盘')
add('teabin','茶叶桶','桶','oak',1470,2880,84,214,214,264,'放在茶几中段开放格内的圆筒茶叶桶，木色桶身配深色盖与金属箍')
add('tray','木框茶盘','茶盘','teak',1470,3090,465,460,860,80,'红木框内嵌整块青灰茶石，靠窗一端为电磁炉烧水区，另一端堆放松散茶具')
add('water','蓝色大水桶','桶','blue',1460,3830,0,327,327,508,'蓝色窄颈桶由细管向壶供水')
add('bin','垃圾桶','桶','blue',1490,1890,0,293,293,330,'蓝色敞口圆筒用于收集垃圾')
for row in ['kettle 金属烧水壶 壶 steel 1365 3390 173 206 弯嘴银壶配黑把手用于烧水','faucet 上水龙头 龙头 steel 1462 3492 54 210 茶台靠水桶一侧木框边上的自动上水龙头，立在烧水壶与消毒容器之间，不锈钢扁嘴向面板内出水 180','cup1 小茶杯 杯 white 1500 2950 77 58 白色小杯敞口用于品茶','cup2 玻璃杯 杯 glass 1370 3010 73 102 透明直壁杯用于饮水','cup3 青瓷杯 杯 paper 1420 2735 90 63 浅青色矮杯用于盛茶','tools 茶具筒 工具 oak 1608 2830 98 237 木色圆筒收纳长柄茶具','tin 茶叶罐 罐 gold 1480 2800 134 152 黄色圆罐带盖用于储茶','box 绿色纸盒 盒 green 1265 2500 139 122 绿色方盒放在茶盘旁的桌面，收纳茶桌用品','jar 深色容器 罐 dark 1345 2790 127 151 深色圆筒带浅色盖沿用于储物','coffee 咖啡机 咖啡机 black 1640 2345 190 290 黑色半自动咖啡机放在茶盘旁的桌面上，粉碗手柄朝沙发后墙 -90','sterilizer 消毒容器 消毒容器 steel 1568 3390 190 70 扁平不锈钢圆筒配透明盖和提手，用于消毒茶具','small 小瓶装容器 瓶 red 1645 2745 44 109 红盖小瓶用于保存液体']:
 id,name,k,m,*r=row.split();add(id,name,k,m,int(r[0]),int(r[1]),465 if id in ('coffee','box') else 545,int(r[2]),int(r[2]),int(r[3]),r[4],int(r[5]) if len(r)>5 else 0)
zone='储物角';ref='B75–110'
add('board','移动白板','白板','white',2090,365,0,1410,534,1960,'白色书写面由黑色脚轮支架支撑',180)
add('bike','运动自行车','车','black',3770,354,0,1740,515,1090,'黑色三角车架配辐条轮，用于骑行')
add('helmet','骑行头盔 1','头盔','white',4200,549,900,276,224,214,'灰白外壳带红色饰条和透气槽，开口朝上由挂带挂在车把上',-20)
add('helmet2','骑行头盔 2','头盔','white',4215,319,890,276,224,214,'灰白外壳带蓝色饰条和透气槽，开口朝上由挂带挂在车把上',15)
add('saddlebag','车座下包','包','black',3350,355,786,208,121,111,'黑色小包固定在鞍座下收纳工具')
add('pump','立式打气筒','打气筒','black',3130,600,0,220,140,690,'落地式手动打气筒立在自行车后轮旁，黑色筒身配T形把手和弧形软管',15)
add('cabinet','四门高柜','柜','dark',5450,623,0,1190,560,2390,'深木色上下对开门配银色把手用于储物',-90)
add('low','保险柜','矮柜','dark',5480,1525,0,550,490,965,'深木色保险柜带金色面板，用于保管物品，位于四门柜和球包之间',-90)
add('files','柜顶文件','书','paper',5400,1525,965,280,351,34,'白色纸页在柜顶成叠收纳')
add('staple','订书机','订书机','black',5380,1495,999,162,58,86,'黑白压柄用于装订')
add('golf','高尔夫球包','球包','fabric',5450,2025,0,365,395,1325,'灰红色球包靠墙立在保险柜与侧桌之间，旁边是黑色长筒，用于收纳球杆')
add('tube','黑色长筒','筒','black',5460,2340,0,145,145,1290,'黑色细长筒带端盖用于收纳长件')
add('mesh','灰色网椅','转椅','fabric',4660,1490,0,564,578,979,'浅框配灰网靠背及脚轮供办公',180)
zone='主办公桌';ref='B34 / A23–28'
desk("""meter1 小数显器 1数显 white 3700 3920 0 78 64 22 方形浅壳嵌有深色数显窗，具体读数用途待核
meter2 小数显器 2数显 white 3955 4171 3 87 67 23 浅色便携显示件用于查看读数，测量类型待核
clip 蓝色长尾夹 夹 blue 4050 4062 34 25 38 24 蓝色夹体配银色线柄，固定书页
leaflet 架上纸页 书 paper 3530 3350 128 171 136 6 白色薄页放在增高架边缘，供查阅
card 小卡片 书 blue 3554 3138 150 68 51 2 蓝白小卡放在圆形底座上用于标记
loose 桌端单页 书 white 3915 4165 0 174 86 3 桌端白色散页用于记录""")
add('cord','地面线缆','线','white',3042,3010,0,100,760,10,'白色线缆沿桌前挡板下方弯曲走线，连接端被遮挡')
zone='茶具区';ref='B68/71'
add('tea.remote','茶桌遥控器','遥控','white',1640,2345,755,163,61,23,'白色长条按键面板横置在咖啡机顶部，用于控制设备')
zone='会客区';ref='B16/18'
add('plantbase','花盆底托','底托','dark',1058,5626,0,489,489,84,'深色圆托带小脚轮，承放高花盆')
for a in items:
 if a['zone']=='主办公桌':
  a['position'][0]+=270
  a['position'][1]-=680
 if a['id'].startswith('guest'):a['shapeSource']='B61–65、B112–117，靠背向主桌，角度估算'
 if a['id']=='coffee':a.update(dimensionsMm=[190,260,290],shapeSource='用户提供正面图及 B68–71，尺寸为机身估算，不含外伸手柄和蒸汽管')
 if a['id']=='bag':
  a.update(aliases=['bag','backpack','电脑包','双肩电脑包'],shapeSource='B19–21，背面肩带估补',evidence=['B19','B20','B21'])
 if a['id']=='bigplant':a['position'][2]=84
 if a['id'].startswith('meter'):a['name']+=' '+a['id'][-1];a['category']='数显'
 a['aliases']+=dict(bike=['bicycle'],water=['水桶','water bottle'],horse=['马','雕塑'],**{'monitor.arm':['显示器','屏幕'],'monitor.base':['显示器','屏幕']}).get(a['id'],[])
 a['support']='地面' if a['position'][2]==0 else '按世界标高定位'
old={i['id']:i for i in read(P/'objects.json')} if (P/'objects.json').exists() else {}
for a in items:
 if a['id'] in old:a['description']=old[a['id']]['description']
save('objects',items)
print(len(items))
