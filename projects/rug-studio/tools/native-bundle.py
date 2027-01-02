import subprocess
import sys
import json
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
root=Path(__file__).resolve().parents[1]
bundle=Path(sys.argv[1])
server=bundle/'Contents/Resources/server.py'
assert server.is_file()
subprocess.run(['/usr/bin/codesign','--verify','--deep','--strict',str(bundle)],check=True)
with subprocess.Popen(['/usr/bin/python3','-IBu',str(server),'--no-open'],stdout=subprocess.PIPE,text=True) as p:
    try:
        url=p.stdout.readline().strip()
        assert url.startswith('http://127.0.0.1:')
        assert json.load(urlopen(url+'api/status'))['cycles']
        assert len(urlopen(url+'images/navy__windows__overcast.jpg').read())>200000
        body=json.dumps({'rug':'navy','light':'overcast','camera':{}}).encode()
        headers={'X-Rug-Studio':'cycles','Content-Type':'application/json','Origin':url.rstrip('/')}
        try:
            urlopen(Request(url+'api/render',body,headers))
            raise AssertionError('invalid camera did not fail')
        except HTTPError as e:
            assert e.code==400
        for mode in sys.argv[2:]:
            subprocess.run(['node',str(root/'tools/native-check.cjs'),url,mode],check=True)
    finally:
        p.terminate()
        p.wait(timeout=12)
subprocess.run(['/usr/bin/codesign','--verify','--deep','--strict',str(bundle)],check=True)
print('Mac package remains signed after Blender invocation')
