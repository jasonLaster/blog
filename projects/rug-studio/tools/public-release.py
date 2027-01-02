"""Prepare a static-only deploy folder, or check the public hostname anonymously."""
import argparse,concurrent.futures,datetime,hashlib,http.client,json,shutil,ssl,threading,time
from pathlib import Path

root=Path(__file__).resolve().parents[1]
dist=root/'rug-studio/dist'
checks=root/'checks'
target=root/'cache/furniture/vercel/rug-studio'
manifest=json.loads((checks/'assets-sha256.json').read_text())
flags=['noindex','nofollow','noarchive','noimageindex']
host='rug.jlast.io'
robots=', '.join(flags)
config={
    'framework':None, 'buildCommand':'', 'installCommand':'', 'outputDirectory':'public',
    'rewrites':[{'source':'/update/:path*','destination':'/:path*'}],
    'headers':[
        {'source':'/status.json','headers':[
            {'key':'Access-Control-Allow-Origin','value':'*'},
            {'key':'Cache-Control','value':'no-store'}]},
        {'source':'/(.*)', 'headers':[
            {'key':'X-Robots-Tag','value':robots},
            {'key':'X-Content-Type-Options','value':'nosniff'},
            {'key':'Referrer-Policy','value':'no-referrer'}]},
        *[{'source':'/'+folder+'/(.*)', 'headers':[
            {'key':'Cache-Control','value':'public, max-age=86400, must-revalidate'}]}
          for folder in ['images','model','thumbs','swatches','products']]]}

def verify_files(folder):
    assert folder.is_dir() and not folder.is_symlink()
    files=list(folder.rglob('*'))
    assert not any(p.is_symlink() for p in files)
    assert {p.relative_to(folder).as_posix() for p in files if p.is_file()}==set(manifest)
    assert len(manifest)==397 and sum(k.startswith('images/') for k in manifest)==165
    sizes=[]
    for key,digest in manifest.items():
        p=folder/key
        assert hashlib.sha256(p.read_bytes()).hexdigest()==digest,key
        sizes.append(p.stat().st_size)
    assert '<meta name="robots" content="'+','.join(flags)+'">' in (folder/'index.html').read_text()
    print('Verified',folder,len(sizes),'files,',sum(sizes),'bytes. Largest file',max(sizes),'bytes.')

def stage():
    verify_files(dist)
    target.mkdir(parents=True,exist_ok=True)
    # Only these files leave the computer. No build scripts, scans, camera
    # sources, private hosting credentials or other working files are copied.
    assert not any(p.is_symlink() for p in [target,target/'public',target/'vercel.json'])
    assert set(p.name for p in target.iterdir())<={'public','vercel.json','.vercel'}
    if (target/'public').exists():verify_files(target/'public')
    if not (target/'public').exists():shutil.copytree(dist,target/'public')
    (target/'vercel.json').write_text(json.dumps(config,indent=2)+'\n')
    verify_files(target/'public')
    print('Static bundle ready for',host)

tls=ssl.create_default_context()
state=threading.local()
def check_remote(item):
    name,url=item
    for attempt in range(4):
        conn=getattr(state,'conn',None)
        if conn is None:
            conn=state.conn=http.client.HTTPSConnection(host,context=tls,timeout=45)
        try:
            conn.request('GET',url,headers={'Accept-Encoding':'identity','User-Agent':'Rug-Studio-release-check/3'})
            reply=conn.getresponse()
            data=reply.read()
            if reply.status in (408,425,429,500,502,503,504):
                raise OSError(('transient response',url,reply.status))
            assert reply.status==200,(url,reply.status)
            tag=reply.getheader('X-Robots-Tag','')
            assert set(flags)<=set(s.strip().lower() for s in tag.split(',')),(url,tag)
            assert reply.getheader('Referrer-Policy')=='no-referrer',url
            assert reply.getheader('X-Content-Type-Options')=='nosniff',url
            if name=='status.json':
                assert reply.getheader('Access-Control-Allow-Origin')=='*',url
                assert 'no-store' in reply.getheader('Cache-Control',''),url
            content=reply.getheader('Content-Type','').split(';')[0].lower()
            types={'jpg':['image/jpeg'],'webp':['image/webp'],'html':['text/html'],
                   'js':['text/javascript','application/javascript'],'css':['text/css'],
                   'json':['application/json'],'bin':['application/octet-stream'],
                   'woff2':['font/woff2','application/font-woff2'],'svg':['image/svg+xml'],'txt':['text/plain']}
            assert content in types[name.rsplit('.',1)[1]],(url,content)
            assert hashlib.sha256(data).hexdigest()==manifest[name],('digest mismatch',url)
            return name,len(data)
        except (OSError,http.client.HTTPException):
            conn.close()
            state.conn=None
            if attempt==3:raise
            time.sleep(2**attempt)

def public():
    verify_files(target/'public')
    home=check_remote(('index.html','/'))
    print('Anonymous HTTPS root, no-index directives and content verified',home,flush=True)
    def query(name):
        return '?room=3' if name.startswith(('images/','model/','thumbs/')) or name=='cover.webp' or name.endswith(('.js','.css')) else ''
    urls=[(key,'/'+key+query(key)) for key in sorted(manifest)]
    totals={}
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        for key,size in pool.map(check_remote,urls):
            totals[key]=size
            if len(totals)%70==0:print('Verified',len(totals),'assets',flush=True)
    assert set(totals)==set(manifest)
    # Keep previously open tabs working when the last gallery upload lets
    # us remove the duplicate model and the temporary progress interface.
    legacy=[(k,'/update/'+k+query(k)) for k in sorted(manifest)
            if k.startswith(('model/','images/','thumbs/')) or k=='cover.webp']
    assert len(legacy)==341
    with concurrent.futures.ThreadPoolExecutor(max_workers=5) as pool:
        redirects=dict(pool.map(check_remote,legacy))
    assert all(totals[k]==redirects[k] for k,_ in legacy)
    result=dict(url='https://'+host,checked_utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),
                anonymous_https=True,root_matches_index=True,verified_files=len(totals),total_bytes=sum(totals.values()),
                compatible_update_paths=len(redirects),public_progress=True,
                x_robots_tag=flags,asset_manifest_sha256=hashlib.sha256((checks/'assets-sha256.json').read_bytes()).hexdigest())
    (checks/'custom-domain.json').write_text(json.dumps(result,indent=2)+'\n')
    print('Anonymous HTTPS checks passed on every file.',result)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('operation',choices=['stage','check'])
    if parser.parse_args().operation=='stage':stage()
    else:public()
