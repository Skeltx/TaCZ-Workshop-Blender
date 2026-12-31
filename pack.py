from pathlib import Path
import zipfile,json
p=Path(__file__).resolve().parent
src=p/'tacz_workshop'
dest=p/'TaCZ_Workshop_1.2.0.zip'
with zipfile.ZipFile(dest,'w',compression=zipfile.ZIP_DEFLATED) as z:
 for file in [src/'__init__.py',src/'i18n.py',src/'catalog.json']+[src/'assets'/(key+'.blend') for key in json.loads((src/'catalog.json').read_text(encoding='utf8'))]:
  z.write(file,file.relative_to(p).as_posix())
with zipfile.ZipFile(dest) as z:assert z.testzip() is None and len(z.namelist())==46
print(dest,dest.stat().st_size)
