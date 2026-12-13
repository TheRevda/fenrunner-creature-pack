"""Create source/content and Windows archives from a committed, validated pack."""
import hashlib
import json
from pathlib import Path
import subprocess
import zipfile

root=Path(__file__).resolve().parents[1]
if subprocess.check_output(['git','status','--porcelain'],cwd=root,text=True).strip():
    raise SystemExit('Commit the source and validation reports first')
revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=root,text=True).strip()
files=subprocess.check_output(['git','ls-files','-z'],cwd=root).decode().split('\0')
info=json.dumps({'version':'0.4.0','source_commit':revision,'engine':'5.7.4','blender':'4.5.17 LTS',
    'source':'https://github.com/TheRevda/fenrunner-creature-pack','path_of_titans_integration':'not tested; Dev Kit access pending'},indent=2)+'\n'
out=root/'Releases'; out.mkdir(exist_ok=True)
source=out/'Fenrunner-0.4.0-SourcePack.zip'
with zipfile.ZipFile(source,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
    for name in files:
        if name: archive.write(root/name,'FenrunnerPack/'+name)
    archive.writestr('FenrunnerPack/build-info.json',info)
stage=root/'Saved'/'StagedBuilds'/'Windows'
if not (stage/'Fenrunner.exe').is_file(): raise SystemExit('Complete the Windows staging build first')
windows=out/'Fenrunner-0.4.0-Windows.zip'
with zipfile.ZipFile(windows,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as archive:
    for path in sorted(stage.rglob('*')):
        relative=path.relative_to(stage)
        if not path.is_file() or path.is_symlink() or path.suffix.lower()=='.pdb' or 'Saved' in relative.parts: continue
        archive.write(path,(Path('Windows')/relative).as_posix())
    archive.writestr('README-Windows.txt',(root/'docs'/'release-v0.4.0.md').read_text(encoding='utf-8'))
    archive.writestr('build-info.json',info)
for path in [source,windows]:
    with zipfile.ZipFile(path) as archive:
        if archive.testzip() is not None: raise RuntimeError('Archive CRC check failed')
    with path.open('rb') as stream: digest=hashlib.file_digest(stream,'sha256').hexdigest()
    path.with_suffix('.zip.sha256').write_text(f'{digest}  {path.name}\n',encoding='ascii')
    print(f'{path.name}: {path.stat().st_size:,} bytes; SHA256 {digest}')
print('Source revision:',revision)
