import os
HERE=os.path.dirname(os.path.abspath(__file__))
URL=os.environ.get('MIQYAS_URL','file://'+os.path.join(HERE,'.build','test.html'))
OUT=os.environ.get('MIQYAS_OUT','/tmp/miqyas-test-out');os.makedirs(OUT,exist_ok=True)
FIX=os.path.join(HERE,'fixtures')
CHROME=os.environ.get('CHROME','/usr/bin/google-chrome')
import asyncio
from playwright.async_api import async_playwright
async def main():
    async with async_playwright() as p:
        b=await p.chromium.launch(executable_path=CHROME)
        ctx=await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True)
        pg=await ctx.new_page();errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto(URL);await pg.wait_for_timeout(600)
        await pg.click('#fnew');await pg.fill('#dv','تجربة');await pg.click('#dy');await pg.wait_for_timeout(500)
        await pg.screenshot(path=os.path.join(OUT,'v5-blank.png'))
        await pg.click('[data-t="wall"]');await pg.wait_for_timeout(200)
        box=await pg.locator('#cv').bounding_box()
        await pg.mouse.click(box['x']+100,box['y']+100);await pg.wait_for_timeout(200)
        await pg.fill('#nl','400');await pg.click('[data-dir="1,0"]');await pg.wait_for_timeout(200)
        await pg.fill('#nl','300');await pg.click('[data-dir="0,-1"]');await pg.wait_for_timeout(200)
        await pg.fill('#nl','400');await pg.click('[data-dir="-1,0"]');await pg.wait_for_timeout(200)
        await pg.fill('#nl','300');await pg.click('[data-dir="0,1"]');await pg.wait_for_timeout(200)
        await pg.click('#wfin');await pg.click('#zf2');await pg.wait_for_timeout(300)
        await pg.screenshot(path=os.path.join(OUT,'v5-walls.png'))
        # rect by drag
        await pg.click('[data-t="rect"]');await pg.wait_for_timeout(200)
        box=await pg.locator('#cv').bounding_box()
        await pg.mouse.move(box['x']+120,box['y']+120);await pg.mouse.down();await pg.mouse.move(box['x']+250,box['y']+220,steps=6);await pg.mouse.up();await pg.wait_for_timeout(300)
        await pg.click('#dy');await pg.wait_for_timeout(300)
        await pg.screenshot(path=os.path.join(OUT,'v5-rect.png'))
        await pg.click('.selx');await pg.click('[data-t="door"]');await pg.wait_for_timeout(200)
        box=await pg.locator('#cv').bounding_box()
        # find top wall y: walls were drawn; tap a fitted view center-top
        await pg.click('#zf2');await pg.wait_for_timeout(200)
        el=await pg.locator('#fg polygon').all()
        print('polys',len(el))
        print('done')

        print('errors',errs)
        await b.close()
asyncio.run(main())
