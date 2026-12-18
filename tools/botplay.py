# Real-logic bot: plays levels with human-limited spin speed (9 rad/s) and reports results.
# Usage (from helix-ios): <venv>/bin/python -I tools/botplay.py [first] [last] [shot.png]
import sys, os
from playwright.sync_api import sync_playwright
a = int(sys.argv[1]) if len(sys.argv) > 1 else 1; b = int(sys.argv[2]) if len(sys.argv) > 2 else 30
shot = sys.argv[3] if len(sys.argv) > 3 else None
url = 'file://' + os.path.abspath('App/index.html')
BOT = r"""([L]) => { const H = __H; H.level = L; H.buildLevel(); H.setState('playing');
  const SEG = H.SEG, TAU = Math.PI * 2, dt = 1 / 60; let t = 0, maxFire = 0;
  for (; t < 240 && H.state === 'playing'; t += dt) {
    const fl = H.floors[H.nextFloor];
    if (fl && !H.fire) {
      // nearest gap center, as a phi target
      let bestD = 1e9;
      for (let i = 0; i < fl.length; i++) if (fl[i] === 0) {
        let d = (-(i + 0.5) * SEG) - H.phi; d = ((d % TAU) + TAU + Math.PI) % TAU - Math.PI;
        if (Math.abs(d) < Math.abs(bestD)) bestD = d; }
      const top = -H.nextFloor * 4.2 + 0.33, h = H.by - top;
      const tc = H.vy > 0 ? 1 : (-H.vy - Math.sqrt(Math.max(0, H.vy * H.vy - 2 * 30 * h))) / -30; // time to contact
      if (Math.abs(bestD) / 9 < tc * 0.9 || H.vy > 0) H.phi += Math.sign(bestD) * Math.min(Math.abs(bestD), 9 * dt);
    }
    H.update(dt); if (H.fire) maxFire++;
  }
  return { L, state: H.state, t: +t.toFixed(1), score: H.score, fireFrames: maxFire, floors: H.floors.length }; }"""
with sync_playwright() as p:
    br = p.chromium.launch(args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
    pg = br.new_page(viewport={'width': 390, 'height': 844}, device_scale_factor=1)
    errs = []; pg.on('pageerror', lambda e: errs.append(str(e))); pg.on('console', lambda m: m.type == 'error' and errs.append(m.text))
    pg.goto(url); pg.wait_for_timeout(1500)
    if shot: pg.screenshot(path=shot)
    # perf: CPU time per frame (update + render submit) and draw calls
    pf = pg.evaluate("""() => new Promise(r => { const xs = []; const f = () => { xs.push(window.__cpu); xs.length < 120 ? requestAnimationFrame(f) : r({
      avg: xs.reduce((a, b) => a + b) / xs.length, calls: __H.renderer.info.render.calls, tris: __H.renderer.info.render.triangles }) }; f(); })""")
    print('perf', pf)
    pg.evaluate("() => { window.requestAnimationFrame = () => 0; }")  # stop the live loop; bot drives update()
    fails = 0
    for L in range(a, b + 1):
        r = pg.evaluate(BOT, [L]); ok = r['state'] == 'won'; fails += not ok
        print(('OK ' if ok else 'FAIL ') + str(r))
    print('errors', errs[:5]); print('FAILS', fails)
    br.close()
