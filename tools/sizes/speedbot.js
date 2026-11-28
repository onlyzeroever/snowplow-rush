// Bump anatomy: the test bot plays jobs with big machines and every hit is logged with what it hit and how.
//   node bumpbot.js page=app6.html [q=lab] jobs=a,b|area:suburbs,farm machines=truck,super lv=6 [workers=2] out=/tmp/x.json
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const fs = require('fs');
const { PLAY, seedOf } = require('/home/claude/snowplow-rush/tools/audit/botplay.js');
const A = {}; for (const a of process.argv.slice(2)) { const i = a.indexOf('='); if (i > 0) A[a.slice(0, i)] = a.slice(i + 1); }
const PAGE = A.page || 'app6.html', URL = `http://127.0.0.1:8765/${PAGE}?test=1&review=all${A.q ? '&' + A.q : ''}`;
const BWO = A.bw ? JSON.parse(A.bw) : null; const SEEDS = +(A.seeds || 1), LV = +(A.lv || 6), WORKERS = +(A.workers || 2), MACH = (A.machines || 'truck,super,rotary,icebreaker').split(',');
const HOOK = `(()=>{if(!window.__bwh){window.__bwh=1;const b0=bladeCells;bladeCells=function(t){t=t||tool();if(window.__BW&&window.__BW[t.id])return window.__BW[t.id];return b0(t);};}if(window.__hw)return 1;window.__hw=1;window.__hl=[];const h0=hit;
  hit=function(kind,spill){if(P.inv<=0&&state==='play'){const o=G.lastOb;let cat='hazard';
    if(kind==='ob'){cat=!o?'wild':o.bld?'building':(G.cows&&G.cows.includes(o))?'cow':(o.kind?'mover':(o.w*o.h>=400?'bigprop':'prop'));}
    const fv=(P.f===0||P.f===2),ax=Math.abs(P.vx)>=Math.abs(P.vy)?'x':'y';
    window.__hl.push({cat,vx:Math.round(P.vx),vy:Math.round(P.vy),f:P.f,ow:o?o.w|0:0,oh:o?o.h|0:0,front:(fv&&ax==='y')||(!fv&&ax==='x')});}
    return h0.apply(this,arguments);};return 1;})()`;

(async () => {
  const browser = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--autoplay-policy=no-user-gesture-required'] });
  const pages = [];
  for (let w = 0; w < WORKERS; w++) {
    const p = await (await browser.newContext({ viewport: { width: 360, height: 640 } })).newPage();
    await p.goto(URL); await p.waitForTimeout(900); pages.push(p);
  }
  let jobs = A.jobs || 'area:suburbs,farm';
  if (jobs.startsWith('area:')) {
    const areas = jobs.slice(5).split(',');
    jobs = (await pages[0].evaluate(a => window.__SR.LEVELS.filter(L => a.includes(L.area)).map(L => L.id), areas));
  } else jobs = jobs.split(',');
  const tasks = []; for (let sd = 1; sd <= SEEDS; sd++) for (const j of jobs) for (const m of MACH) tasks.push([j, m, sd]);
  const out = []; let next = 0;
  await Promise.all(pages.map(async p => {
    for (;;) {
      const k = next++; if (k >= tasks.length) return;
      const [job, m, sd] = tasks[k];
      await p.evaluate(([h, bw, secs, job]) => { window.__EV(h); window.__hl = []; window.__BW = bw; if (secs) { const L = window.__SR.LEVELS.find(x => x.id === job); if (L.__t0 == null) L.__t0 = L.time; L.time = secs; } }, [HOOK, BWO, +(A.secs || 0), job]);
      const r = await p.evaluate(PLAY, [job, m, LV, seedOf(job + '/' + m + (sd > 1 ? '/' + sd : '')), true]);
      const hl = await p.evaluate(() => window.__hl.splice(0));
      const secs = r.steps ? r.steps / 30 : null;
      out.push({ job, m, sd, bw: BWO, area: r.area, pct: r.pct, stars: r.stars, tStar: r.tStar, hits: r.hits, steps: r.steps, secs, stuck: r.stuck, ta: r.ta, err: r.err, log: hl });
      if (out.length % 20 === 0) console.log(out.length + '/' + tasks.length);
    }
  }));
  fs.writeFileSync(A.out || '/tmp/bumpbot.json', JSON.stringify(out));
  console.log('done', out.length, 'runs ->', A.out || '/tmp/bumpbot.json');
  await browser.close();
})();
