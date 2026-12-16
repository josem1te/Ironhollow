# Headless smoke test: starts a fight against each of the six bosses, mashes inputs, reports any page errors.
# Needs: pip install playwright && playwright install chromium
# Run from the project root:  python tests/smoke_fights.py   (it serves game/ itself on port 8765)
import asyncio, random, subprocess, os, sys, time
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
srv = subprocess.Popen([sys.executable, '-m', 'http.server', '8765'], cwd=os.path.join(ROOT, 'game'), stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL); time.sleep(1)
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=swiftshader", "--enable-webgl", "--ignore-gpu-blocklist"])
        pg = await b.new_page(viewport={'width': 1000, 'height': 600})
        errs = set(); pg.on('pageerror', lambda e: errs.add(str(e.stack)[:300]))
        await pg.goto('http://localhost:8765/index.html'); await pg.wait_for_timeout(2500)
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
