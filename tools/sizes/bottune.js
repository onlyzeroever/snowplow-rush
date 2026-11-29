// A/B the test bot: the same job/machine/seed list on a page, with a bot file and settings.
//   node bottune.js page=app6_soft.html bot=/path/botplay.js cfg='{"T":2}' set=A seeds=2 workers=2 out=/tmp/x.json
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const fs = require('fs');
const A = {}; for (const a of process.argv.slice(2)) { const i = a.indexOf('='); if (i > 0) A[a.slice(0, i)] = a.slice(i + 1); }
const { PLAY, seedOf } = require(A.bot || '/home/claude/snowplow-rush/tools/audit/botplay.js');
const URL = `http://127.0.0.1:8765/${A.page || 'app6.html'}?test=1&review=all${A.q ? '&' + A.q : ''}`;
const CFG = A.cfg ? JSON.parse(A.cfg) : null, SEEDS = +(A.seeds || 2), LV = +(A.lv || 6), WORKERS = +(A.workers || 2);
const SETS = {
  A: 'allotments/icebreaker dogpark/icebreaker maple/icebreaker tennis/icebreaker park/icebreaker maze/icebreaker orchard/icebreaker village/icebreaker '
   + 'blockparty/super tennis/super maple/super farmyard/super lane/super maze/super cornershop/truck playground/truck park/truck cornershop/rotary maze/rotary sledhill/rotary',
};
const pairs = (SETS[A.set || 'A'] || A.set).split(/\s+/).filter(Boolean).map(x => x.split('/'));
(async () => {
  const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const tasks = []; for (let sd = 1; sd <= SEEDS; sd++) for (const [j, m] of pairs) tasks.push([j, m, sd]);
  const out = []; let next = 0; const t0 = Date.now();
  await Promise.all(Array.from({ length: WORKERS }, async () => {
    for (;;) { const k = next++; if (k >= tasks.length) return; const [job, m, sd] = tasks[k];
      const page = await (await browser.newContext({ viewport: { width: 360, height: 640 } })).newPage(); let pe = '';
      page.on('pageerror', e => { pe += e.message.slice(0, 120) + ' | '; });
      await page.goto(URL); await page.waitForTimeout(500);
      if (CFG) await page.evaluate(c => { window.__BOTCFG = c; }, CFG);
      const r = await page.evaluate(PLAY, [job, m, LV, seedOf(job + '/' + m + (sd > 1 ? '/' + sd : '')), true]);
      out.push({ job, m, sd, pct: r.pct, stars: r.stars, hits: r.hits, stalls: r.stalls, stuck: r.stuck, err: r.err || (pe || null) });
      await page.context().close(); } }));
  await browser.close();
  fs.writeFileSync(A.out || '/tmp/bottune.json', JSON.stringify(out));
  const mean = out.reduce((a, r) => a + r.pct, 0) / out.length, low = out.filter(r => r.pct < 50).length, errs = out.filter(r => r.err).length;
  console.log(`${A.page} ${A.bot ? A.bot.split('/').pop() : 'botplay.js'} ${A.cfg || ''}: runs ${out.length}, mean ${mean.toFixed(1)}%, under 50%: ${low}, stars ${out.reduce((a, r) => a + r.stars, 0)}, errors ${errs}, ${Math.round((Date.now() - t0) / 1000)} s`);
})();
