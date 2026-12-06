import os
HERE=os.path.dirname(os.path.abspath(__file__))
URL=os.environ.get('MIQYAS_URL','file://'+os.path.join(HERE,'.build','test.html'))
OUT=os.environ.get('MIQYAS_OUT','/tmp/miqyas-test-out');os.makedirs(OUT,exist_ok=True)
FIX=os.path.join(HERE,'fixtures')
CHROME=os.environ.get('CHROME','/usr/bin/google-chrome')
import asyncio,json,base64,re,hashlib
from playwright.async_api import async_playwright
STORE={}
async def gh(route):
    req=route.request;url=req.url.split('?')[0];m=re.search(r'/contents/(.*)$',url)
    if '/git/blobs/' in url:
        sha=url.rsplit('/',1)[1];
        for k,v in STORE.items():
            if v[0]==sha: return await route.fulfill(status=200,body=v[1])
        return await route.fulfill(status=404,body='{}')
    path=m.group(1) if m else ''
    hdr={'Access-Control-Allow-Origin':'*','Content-Type':'application/json'}
    if req.method=='GET':
        if path=='data/projects':
            items=[{'name':k.split('/')[-1]} for k in STORE if k.startswith('data/projects/')]
            return await route.fulfill(status=200 if items else 404,headers=hdr,body=json.dumps(items))
        if path in STORE:
            sha,b=STORE[path]
            if 'raw' in (req.headers.get('accept') or ''): return await route.fulfill(status=200,headers={'Access-Control-Allow-Origin':'*'},body=b)
            return await route.fulfill(status=200,headers=hdr,body=json.dumps({'sha':sha,'encoding':'base64','content':base64.b64encode(b).decode()}))
        return await route.fulfill(status=404,headers=hdr,body='{}')
    if req.method=='PUT':
        j=json.loads(req.post_data);b=base64.b64decode(j['content'])
        if path in STORE and j.get('sha')!=STORE[path][0]: return await route.fulfill(status=409 if j.get('sha') else 422,headers=hdr,body='{}')
        sha=hashlib.sha1(b).hexdigest();STORE[path]=(sha,b)
        return await route.fulfill(status=200,headers=hdr,body=json.dumps({'content':{'sha':sha}}))
    if req.method=='DELETE':
        STORE.pop(path,None);return await route.fulfill(status=200,headers=hdr,body='{}')
    await route.fulfill(status=200,headers=hdr,body='{}')
async def device(b,name,w):
    ctx=await b.new_context(viewport={'width':w,'height':900},device_scale_factor=1)
    await ctx.route('https://api.github.com/**',gh)
    pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(name+': '+str(e)));pg.on('console',lambda m:m.type=='error' and errs.append(name+' console: '+m.text))
    await pg.goto(URL);await pg.wait_for_timeout(700)
    return pg,errs
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME)
        A,ea=await device(b,'phone',390)
        # setup sync on A
        await A.click('#hsy');await A.wait_for_timeout(200)
        await A.fill('#stok','github_pat_test');await A.click('#ssave');await A.wait_for_timeout(2500)
        print('A status',await A.inner_text('#sst') if await A.locator('#sst').count() else '')
        print('store',sorted(STORE.keys()))
        # A: measure wall in Bashar
        await A.click('[data-p="bashar"]');await A.wait_for_timeout(400);await A.click('[data-room="r4"]');await A.wait_for_timeout(300);await A.click('#smeas');await A.wait_for_timeout(200)
        await A.click('[data-qw="0"]');await A.fill('#qin','503');await A.click('#qx');await A.wait_for_timeout(500)
        await A.click('#syb');await A.wait_for_timeout(2500)
        # B desktop
        B,eb=await device(b,'desktop',1400)
        await B.click('#hsy');await B.wait_for_timeout(200);await B.fill('#stok','github_pat_test');await B.click('#ssave');await B.wait_for_timeout(3000)
        await B.click('[data-p="bashar"]');await B.wait_for_timeout(500);await B.click('[data-room="r4"]');await B.wait_for_timeout(300);await B.click('#smeas');await B.wait_for_timeout(300)
        await B.click('[data-qw="0"]');print('B sees wall:',await B.input_value('#qin'));await B.click('#qx')
        await B.click('[data-qw="1"]');await B.fill('#qin','711');await B.click('#qx');await B.wait_for_timeout(300)
        await B.click('[data-go="plan"]');await B.wait_for_timeout(300)
        # B edit: wall tool via keyboard
        await B.click('#medit');await B.wait_for_timeout(200);await B.mouse.click(10,10);await B.keyboard.press('w');await B.wait_for_timeout(200)
        box=await B.locator('#cv').bounding_box()
        for (x,y) in [(150,150),(450,150),(450,400)]:
            await B.mouse.click(box['x']+x,box['y']+y);await B.wait_for_timeout(150)
        await B.keyboard.press('Escape');await B.keyboard.press('d');await B.wait_for_timeout(200)
        await B.mouse.click(box['x']+300,box['y']+150);await B.wait_for_timeout(300)
        await B.keyboard.press('n');await B.mouse.click(box['x']+450,box['y']+300);await B.wait_for_timeout(300)
        await B.screenshot(path=os.path.join(OUT,'v3-desk-edit.png'))
        await B.keyboard.press('e');await B.mouse.click(box['x']+600,box['y']+600);await B.wait_for_timeout(200)
        await B.keyboard.press('Control+z');await B.wait_for_timeout(200)
        await B.click('#syb');await B.wait_for_timeout(3000)
        # A concurrently changed another wall then syncs
        await A.click('[data-qw="2"]');await A.fill('#qin','499');await A.click('#qx');await A.wait_for_timeout(400)
        await A.click('#syb');await A.wait_for_timeout(3000)
        vals=await A.inner_text('#wlist')
        print('A after merge',vals)
        P=json.loads(STORE['data/projects/bashar.json'][1]);print('remote walls',len(P.get('walls',[])),'openings',len(P.get('openings',[])),'meas r4',{k:v['m'] for k,v in P['meas']['r4']['walls'].items()})
        await B.click('[data-go="cmp"]');await B.wait_for_timeout(600);await B.screenshot(path=os.path.join(OUT,'v3-desk-cmp.png'))
        await B.click('[data-go="exp"]');await B.wait_for_timeout(200)
        async with B.expect_download() as d: await B.click('#exd')
        dl=await d.value;await dl.save_as(os.path.join(OUT,'v3.dxf'))
        await A.click('#back');await A.wait_for_timeout(400);await A.click('#medit');await A.wait_for_timeout(300);await A.screenshot(path=os.path.join(OUT,'v3-phone-edit.png'))
        print('errors',ea,eb)
        await b.close()
asyncio.run(main())
