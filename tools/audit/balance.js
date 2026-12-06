// Balance sweep (Dec 5): every job x every machine a player could have there x upgrade levels, played by the test bot
// (tools/audit/botplay.js) without drawing (window.__noDraw, p196), so old and new builds compare run for run.
//   node tools/audit/balance.js page=index6.html out=/tmp/bal.json [workers=2] [seeds=1] [lvs=0,3,6] [set=base|rides] [ride=jet|monster|mech|dragon: the Wild Ride for set=rides]
//        [jobs=all|id,id] [q=extra&query] [avoid=1: the bot steers round people, like a player] [mach=arrive2|id,id] [cfg={json}: bot settings]
// set=base:  each job with the area's arrival machine and every machine after it up to the Icebreaker (Wild Ride jobs:
//            their own ride); lvs = SPEED and WIDTH levels of that machine.
// set=rides: each normal job with the Jet (the ride testers use everywhere); lvs = the levels of your best machine
//            (the Icebreaker), which sets the ride's width and speed.
// Needs the page on :8765 built with p196 (__noDraw). Writes every run; summarise with tools/audit/balance_report.py.
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const fs = require('fs');
const A = {}; for (const a of process.argv.slice(2)) { const i = a.indexOf('='); if (i > 0) A[a.slice(0, i)] = a.slice(i + 1); }
const { PLAY, seedOf } = require(__dirname + '/botplay.js');
const PAGE = A.page || 'index6.html', OUT = A.out || '/tmp/bal.json', W = +(A.workers || 2), SEEDS = +(A.seeds || 1),
  LVS = (A.lvs || '0,3,6').split(',').map(Number), SET = A.set || 'base', JOBS = A.jobs || 'all', AVOID = A.avoid === '1', MACH = A.mach || '';
const URL = `http://127.0.0.1:8765/${PAGE}?test=1${A.q ? '&' + A.q : ''}`;
// the machine a typical player has when they arrive in each area (as botplay.js)
const ARRIVE = { suburbs: 'shovel', farm: 'tractor', city: 'truck', themepark: 'super', harbour: 'loader', ski: 'snowcat', pass: 'rotary', north: 'rotary' };
(async () => {
  const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--autoplay-policy=no-user-gesture-required'] });
  const p0 = await (await browser.newContext({ viewport: { width: 360, height: 640 } })).newPage();
  await p0.goto(URL); await p0.waitForTimeout(800);
  const plan = await p0.evaluate(([SET, JOBS, ARRIVE, RIDE]) => { const R = window.__SR, T = R.TOOLS.map(t => t.id), out = [], ib = T.indexOf('icebreaker');
    R.LEVELS.forEach(L => { if (L.id === 'farm_old') return; if (JOBS !== 'all' && !JOBS.split(',').includes(L.id)) return;
      if (SET === 'base') { if (L.tool) out.push([L.id, L.tool, L.area]); else { const e = Math.max(0, T.indexOf(ARRIVE[L.area] || 'shovel')); for (let i = e; i <= ib; i++) out.push([L.id, T[i], L.area]); } }
      else if (!L.tool) out.push([L.id, RIDE, L.area]); });
    return { out, nd: typeof window.__STEP === 'function' }; }, [SET, JOBS, ARRIVE, A.ride || 'jet']);
  await p0.context().close();
  const ORD = ['shovel', 'pusher', 'blower', 'tractor', 'truck', 'super', 'loader', 'snowcat', 'rotary', 'icebreaker'];
  const keep = (job, m, area) => { if (!MACH) return true; if (MACH === 'arrive2') { const e = ORD.indexOf(ARRIVE[area]); const i = ORD.indexOf(m); return i < 0 || (i >= e && i <= e + 1); } return MACH.split(',').includes(m); };
  const tasks = []; for (const [job, m, area] of plan.out) if (keep(job, m, area)) for (const lv of LVS) for (let sd = 0; sd < SEEDS; sd++) tasks.push({ job, m, area, lv, sd });
  console.log(`${PAGE}: ${tasks.length} runs (${LVS.length} levels x ${SEEDS} seeds), avoid ${AVOID}, mach ${MACH || 'all'}, ${W} workers`);
  const res = []; let done = 0; const t0 = Date.now();
  const worker = async () => {
    while (tasks.length) { const t = tasks.shift(); const ctx = await browser.newContext({ viewport: { width: 360, height: 640 } }), page = await ctx.newPage(); let pe = '';
      page.on('pageerror', e => { pe += e.message.slice(0, 140) + ' | '; });
      let r; const w0 = Date.now();
      try { await page.goto(URL); await page.waitForTimeout(350);
        if (A.cfg) await page.evaluate(c => { window.__BOTCFG = JSON.parse(c); }, A.cfg);
        await page.evaluate(([set, lv]) => { window.__noDraw = true; if (set === 'rides') window.__EV(`(()=>{const m=mLv('icebreaker');m.speed=${lv};m.size=${lv};return 1;})()`); }, [SET, t.lv]);
        r = await page.evaluate(PLAY, [t.job, t.m, SET === 'rides' ? 0 : t.lv, seedOf(t.job + '/' + t.m + '/' + t.lv + (t.sd ? '/' + t.sd : '')), AVOID]);
        r.bw = await page.evaluate(() => window.__EV('bladeCells()*2'));
      } catch (e) { r = { job: t.job, tool: t.m, err: 'page: ' + String(e).slice(0, 160) }; }
      Object.assign(r, { area: t.area, lv: t.lv, sd: t.sd, set: SET, wall: Date.now() - w0 }); if (pe) r.err = (r.err || '') + pe;
      res.push(r); await ctx.close(); done++;
      if (done % 50 === 0) { const el = (Date.now() - t0) / 1000; console.log(`  ${done}/${done + tasks.length}  ${Math.round(el)}s  (~${Math.round(el / done * tasks.length / 60)} min left)`); fs.writeFileSync(OUT, JSON.stringify({ page: PAGE, set: SET, lvs: LVS, seeds: SEEDS, partial: true, res })); } } };
  await Promise.all(Array.from({ length: W }, worker));
  await browser.close();
  fs.writeFileSync(OUT, JSON.stringify({ page: PAGE, set: SET, lvs: LVS, seeds: SEEDS, when: new Date().toISOString(), res }));
  const errs = res.filter(r => r.err).length;
  console.log(`done ${res.length} runs in ${Math.round((Date.now() - t0) / 1000)} s, errors ${errs} -> ${OUT}`);
})();
