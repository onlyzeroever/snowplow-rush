// Machines' art against their collision boxes (p199, Dec 6). For every machine: the opaque bounds of its body (no blade)
// facing up, relative to its centre, against its box (CSPEC, else VSPEC). Ground machines may overhang by a few px (the
// art kisses a wall); flying or hovering rides (Jet, Dragon, UFO) and the Mech's arms are exempt. Fails if a ground
// machine's side overhang is over 6 px or the Monster Truck's over 2 px. The Rotary is exempt too: its overhang is the raised
// discharge chute (side) and the intake housing in front, part of the blade. Writes a picture of every machine with its box.
//   node tools/audit/fit199.js [page=index6.html] [out=/tmp/fit199.png]
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const fs = require('fs');
const PAGE = process.argv[2] || 'index6.html', OUT = process.argv[3] || '/tmp/fit199.png';
const EXEMPT = ['jet', 'dragon', 'ufo', 'mech', 'rotary'];
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const p = await (await b.newContext({ viewport: { width: 360, height: 640 } })).newPage(); const errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto(`http://127.0.0.1:8765/${PAGE}?test=1&review=all`); await p.waitForTimeout(1500);
  const out = await p.evaluate(() => JSON.parse(window.__EV(`JSON.stringify((()=>{const res=[];
    for(const tid in VSPEC){if(!VDRAW[tid])continue;const sp=VSPEC[tid],cs=(CSPEC&&CSPEC[tid])||sp,W=120,H=120,ox=60,oy=60;
      const cv=mk(W,H),g=cv.getContext('2d');let c=skinPal(tid,0);if(tid==='rotary')c=Object.assign({},c,{pl:0});if(tid==='mech')c=Object.assign({},c,{bw:60});
      VDRAW[tid](g,ox,oy,0,c);const d=g.getImageData(0,0,W,H).data;let x0=W,x1=-1,y0=H,y1=-1;
      for(let y=0;y<H;y++)for(let x=0;x<W;x++)if(d[(y*W+x)*4+3]>40){if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;if(y>y1)y1=y;}
      res.push({tid,side:Math.max(ox-x0,x1+1-ox)-cs.hw,front:oy-y0-cs.hh,back:y1+1-oy-cs.hh,hw:cs.hw,hh:cs.hh});}
    const ids=res.map(r=>r.tid),Z=4,CW=80,CH=100,cols=6,rows=Math.ceil(ids.length/cols);
    const cv=mk(CW*cols*Z,CH*rows*Z),g=cv.getContext('2d');g.imageSmoothingEnabled=false;g.fillStyle='#e8eef8';g.fillRect(0,0,cv.width,cv.height);
    ids.forEach((tid,i)=>{const v=vehicleSprite(tid,48,0,0,0),t=mk(CW,CH),tg=t.getContext('2d');const cx=CW/2,cy=CH/2+6;tg.drawImage(v.c,Math.round(cx-v.ox),Math.round(cy-v.oy));
      const fp=footprint(tid,cx,cy,0);tg.strokeStyle='rgba(230,30,40,0.9)';tg.lineWidth=1;tg.strokeRect(fp.x+0.5,fp.y+0.5,fp.w-1,fp.h-1);tg.fillStyle='#2a2a36';tg.font='8px monospace';tg.fillText(tid,2,9);
      g.drawImage(t,(i%cols)*CW*Z,Math.floor(i/cols)*CH*Z,CW*Z,CH*Z);});
    return {res,png:cv.toDataURL('image/png')};})())`)));
  fs.writeFileSync(OUT, Buffer.from(out.png.split(',')[1], 'base64'));
  await b.close();
  let fails = 0;
  for (const r of out.res) {
    const lim = EXEMPT.includes(r.tid) ? null : (r.tid === 'monster' ? 2 : 6), bad = lim != null && r.side > lim;
    if (bad) fails++;
    console.log(`${bad ? 'FAIL' : 'ok  '} ${r.tid.padEnd(11)} box +-${r.hw} x +-${r.hh}  overhang side ${r.side} front ${r.front} back ${r.back}${lim == null ? '  (exempt)' : ''}`);
  }
  if (errs.length) { fails++; console.log('page errors', errs.slice(0, 3)); }
  console.log(fails ? `FAILS ${fails}` : 'ALL OK', '->', OUT);
  process.exit(fails ? 1 : 0);
})();
