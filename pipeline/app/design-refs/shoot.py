import asyncio, sys
from playwright.async_api import async_playwright
B="http://127.0.0.1:8799"; O="/workspace/cs-redesign/"
async def main():
    async with async_playwright() as p:
        br=await p.chromium.launch(executable_path="/opt/google/chrome/chrome",args=["--no-sandbox","--autoplay-policy=no-user-gesture-required"])
        pg=await br.new_page(viewport={"width":1440,"height":1000})
        errs=[]; pg.on("pageerror",lambda e:errs.append(str(e))); pg.on("console",lambda m:errs.append("console:"+m.text) if m.type=="error" else None)
        await pg.goto(B+"/login"); await pg.screenshot(path=O+"0-login.png")
        await pg.goto(B+"/?demo=1"); await pg.wait_for_timeout(2500); await pg.screenshot(path=O+"1-new-edit.png",full_page=False)
        await pg.hover("#sb"); await pg.wait_for_timeout(500); await pg.screenshot(path=O+"2-sidebar-open.png"); await pg.mouse.move(900,500)
        await pg.evaluate("document.querySelector('#livesec').scrollIntoView()"); await pg.wait_for_timeout(600); await pg.screenshot(path=O+"3-progress-agent-plan.png")
        await pg.click("#kind button[data-k=longform]"); await pg.wait_for_timeout(300); await pg.evaluate("document.querySelector('#panel').scrollTop=0"); await pg.screenshot(path=O+"1b-new-edit-longform.png")
        await pg.click("#kind button[data-k=clips]")
        await pg.evaluate("tab('finished')"); await pg.wait_for_timeout(3500); await pg.screenshot(path=O+"4-finished.png")
        await pg.evaluate("document.querySelector('#panel').scrollTop=700"); await pg.wait_for_timeout(1500); await pg.screenshot(path=O+"4b-finished-scrolled.png")
        await pg.evaluate("document.querySelector('#flist .tile').click()"); await pg.wait_for_timeout(1500); await pg.screenshot(path=O+"5-player.png"); await pg.keyboard.press("Escape")
        await pg.evaluate("tab('youtube')"); await pg.wait_for_timeout(800); await pg.screenshot(path=O+"6-youtube-collapsed.png")
        await pg.evaluate("toggleYT('1022080600-12f0')"); await pg.wait_for_timeout(2500); await pg.screenshot(path=O+"7-youtube-expanded.png")
        await pg.evaluate("document.querySelector('#panel').scrollTop=600"); await pg.wait_for_timeout(500); await pg.screenshot(path=O+"7b-youtube-expanded-thumbs.png")
        await pg.evaluate("document.querySelector('.yt.open .acc .gh').click()"); await pg.wait_for_timeout(1200); await pg.evaluate("document.querySelector('.yt.open .acc').scrollIntoView()"); await pg.screenshot(path=O+"7c-youtube-outliers.png")
        await pg.evaluate("tab('scripts')"); await pg.wait_for_timeout(500); await pg.evaluate("document.querySelector('#slist .gh')&&document.querySelector('#slist .gh').click()"); await pg.wait_for_timeout(800); await pg.screenshot(path=O+"8-scripts.png")
        await pg.evaluate("tab('reels')"); await pg.wait_for_timeout(3000); await pg.screenshot(path=O+"9-top-reels.png")
        m=await br.new_page(viewport={"width":390,"height":844},is_mobile=True); await m.goto(B+"/?demo=1"); await m.wait_for_timeout(2000); await m.screenshot(path=O+"10-mobile.png")
        await m.evaluate("mobile(true)"); await m.wait_for_timeout(500); await m.screenshot(path=O+"11-mobile-menu.png")
        print("\n".join(errs) or "no page errors"); await br.close()
asyncio.run(main())
