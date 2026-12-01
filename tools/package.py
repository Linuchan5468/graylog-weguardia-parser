from pathlib import Path
import subprocess,sys,zipfile,hashlib
ROOT=Path(__file__).resolve().parents[1]
subprocess.run([sys.executable,str(ROOT/'tools/validate.py')],check=True)
files=sorted(p for p in ROOT.rglob('*') if p.is_file() and p.name!='SHA256SUMS.txt' and p.suffix not in ('.zip','.pyc') and '__pycache__' not in p.parts)
(ROOT/'SHA256SUMS.txt').write_text('\n'.join(hashlib.sha256(p.read_bytes()).hexdigest()+'  '+p.relative_to(ROOT).as_posix() for p in files)+'\n',encoding='utf-8')
files.append(ROOT/'SHA256SUMS.txt')
output=ROOT.parent/(ROOT.name+'-github-ready.zip')
with zipfile.ZipFile(output,'w',zipfile.ZIP_DEFLATED) as z:
 for p in files:z.write(p,Path(ROOT.name)/p.relative_to(ROOT))
with zipfile.ZipFile(output) as z:assert z.testzip() is None
print(output)
