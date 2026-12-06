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
        pg=await (await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2,has_touch=True,is_mobile=True)).new_page()
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto(URL);await pg.wait_for_timeout(600)
        await pg.click('[data-p="bashar"]');await pg.wait_for_timeout(400);await pg.click('[data-room="r4"]');await pg.wait_for_timeout(300);await pg.click('#smeas');await pg.wait_for_timeout(300)
        await pg.click('[data-qw="0"]');await pg.fill('#qin','503');await pg.wait_for_timeout(100)
        await pg.click('#qelev');await pg.wait_for_timeout(300)
        await pg.click('#wadw');await pg.wait_for_timeout(300)
        await pg.fill('[data-wk="end"]','80');await pg.locator('[data-wk="end"]').press('Tab');await pg.wait_for_timeout(200)
        await pg.click('#wadd');await pg.wait_for_timeout(300)
        # drag door
        r=await pg.locator('#wsvg [data-op] rect').nth(1).bounding_box()
        await pg.mouse.move(r['x']+r['width']/2,r['y']+r['height']/2);await pg.mouse.down();await pg.mouse.move(r['x']-60,r['y']+r['height']/2,steps=6);await pg.mouse.up();await pg.wait_for_timeout(200)
        await pg.screenshot(path=os.path.join(OUT,'v6-wall.png'),full_page=True)
        await pg.click('#wadopt');await pg.wait_for_timeout(300)
        print('L',await pg.input_value('#wvL'))
        await pg.click('#wback');await pg.wait_for_timeout(300);await pg.click('#back');await pg.wait_for_timeout(300)
        await pg.click('#medit');await pg.wait_for_timeout(300);await pg.click('#zf2') if await pg.locator('#zf2').count() else None
        await pg.screenshot(path=os.path.join(OUT,'v6-plan.png'))
        print('errors',errs)
        await b.close()
asyncio.run(main())
