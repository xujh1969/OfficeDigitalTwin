Set-Location "$PSScriptRoot/.."
$ErrorActionPreference='Stop'
$bl='C:/Program Files/Blender Foundation/Blender 5.2/blender.exe'
$dst='qa/tea-build'
New-Item -ItemType Directory -Force "$dst/scripts","$dst/models","$dst/blender" | Out-Null
Copy-Item scripts/build.py "$dst/scripts/"
Copy-Item data,assets $dst -Recurse -Force
python -X utf8 -c "import json,pathlib;p=pathlib.Path('qa/tea-build/data/objects.json');p.write_text(json.dumps([a for a in json.loads(p.read_text('utf8')) if a['id'] in ['kettle','tray','coffee','horse','box','tea.remote','cup3','tin','tools']]),'utf8')"
& $bl -b --factory-startup --python-exit-code 1 -P "$dst/scripts/build.py" > qa/tea-build.log
Get-Content qa/tea-build.log -Tail 8


if($LASTEXITCODE){throw 'Staging failed'}
& 'C:/Program Files/Blender Foundation/Blender 5.2/blender.exe' -b qa/tea-original/office.blend --python-exit-code 1 -P scripts/update-tea.py
if($LASTEXITCODE){throw 'Patch failed'}
