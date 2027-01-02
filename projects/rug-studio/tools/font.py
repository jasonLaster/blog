import ctypes as c, json
from pathlib import Path
fp=Path.home()/'src/projects/oncobase/node_modules/next/dist/next-devtools/server/font/geist-latin.woff2'
f=c.CDLL('/opt/homebrew/lib/libfreetype.dylib')
lib=c.c_void_p()
assert not f.FT_Init_FreeType(c.byref(lib))
face=c.c_void_p()
assert not f.FT_New_Face(lib,str(fp).encode(),0,c.byref(face))
class Name(c.Structure):
    _fields_=[(x,c.c_ushort) for x in ['platform','encoding','lang','id']]+[('s',c.c_void_p),('l',c.c_uint)]
names={}
for i in range(f.FT_Get_Sfnt_Name_Count(face)):
    n=Name()
    f.FT_Get_Sfnt_Name(face,i,c.byref(n))
    if n.id in [0,1,2,5,8,13,14] and n.platform==3:names[n.id]=c.string_at(n.s,n.l).decode('utf-16-be','replace')
print(names)
if 0 in names and names.get(14)=='https://openfontlicense.org':
    dest=Path(__file__).resolve().parents[1]/'rug-studio/dist'
    (dest/'geist.woff2').write_bytes(fp.read_bytes())
    (dest/'font-license.txt').write_text(names[0]+'\n\n'+json.loads((Path.home()/'src/projects/t3code/third-party-licenses/spdx/v3.28.0/OFL-1.1.json').read_text())['licenseText'])
