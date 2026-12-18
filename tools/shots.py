# Mid-game screenshot (level 8, after a fireball) and the 1024 app icon. Usage: <venv python> -I tools/shots.py <outdir>
import sys, os
from playwright.sync_api import sync_playwright
out = sys.argv[1]; url = 'file://' + os.path.abspath('App/index.html')
with sync_playwright() as p:
    br = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = br.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=2)
    pg.goto(url); pg.wait_for_timeout(800)
    pg.evaluate("""() => { window.requestAnimationFrame = () => 0; const H = __H; H.level = 8; H.buildLevel(); H.setState('playing');
      document.getElementById('start').classList.add('hide');
      for (let k = 0; k < 400; k++) { const fl = H.floors[H.nextFloor]; const i = fl.indexOf(0); if (H.vy > 0) H.phi = -(i + 0.5) * H.SEG; H.update(1/60); }
      H.renderer.render.call(H.renderer, ...window.__sc); }""") if False else None
    pg.evaluate("""() => new Promise(r => { const H = __H; H.level = 8; H.buildLevel(); H.setState('playing');
      document.getElementById('start').classList.add('hide'); let k = 0;
      const f = () => { const fl = H.floors[H.nextFloor]; const i = fl.indexOf(0); if (H.vy > 0 && !H.fire) H.phi = -(i + 0.5) * H.SEG;
        if (++k < 200) setTimeout(f, 16); else r(); }; f(); })""")
    pg.screenshot(path=out + '/mid.png')
    ic = br.new_page(viewport={'width': 512, 'height': 512}, device_scale_factor=2)
    ic.goto(url); ic.wait_for_timeout(600)
    ic.add_style_tag(content='#hud,#start,#pops{display:none!important} canvas{transform:scale(1.75) translateY(-6%)}')
    ic.evaluate("() => { __H.level = 2; __H.buildLevel(); __H.level = 1; }"); ic.wait_for_timeout(900)
    ic.screenshot(path=out + '/icon.png')
    br.close()
