"""Build the distributable from the checked-out repository. Standard library only."""
from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
import hashlib

root = Path(__file__).resolve().parents[1]
dist = root / 'dist'
dist.mkdir(exist_ok=True)
archive = dist / 'LazilyColorAdjust-0.1.0-linux.zip'
prefix = 'LazilyColorAdjust-0.1.0-linux'
assert (root/'LICENSE').is_file()
with ZipFile(archive,'w',ZIP_DEFLATED) as z:
    for p in sorted(root.rglob('*')):
        rel = p.relative_to(root)
        if not p.is_file() or any(part in ('.git','dist','work','__pycache__') for part in rel.parts):
            continue
        if p.suffix in ('.pyc','.zip','.xcf') or p.name.startswith('LazilyColorAdjust-profile'):
            continue
        if rel.parts[0] == 'profiles' and p.suffix == '.json' and p.name != 'example.json':
            continue
        z.write(p, Path(prefix)/rel)
with ZipFile(archive) as z:
    assert z.testzip() is None
checksum = hashlib.sha256(archive.read_bytes()).hexdigest()
(dist/'SHA256SUMS.txt').write_text(checksum+'  '+archive.name+'\n')
print(archive)
print(checksum)
