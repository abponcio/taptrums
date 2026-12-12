"""Install the verified Taptrums game assets into Vercel's static output."""
import hashlib
import json
import shutil
import tarfile
import tempfile
import time
import urllib.request
from pathlib import Path

base = Path(__file__).resolve().parent
manifest = json.loads((base / 'packs.json').read_text())
output = base / 'dist'
output.mkdir(exist_ok=True)

for pack in manifest['packs']:
    name = pack['name']
    print(f'Loading {name} ({pack["bytes"]:,} bytes)', flush=True)
    for attempt in range(3):
        try:
            with tempfile.TemporaryFile() as archive:
                request = urllib.request.Request(manifest['baseUrl'] + '/' + name,
                                                 headers={'User-Agent': 'Taptrums-release-builder'})
                with urllib.request.urlopen(request, timeout=90) as response:
                    shutil.copyfileobj(response, archive, 1024 * 1024)
                if archive.tell() != pack['bytes']:
                    raise ValueError(f'Incomplete download of {name}')
                archive.seek(0)
                digest = hashlib.sha256()
                for block in iter(lambda: archive.read(1024 * 1024), b''):
                    digest.update(block)
                if digest.hexdigest() != pack['sha256']:
                    raise ValueError(f'Checksum mismatch for {name}')
                archive.seek(0)
                with tarfile.open(fileobj=archive, mode='r:*') as tar:
                    for member in tar:
                        if not member.isfile() or Path(member.name).is_absolute() or '..' in Path(member.name).parts:
                            raise ValueError(f'Invalid file path in {name}')
                        target = output / member.name
                        target.parent.mkdir(parents=True, exist_ok=True)
                        with tar.extractfile(member) as source, target.open('wb') as dest:
                            shutil.copyfileobj(source, dest, 1024 * 1024)
            break
        except (OSError, ValueError) as err:
            if attempt == 2:
                raise
            print(f'Retrying {name}: {err}', flush=True)
            time.sleep(2 ** attempt)

assert (output / 'index.html').is_file()
catalog = json.loads((output / 'catalog.json').read_text())['songs']
if len({entry['id'] for entry in catalog}) != 325:
    raise ValueError('Unexpected song count for Taptrums v0.1.0')
manifests = [entry['manifest'] for entry in catalog] + ['classic/song.json', 'fly-magpie/song.json']
for name in manifests:
    path = (output / name).resolve()
    chart = json.loads(path.read_text())
    if not chart['notes']:
        raise ValueError(f'Empty chart: {name}')
    for key in ('backing', 'sampleBank', 'cover'):
        if chart.get(key):
            asset = (path.parent / chart[key]).resolve()
            if not asset.is_relative_to(output) or not asset.is_file() or not asset.stat().st_size:
                raise ValueError(f'Missing {key} for {name}')
for name in ['night-transit-backing.wav', 'night-transit-keys.wav', 'engine.wasm']:
    if not (output / name).stat().st_size:
        raise ValueError(f'Empty asset: {name}')
print('All 328 Taptrums chart entries ready.', flush=True)
