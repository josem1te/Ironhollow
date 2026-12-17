# Headless smoke test: loads a fresh save (which starts the Squire prologue), then starts a fight against each of the six bosses, mashes inputs, reports any page errors.
# Needs: pip install playwright && playwright install chromium
# Run from the project root:  python tests/smoke_fights.py   (it serves game/ itself on port 8765)
# The three.js CDN is blocked on purpose, so every run also checks the offline fallback (vendor/three.min.js).
import asyncio, random, subprocess, os, sys, time
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHROME = '/opt/pw-browsers/chromium'  # preinstalled browser in Claude Code cloud sessions; ignored elsewhere
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8765'], cwd=os.path.join(ROOT, 'game'), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
async def main():
    async with async_playwright() as p:
        kw = {'executable_path': CHROME} if os.path.exists(CHROME) else {}
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"], **kw)
        pg = await b.new_page(viewport={'width': 1000, 'height': 600})
        await pg.route('https://cdn.jsdelivr.net/**', lambda r: r.abort())
        errs = set(); pg.on('pageerror', lambda e: errs.add(str(e.stack)[:300]))
        # 1. Fresh save, default settings: the forge must load offline and the Squire prologue start. Walk around a little.
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(4000)
        if not await pg.evaluate('!!window.THREE'): errs.add('three.js did not load (offline fallback failed)')
        for k in ['KeyW', 'KeyD', 'KeyS', 'KeyA']:
            await pg.keyboard.down(k); await pg.wait_for_timeout(300); await pg.keyboard.up(k)
        await pg.screenshot(path=os.path.join(ROOT, 'tests', 'start.png'))
        # 2. Fights: the hub and the Descent off bring back the old menu with the free boss pick.
        await pg.evaluate("localStorage.setItem('ih23-hub','off');localStorage.setItem('ih43-desc','off')")
        for bo in range(6):
            await pg.evaluate(f"localStorage.setItem('ih3-sel',JSON.stringify({{h:{bo%4},b:{bo}}}))"); await pg.reload(); await pg.wait_for_timeout(2500)
            await pg.click('[data-go="fight"]'); await pg.wait_for_timeout(450); await pg.click('[data-t="2"]'); await pg.keyboard.press('Space'); await pg.wait_for_timeout(3500)
            for i in range(14):
                k = random.choice(['KeyW', 'KeyA', 'KeyS', 'KeyD']); await pg.keyboard.down(k); await pg.wait_for_timeout(200); await pg.keyboard.up(k)
                await pg.keyboard.press('KeyJ'); await pg.wait_for_timeout(150); await pg.keyboard.press('KeyK')
            await pg.screenshot(path=os.path.join(ROOT, 'tests', f'fight_{bo}.png'))
        print('page errors:', errs or 'none'); await b.close()
try: asyncio.run(main())
finally: srv.terminate()
