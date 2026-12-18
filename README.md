# 办公室实景交互档案

[本机发布版](http://127.0.0.1:4186/) · [本地对照版](http://127.0.0.1:5186/) · [验收与缺口](qa/验收.md) · [补拍清单](qa/补拍与建模.md)

先点底部「储物角」查看球包位置。用顶部搜索「马形摆件」「显示器」「zixingche」或名称首字母。回车定位，点击 360° 查看，拖动、缩放、切换方向，Esc 关闭。工具内提供漫游、俯视、测量、寻物和动作复位。漫游时拖动转头，WASD 移动。门、近墙和顶面根据观察位置显示。Blender 初始隐藏部分围护结构，Alt+H 恢复。

## 独立运行
在项目根目录 PowerShell 执行。已有 dist 时只需第一条，浏览器访问 4186。开发与预览请分开终端，已有服务时无需重复启动。

~~~powershell
python -m http.server 4186 --bind 127.0.0.1 --directory web/dist
# 源码开发
Set-Location web
npm ci
npm run dev -- --port 5186
# 另一个终端在 web 目录
npm run build
npx vite preview --host 127.0.0.1 --port 4186
~~~

正式版仅需 web/dist，不能直接双击 HTML。局部相机估算、开发对照和实拍图仅供本机复核。不要公开 input、references、qa、相机文件或会话备份。没有上传原片。开发版中工具菜单可用对照滑块，拖动场景退出。

## 重建
使用 Python 3.11、OpenCV、FFprobe、Blender 5.2.3、Node 24 和 Chrome。按需更改 Blender 路径。重建会覆盖生成文件，手工精修请另存副本。输入 video1.mp4、video2.mp4 与 measurements.json 在 input。以下命令均从项目根目录开始。

~~~powershell
python -m pip install opencv-python numpy pillow
python scripts/frames.py
python scripts/layout.py
$bl = 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
& $bl -b --factory-startup -P scripts/build.py -- --gray
& $bl -b blender/gray.blend -P scripts/finish.py
& $bl -b --factory-startup -P scripts/build.py
& $bl -b blender/office.blend -P scripts/finish.py
Copy-Item models/office.glb web/public/room.glb
python scripts/qa.py
~~~

build.py 生成独立场景库，finish.py 在后台写成带视口的完整工程。models 包含整屋与分区 GLB。脚本按米建模，data/objects.json 中位置与尺寸为毫米，地面 Z=0、室内负 Y，网页坐标依次为 X、Z、−Y。修改实测文件后重跑 layout.py。它保留同 ID 的 description，其他位置按脚本重算。只改文案可直接编辑 objects.json 再构建。桌端附件、引线和机位依赖当前布局，尺寸改变后需复查。

## 验证
启动 5186 开发服务，在 web 执行下列命令。perf 还需新的 4186 预览服务。Windows 图表采用微软雅黑，其他系统请替换 scripts/qa.py 的字体路径。

~~~powershell
node check.mjs
npm run build
node test.mjs
node perf.mjs
Set-Location ..
python scripts/qa.py
python scripts/review.py
python scripts/errors.py
~~~

check 会更新缩略图集。errors.py 使用本轮人工对应点，改变机位或素材后需重标。原始测量与推算见 data/resolved.json。当前是可交互的近似模型，不能作施工或测绘依据。

## 紧凑界面与光影
- 右上角按钮或 H 切换净景。保留旋转、平移、缩放和退出入口。Esc 退出，按 / 搜索。
- 六个机位在左下方，窄屏点击「机位」展开。点击右下角时间可选择晨光、正午、黄昏、夜晚或播放一次 05:00 至 22:00 的变化。播放中再次点击暂停，手调滑块也会停止播放。时间为模拟值。
- 双击冰箱、主桌、风扇、台灯、顶灯、机箱或手机可直接操作，双击其他物品定位。触屏可单击后使用卡片按钮。「减少动态」可让冰箱门和抽屉直接到达终点。
- 在 web 目录执行 node ui-check.mjs release 和 node visual.mjs release，需本机 Chrome 与 4186 预览服务。截图及测试输出在 qa 目录。
