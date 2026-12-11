import asyncio
from playwright.async_api import async_playwright
B="http://127.0.0.1:8799"; O="/workspace/cs-redesign/v2/"
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/opt/google/chrome/chrome",args=["--no-sandbox"])
        pg=await br.new_page(viewport={"width":1440,"height":1000}); errs=[]; pg.on("pageerror",lambda e:errs.append(str(e)))
        await pg.goto(B+"/login"); await pg.wait_for_timeout(800); await pg.screenshot(path=O+"0-login.png")
        await pg.goto(B+"/?demo=1"); await pg.wait_for_timeout(2500); await pg.screenshot(path=O+"1-new-edit-top.png")
        await pg.evaluate("document.querySelector('#panel').scrollTop=document.querySelector('#styles').offsetTop-20"); await pg.wait_for_timeout(600)
        bb=await pg.evaluate("(()=>{const r=document.querySelector('#styles').getBoundingClientRect();return [r.x,r.y,r.width,Math.min(r.height,980-r.y)]})()")
        await pg.screenshot(path=O+"2-style-cards.png",clip={"x":bb[0]-10,"y":max(0,bb[1]-10),"width":bb[2]+20,"height":bb[3]+20})
        await pg.click("#kind button[data-k=longform]"); await pg.wait_for_timeout(400); await pg.evaluate("document.querySelector('#panel').scrollTop=document.querySelector('#styles').offsetTop+200"); await pg.wait_for_timeout(400); await pg.screenshot(path=O+"2b-style-cards-longform.png"); await pg.click("#kind button[data-k=clips]")
        await pg.evaluate("document.querySelector('#livesec').scrollIntoView()"); await pg.wait_for_timeout(500); await pg.screenshot(path=O+"3-progress.png")
        await pg.evaluate("tab('finished')"); await pg.wait_for_timeout(3500); await pg.screenshot(path=O+"4-finished.png")
        await pg.evaluate("document.querySelector('#flist .tile').click()"); await pg.wait_for_timeout(1500); await pg.screenshot(path=O+"4b-player.png"); await pg.keyboard.press("Escape")
        await pg.evaluate("tab('studio')"); await pg.hover("#sb"); await pg.wait_for_timeout(600); await pg.screenshot(path=O+"5-sidebar-open.png"); await pg.mouse.move(900,500)
        await pg.evaluate("tab('youtube')"); await pg.evaluate("toggleYT('1022080600-12f0')"); await pg.wait_for_timeout(2500); await pg.screenshot(path=O+"6-youtube.png")
        await pg.evaluate("tab('reels')"); await pg.wait_for_timeout(2500); await pg.screenshot(path=O+"7-top-reels.png")
        m=await br.new_page(viewport={"width":390,"height":844},is_mobile=True); await m.goto(B+"/?demo=1"); await m.wait_for_timeout(2000); await m.screenshot(path=O+"8-mobile.png")
        print("\n".join(errs) or "no page errors"); await br.close()
asyncio.run(main())
