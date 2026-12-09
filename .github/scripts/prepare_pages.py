"""Keep Pages below its size limit while preserving old bookmarks as redirects."""
from pathlib import Path
import re
import shutil
import subprocess

root = Path('Build/WebGL')
output = Path('.pages-upload')
if output.exists():
    shutil.rmtree(output)
output.mkdir()
current = re.search(r'/([0-9a-f]{16})/WebGL\.loader\.js', (root / 'index.html').read_text()).group(1)
versions = [current]
history = subprocess.check_output(['git', 'log', '--format=', '--diff-filter=A', '--name-only', '--', 'Build/WebGL/play-*.html'], text=True)
for path in history.splitlines():
    match = re.fullmatch(r'Build/WebGL/play-([0-9a-f]{16})\.html', path)
    if match and match[1] not in versions and (root / 'Build' / match[1]).is_dir():
        versions.append(match[1])
    if len(versions) >= 6:
        break
for source in root.iterdir():
    if source.name == 'Build':
        continue
    destination = output / source.name
    if source.is_dir():
        shutil.copytree(source, destination)
    elif source.name.startswith('play-') and source.suffix == '.html' and source.stem[5:] not in versions:
        destination.write_text('<!doctype html><html lang="ja"><meta charset="utf-8"><meta http-equiv="refresh" content="0;url=./"><title>YNA ACE</title><a href="./">最新版のYNA ACEへ</a></html>')
    else:
        shutil.copy2(source, destination)
for version in versions:
    files = root / 'Build' / version
    for required in ['WebGL.data', 'WebGL.framework.js', 'WebGL.loader.js', 'WebGL.wasm']:
        if not (files / required).is_file():
            raise RuntimeError(f'Missing {version}/{required}')
    shutil.copytree(files, output / 'Build' / version)
size = sum(path.stat().st_size for path in output.rglob('*') if path.is_file())
if size > 800 * 1024 * 1024:
    raise RuntimeError(f'Pages artifact too large: {size} bytes')
print(f'Pages: {len(versions)} versions, {size / 1024 / 1024:.1f} MiB; current={current}')
