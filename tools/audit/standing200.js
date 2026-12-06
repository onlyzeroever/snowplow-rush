// Standing figures and roaming bosses at the start of every job (p200, p201; Dec 6). Starts each job and checks:
//  - no snowball thrower has a prop on its head (headHit: a prop behind it with its base at the thrower's head or neck,
//    or a small prop peeking round it);
//  - no boss chaser starts inside the wild trees or bushes, and no chaser's path map has a wild cell in it.
//   node tools/audit/standing200.js [page=index6.html]
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const PAGE = process.argv[2] || 'index6.html';
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const p = await (await b.newContext({ viewport: { width: 360, height: 640 } })).newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto(`http://127.0.0.1:8765/${PAGE}?test=1&review=all`); await p.waitForTimeout(1000);
  const res = await p.evaluate(() => {
    const R = window.__SR, EV = window.__EV, out = { throwers: 0, chasers: 0, bad: [] };
    R.LEVELS.forEach((L, i) => {
      EV(`(()=>{tNow=0;save.tut=true;save.privSeen=true;save.story=save.story||{};AREA_SEQ.forEach(a=>save.story[a]=true);save.dailyEver=true;offerOpen=null;return 1;})()`);
      try { R.startLevel(i); } catch (e) { out.bad.push(L.id + ': start ' + e.message); return; }
      const r = JSON.parse(EV(`JSON.stringify((()=>{const o={t:0,c:0,bad:[]};
        for(const h of G.hazards){if(h.kind==='thrower'&&h.sx!=null){o.t++;if(headHit(h.sx,h.sy))o.bad.push('thrower on head at '+h.sx+','+h.sy);}
          if(h.kind==='chaser'){o.c++;if(wildHit({x:h.x,y:h.y,w:h.w,h:h.h}))o.bad.push((h.C&&h.C.name)+' starts in the wilds');chaserMap(h);const cs=6;let n=0;
            for(let r=0;r<h.rows;r++)for(let k=0;k<h.cols;k++)if(h.pass[r*h.cols+k]&&wildHit({x:k*cs+cs/2-h.w/2,y:r*cs+cs/2-h.h/2,w:h.w,h:h.h}))n++;if(n)o.bad.push((h.C&&h.C.name)+' path map has '+n+' wild cells');}}
        return o;})())`));
      out.throwers += r.t; out.chasers += r.c; for (const x of r.bad) out.bad.push(L.id + ': ' + x);
      EV('state="map";1');
    });
    return out;
  });
  await b.close();
  for (const x of res.bad) console.log('FAIL', x);
  if (errs.length) console.log('page errors', errs.slice(0, 3));
  const fails = res.bad.length + errs.length;
  console.log(`${res.throwers} throwers, ${res.chasers} chasers checked; ${fails ? 'FAILS ' + fails : 'ALL OK'}`);
  process.exit(fails ? 1 : 0);
})();
