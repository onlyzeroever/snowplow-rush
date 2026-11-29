// Trace one bot run: position, goal, plan and clearing every 0.5 s.
//   node botdbg.js page=app6_soft.html job=maze m=icebreaker lv=6 [bot=/path/botplay.js] [out=/tmp/trace.json]
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const fs = require('fs');
const A = {}; for (const a of process.argv.slice(2)) { const i = a.indexOf('='); if (i > 0) A[a.slice(0, i)] = a.slice(i + 1); }
const { PLAY, seedOf } = require(A.bot || '/home/claude/snowplow-rush/tools/audit/botplay.js');
const URL = `http://127.0.0.1:8765/${A.page || 'app6_soft.html'}?test=1&review=all${A.q ? '&' + A.q : ''}`;
(async () => {
  const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const page = await (await browser.newContext({ viewport: { width: 360, height: 640 } })).newPage();
  const errs = []; page.on('pageerror', e => errs.push(e.message));
  await page.goto(URL); await page.waitForTimeout(900);
  await page.evaluate(() => { window.__trace = []; window.__onStep = s => { if (s % 15) return; const R = window.__SR, P = R.P, G = R.G; if (!G || !P) return;
    const d = window.__botDbg ? window.__botDbg() : {}; const st = d.st || {};
    window.__trace.push([s, Math.round(P.x), Math.round(P.y), +(G.cleared / G.clearable * 100).toFixed(1), d.goal, d.plan, st.stalls || 0, st.stuck || 0, st.loops || 0, Math.round(P.vx), Math.round(P.vy)]); }; });
  const job = A.job || 'maze', m = A.m || 'icebreaker', lv = +(A.lv || 6), sd = +(A.sd || 1);
  const r = await page.evaluate(PLAY, [job, m, lv, seedOf(job + '/' + m + (sd > 1 ? '/' + sd : '')), true]);
  const tr = await page.evaluate(() => window.__trace);
  const W2 = await page.evaluate(() => window.__botDbg ? null : null);
  fs.writeFileSync(A.out || '/tmp/trace.json', JSON.stringify({ r, tr }));
  console.log(JSON.stringify({ job, m, pct: r.pct, stars: r.stars, hits: r.hits, stuck: r.stuck, stalls: r.stalls, skips: r.skips, escapes: r.escapes, loops: r.loops, err: r.err, pageErr: errs.slice(0, 2) }));
  await browser.close();
})();
