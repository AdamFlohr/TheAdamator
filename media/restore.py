"""Verify and rebuild the exported films from the GitHub media branch."""
import hashlib
from pathlib import Path
from tempfile import TemporaryDirectory
here=Path(__file__).resolve().parent
out=here.parent/'renders';out.mkdir(exist_ok=True)
for row in (here/'SHA256SUMS').read_text().splitlines():
 digest,name=row.split('  ',1)
 if Path(name).name!=name:raise ValueError(name)
 target=out/name
 parts=[here/name] if (here/name).is_file() else sorted(here.glob(name+'.part-*'))
 if target.exists():
  with target.open('rb') as stream:
   h=hashlib.sha256()
   for data in iter(lambda:stream.read(1048576),b''):h.update(data)
  if h.hexdigest()!=digest:raise FileExistsError(target)
  print('Already verified',name)
  continue
 with TemporaryDirectory(dir=out) as tmp:
  p=Path(tmp)/name;h=hashlib.sha256()
  with p.open('wb') as f:
   for part in parts:
    data=part.read_bytes()
    f.write(data);h.update(data)
  if h.hexdigest()!=digest:raise RuntimeError('Missing or corrupt data for '+name)
  p.rename(target)
 print('Restored',name)
