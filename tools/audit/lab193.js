// p192 + p193 (lab): linear machine ladder, Wild Ride widths, retimed jobs, soft bumps; OLD sizes = today's game.
// node tools/audit/lab193.js [page]   (default lab6.html on :8765)
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const PAGE = process.argv[2] || 'lab6.html';
const EXP = { super: [80, 92], loader: [88, 100], snowcat: [96, 108], rotary: [104, 116], icebreaker: [112, 124] };
const OLD = { super: '80 84 88 92 96 100 104', loader: '104 106 106 108 108 110 110', snowcat: '88 92 96 100 102 106 110', rotary: '96 100 104 108 112 116 120', icebreaker: '124 130 134 140 144 150 156' };
let fails = 0; const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) fails++; };
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--autoplay-policy=no-user-gesture-required'] });
  const probe = `(()=>{const r={on:ladderOn,blades:{},rides:{},clk:{},hard:[hardHit(100,100),hardHit(100,60),hardHit(60,100)]};
    for(const id of ['super','loader','snowcat','rotary','icebreaker']){const t=TOOLS.find(q=>q.id===id),m=mLv(id),k=m.size,o=[];for(let l=0;l<=6;l++){m.size=l;o.push(bladeRaw(t)*2);}m.size=k;r.blades[id]=o.join(' ');}
    const kt=save.tool,ku=JSON.stringify(save.mlv||{});save.tool=BASE_TOOLS-1;for(let j=0;j<BASE_TOOLS;j++){const m=mLv(TOOLS[j].id);m.size=6;m.speed=6;}
    for(let i=BASE_TOOLS;i<TOOLS.length;i++){const rt=rideTool(i);r.rides[rt.id]=[rt.width*2,rt.speed];}save.tool=kt;save.mlv=JSON.parse(ku);
    for(const L of LEVELS)r.clk[L.id]=[L.area,L.time,L.time0==null?L.time:L.time0];return JSON.stringify(r);})()`;
  const get = async q => { const ctx = await b.newContext({ viewport: { width: 360, height: 640 } }); const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(String(e).slice(0, 160)));
    await p.goto(`http://127.0.0.1:8765/${PAGE}?test=1&review=all${q}`); await p.waitForTimeout(1100); const r = JSON.parse(await p.evaluate(x => window.__EV(x), probe)); r.errs = errs; r.page = p; r.ctx = ctx; return r; };
  const N = await get('&lab'), O = await get('&lab&labsize=old'), S = await get('&lab&softbump=0');
  ok(N.on === true && O.on === false, 'ladder on in NEW sizes only');
  for (const id in EXP) {
    const want = Array.from({ length: 7 }, (_, l) => EXP[id][0] + 2 * l).join(' ');
    ok(N.blades[id] === want, `NEW ${id}: ${N.blades[id]} (every WIDTH level +2 px)`);
    ok(O.blades[id] === OLD[id], `OLD ${id} unchanged: ${O.blades[id]}`);
  }
  ok(N.rides.mech[0] === 124 && N.rides.monster[0] === 116 && N.rides.jet[0] === 108 && N.rides.dragon[0] === 100, 'Wild Rides with a maxed Icebreaker: Mech 124, Monster 116, Jet 108, Dragon 100 px ' + JSON.stringify(N.rides));
  ok(Object.values(N.rides).every(([w, sp]) => w <= 124 && sp <= 190.01), 'no ride wider than the best machine or faster than 190 px/s');
  ok(O.rides.monster[0] === 160 && O.rides.mech[0] === 160, 'OLD rides unchanged (160 px)');
  const F = { city: 1.05, themepark: 1.1, harbour: 1.1, north: 1.1, secret: 1.1 };
  let clkOk = true; for (const id in N.clk) { const [a, t, t0] = N.clk[id], want = Math.round(t0 * (F[a] || 1)); if (t !== want || O.clk[id][1] !== t0) { clkOk = false; console.log('   clock', id, a, t0, '->', t, 'want', want, 'old', O.clk[id][1]); } }
  ok(clkOk, 'clocks: City +5%, Theme Park/Harbour/North/Wild Ride jobs +10%, the rest unchanged; OLD = today');
  ok(N.hard[0] === false && N.hard[1] === true && N.hard[2] === false, 'NEW: a 45-degree graze is soft, a head-on impact hits');
  ok(O.hard.every(x => x === true), 'OLD: every bump hits (today)');
  ok(S.hard.every(x => x === true), '?softbump=0 turns soft bumps off');
  // play: maxed Icebreaker in the first driveway and a fresh Loader in the Harbour, a few seconds each, no errors
  for (const [job, m, lv] of [['driveway', 'icebreaker', 6], ['huskies', 'icebreaker', 6], [null, 'loader', 0], [null, 'monster', 0]]) {
    const r = await N.page.evaluate(([job, m, lv]) => { const R = window.__SR, EV = window.__EV;
      const ji = job ? R.LEVELS.findIndex(L => L.id === job) : R.LEVELS.findIndex(L => L.area === (m === 'loader' ? 'harbour' : 'secret'));
      const ti = R.TOOLS.findIndex(t => t.id === m);
      EV(`(()=>{save.tut=true;save.privSeen=true;save.tool=Math.max(save.tool,${Math.min(ti, 9)});${ti >= 10 ? `save.rides=save.rides||{};save.rides['${m}']=true;` : ''}save.use=${ti};const q=mLv('${m}');q.size=${lv};q.speed=${lv};_tc.k='';return 1;})()`);
      R.startLevel(ji); window.__HOLD = false; if (window.__STEP) window.__STEP(90, 1 / 30, false);
      return EV(`JSON.stringify({job:G.def.id,tool:tool().id,bw:bladeCells()*2,clock:G.def.time,state,unreach:G.unreach||0,t:run.time})`); }, [job, m, lv]);
    const o = JSON.parse(r); ok(o.state === 'play' && o.bw > 0, `plays ${o.job} with ${o.tool}: blade ${o.bw} px, clock ${o.clock} s`);
  }
  ok(N.errs.length === 0 && O.errs.length === 0, 'no page errors ' + JSON.stringify(N.errs.concat(O.errs)));
  console.log(fails ? `${fails} FAILED` : 'ALL OK');
  await b.close(); process.exit(fails ? 1 : 0);
})();
