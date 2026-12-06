// Crossings (sledders, tugs) against props (p202, Dec 6). For every job with a crossing spawner: 400 crossings picked the
// way the game picks them (the player's row + rnd(-50,40), then crossRow) and how many run through a prop or bush.
// Fails on any, except the jobs known to have no clear rows (Stadium, Castle, Sled Hill: they cross as before).
//   node tools/audit/crossings202.js [page=index6.html]
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const PAGE = process.argv[2] || 'index6.html', KNOWN = ['stadium', 'castle', 'sledhill'];
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const p = await (await b.newContext({ viewport: { width: 360, height: 640 } })).newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto(`http://127.0.0.1:8765/${PAGE}?test=1&review=all`); await p.waitForTimeout(1000);
  const res = await p.evaluate(() => {
    const R = window.__SR, EV = window.__EV, out = [];
    R.LEVELS.forEach((L, i) => {
      EV(`(()=>{tNow=0;save.tut=true;save.privSeen=true;save.story=save.story||{};AREA_SEQ.forEach(a=>save.story[a]=true);save.dailyEver=true;offerOpen=null;return 1;})()`);
      try { R.startLevel(i); } catch (e) { return; }
      const r = JSON.parse(EV(`JSON.stringify((()=>{if(!G.spawners||!G.spawners.length)return null;const res={lv:'${L.id}',k:{}};
        const hit=(k,y)=>{const h=k==='tug'?9:6,band={x:0,y,w:G.pw,h};if(wildHit(band))return 1;for(const o of G.obstacles)if(overlap(band,o))return 1;return 0;};
        for(const sp of G.spawners){let thru=0,skip=0,far=0;for(let n=0;n<400;n++){const py=30+Math.random()*(G.ph-60),y=crossRow(sp.kind,clamp(py+rnd(-50,40),30,G.ph-20));
          if(y==null){skip++;continue;}thru+=hit(sp.kind,y);if(Math.abs(y-py)>140)far++;}res.k[sp.kind]={thru,skip,far};}
        return res;})())`));
      if (r) out.push(r);
      EV('state="map";1');
    });
    return out;
  });
  await b.close();
  let fails = 0;
  for (const r of res) for (const [k, v] of Object.entries(r.k)) {
    const bad = (v.thru > 0 && !KNOWN.includes(r.lv)) || v.far > 0;
    if (bad) fails++;
    console.log(`${bad ? 'FAIL' : 'ok  '} ${r.lv.padEnd(11)} ${k.padEnd(5)} through props ${v.thru}/400, skipped ${v.skip}, far from the player ${v.far}${KNOWN.includes(r.lv) ? '  (known: no clear rows)' : ''}`);
  }
  if (errs.length) { fails++; console.log('page errors', errs.slice(0, 3)); }
  console.log(fails ? `FAILS ${fails}` : 'ALL OK');
  process.exit(fails ? 1 : 0);
})();
