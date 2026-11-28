const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const fs = require('fs');
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox'] });
  const p = await (await b.newContext({ viewport: { width: 360, height: 640 } })).newPage();
  await p.goto('http://127.0.0.1:8765/app6.html?test=1&review=all'); await p.waitForTimeout(900);
  const ids = await p.evaluate(() => window.__SR.LEVELS.map(L => [L.id, L.area]));
  const meta = [];
  for (const [id, area] of ids) {
    const r = await p.evaluate(id => { const R = window.__SR, EV = window.__EV;
      EV("(()=>{save.tut=true;save.privSeen=true;save.use=4;save.tool=Math.max(save.tool,4);return 1;})()");
      R.startLevel(R.LEVELS.findIndex(L => L.id === id)); window.__HOLD = true;
      return EV(`(()=>{const n=G.cols*G.rows,t=new Uint8Array(n);for(let i=0;i<n;i++)t[i]=(G.type[i]===T_BLOCK?1:0)|(G.depth[i]>0?2:0);
        let s='';for(let i=0;i<n;i+=8192)s+=String.fromCharCode.apply(null,t.subarray(i,i+8192));
        return JSON.stringify({cols:G.cols,rows:G.rows,pw:G.pw,ph:G.ph,start:[Math.round(P.x),Math.round(P.y)],time:G.def.time||0,name:G.def.name||'',b64:btoa(s)});})()`); }, id);
    const o = JSON.parse(r); fs.writeFileSync(`/tmp/grids/${id}.bin`, Buffer.from(o.b64, 'base64'));
    delete o.b64; meta.push({ id, area, ...o });
  }
  fs.writeFileSync('/tmp/grids/meta.json', JSON.stringify(meta));
  console.log(meta.length, 'jobs exported');
  await b.close();
})();
