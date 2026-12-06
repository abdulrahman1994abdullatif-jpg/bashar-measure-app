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
        pg=await (await b.new_context(viewport={'width':390,'height':844},device_scale_factor=2)).new_page()
        errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
        await pg.goto(URL);await pg.wait_for_timeout(600)
        await pg.click('[data-p="bashar"]');await pg.wait_for_timeout(400);await pg.click('[data-room="r3"]');await pg.wait_for_timeout(300);await pg.click('#smeas');await pg.wait_for_timeout(300)
        await pg.click('#qstart');await pg.wait_for_timeout(200)
        await pg.keyboard.type('512');await pg.keyboard.press('Enter');await pg.wait_for_timeout(150)
        await pg.click('[data-qv]');await pg.wait_for_timeout(400)
        await pg.keyboard.type('503');await pg.wait_for_timeout(100)
        await pg.screenshot(path=os.path.join(OUT,'v4-sheet.png'))
        await pg.keyboard.press('Enter');await pg.keyboard.type('49');await pg.keyboard.press('Enter');await pg.wait_for_timeout(150)
        await pg.keyboard.type('101');await pg.wait_for_timeout(150)
        await pg.screenshot(path=os.path.join(OUT,'v4-corner.png'))
        await pg.click('#qx');await pg.wait_for_timeout(200)
        # tap a wall on svg
        await pg.locator('text[data-sw="3"]').click();await pg.wait_for_timeout(200)
        await pg.locator('input[data-photo="w3"]').set_input_files('/mnt/project-files/autocad/floor-plan-preview.png');await pg.wait_for_timeout(1500)
        await pg.screenshot(path=os.path.join(OUT,'v4-list.png'),full_page=True)
        print('errors',errs)
        await b.close()
asyncio.run(main())
