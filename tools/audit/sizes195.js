// p195 (+ p194, p196): machine sizes merged from the lab into every build, road fees on the stretched map.
// node tools/audit/sizes195.js [page] [prevPage] [extra query]   (pages on :8765; prevPage = the build before p195)
// Checks: blade widths per WIDTH level, Wild Ride widths/speeds, job clocks vs the previous build, soft bumps,
// fairer collision boxes, turn assist present, road-fee positions, the bot's no-draw hook, a few seconds of play.
const { chromium } = require('/opt/npm-tools/node_modules/playwright');
const PAGE = process.argv[2] || 'index6.html', PREV = process.argv[3] || '', XQ = process.argv[4] || '';
const EXP = { super: [80, 92], loader: [88, 100], snowcat: [96, 108], rotary: [104, 116], icebreaker: [112, 124] };
let fails = 0; const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) fails++; };
(async () => {
  const b = await chromium.launch({ executablePath: '/usr/bin/google-chrome', args: ['--no-sandbox', '--autoplay-policy=no-user-gesture-required'] });
  const probe = `(()=>{const bw=typeof bladeRaw==='function'?bladeRaw:bladeCells;const r={on:typeof ladderOn!=='undefined'&&ladderOn,blades:{},rides:{},clk:{},
      hard:typeof hardHit==='function'?[hardHit(100,100),hardHit(100,60),hardHit(60,100)]:null,ta:typeof turnAssist==='function',
      box:typeof CSPEC!=='undefined'?[footprint('icebreaker',100,100,0).w,VSPEC.icebreaker.hw*2]:null,
      toll:{retreat:[TOLLPOS.retreat.y,MAPPOS.retreat[1]],stadium:[TOLLPOS.stadium.y,MAPPOS.stadium[1]]}};
    for(const id of ['super','loader','snowcat','rotary','icebreaker']){const t=TOOLS.find(q=>q.id===id),m=mLv(id),k=m.size,o=[];for(let l=0;l<=6;l++){m.size=l;o.push(bw(t)*2);}m.size=k;r.blades[id]=o.join(' ');}
    const kt=save.tool,ku=JSON.stringify(save.mlv||{});save.tool=BASE_TOOLS-1;for(let j=0;j<BASE_TOOLS;j++){const m=mLv(TOOLS[j].id);m.size=6;m.speed=6;}
    for(let i=BASE_TOOLS;i<TOOLS.length;i++){const rt=rideTool(i);r.rides[rt.id]=[rt.width*2,rt.speed];}save.tool=kt;save.mlv=JSON.parse(ku);
    for(const L of LEVELS)r.clk[L.id]=[L.area,L.time];return JSON.stringify(r);})()`;
  const get = async (page, q) => { const ctx = await b.newContext({ viewport: { width: 360, height: 640 } }); const p = await ctx.newPage(); const errs = []; p.on('pageerror', e => errs.push(String(e).slice(0, 160)));
    await p.goto(`http://127.0.0.1:8765/${page}?test=1&review=all${q}`); await p.waitForTimeout(1100); const r = JSON.parse(await p.evaluate(x => window.__EV(x), probe)); r.errs = errs; r.page = p; return r; };
  const N = await get(PAGE, XQ), S = await get(PAGE, XQ + '&softbump=0'), O = PREV ? await get(PREV, XQ) : null;
  ok(N.on === true, 'ladder on');
  for (const id in EXP) { const want = Array.from({ length: 7 }, (_, l) => EXP[id][0] + 2 * l).join(' '); ok(N.blades[id] === want, `${id}: ${N.blades[id]} (every WIDTH level +2 px)`); }
  ok(N.rides.mech[0] === 124 && N.rides.monster[0] === 116 && N.rides.jet[0] === 108 && N.rides.dragon[0] === 100, 'Wild Rides with a maxed Icebreaker: Mech 124, Monster 116, Jet 108, Dragon 100 px ' + JSON.stringify(N.rides));
  ok(Object.values(N.rides).every(([w, sp]) => w <= 124 && sp <= 190.01), 'no ride wider than the best machine or faster than 190 px/s');
  if (O) { const F = { city: 1.05, themepark: 1.1, harbour: 1.1, north: 1.1, secret: 1.1 }; let clkOk = true, n = 0;
    for (const id in N.clk) { const [a, t] = N.clk[id], t0 = O.clk[id] && O.clk[id][1], want = Math.round(t0 * (F[a] || 1)); n++; if (t !== want) { clkOk = false; console.log('   clock', id, a, t0, '->', t, 'want', want); } }
    ok(clkOk, `clocks vs the previous build (${n} jobs): City +5%, Theme Park/Harbour/North/Wild Ride jobs +10%, the rest unchanged`); }
  ok(N.hard && N.hard[0] === false && N.hard[1] === true && N.hard[2] === false, 'soft bumps: a 45-degree graze slides, a head-on impact hits');
  ok(S.hard && S.hard.every(x => x === true), '?softbump=0 turns soft bumps off');
  ok(N.box && N.box[0] === 24 && N.box[1] > 24, `fairer boxes: Icebreaker box ${N.box && N.box[0]} px wide (art ${N.box && N.box[1]})`);
  ok(N.ta === true, 'turn assist present');
  ok(N.toll.retreat[0] - N.toll.retreat[1] === 40 && N.toll.stadium[0] - N.toll.stadium[1] > 0 && N.toll.stadium[0] - N.toll.stadium[1] < 80, 'road fees sit on the road below their jobs ' + JSON.stringify(N.toll));
  // a few seconds of play in four places, drawn and not drawn
  for (const [job, m, lv, nd] of [['driveway', 'icebreaker', 6, 0], ['huskies', 'icebreaker', 6, 1], ['fishmarket', 'loader', 0, 0], ['retreat', 'monster', 0, 1]]) {
    const r = await N.page.evaluate(([job, m, lv, nd]) => { const R = window.__SR, EV = window.__EV; window.__noDraw = !!nd;
      const ji = R.LEVELS.findIndex(L => L.id === job), ti = R.TOOLS.findIndex(t => t.id === m);
      EV(`(()=>{save.tut=true;save.privSeen=true;save.tool=Math.max(save.tool,${Math.min(ti, 9)});${ti >= 10 ? `save.rides=save.rides||{};save.rides['${m}']=true;` : ''}save.use=${ti};const q=mLv('${m}');q.size=${lv};q.speed=${lv};_tc.k='';return 1;})()`);
      R.startLevel(ji); window.__HOLD = false; if (window.__STEP) window.__STEP(90, 1 / 30, false);
      return EV(`JSON.stringify({job:G.def.id,tool:tool().id,bw:bladeCells()*2,clock:G.def.time,state,t:run.time})`); }, [job, m, lv, nd]);
    const o = JSON.parse(r); ok(o.state === 'play' && o.bw > 0 && o.job === job, `plays ${o.job} with ${o.tool} (${nd ? 'no draw' : 'drawn'}): blade ${o.bw} px, clock ${o.clock} s`);
  }
  ok(N.errs.length === 0 && S.errs.length === 0, 'no page errors ' + JSON.stringify(N.errs.concat(S.errs)));
  console.log(fails ? `${fails} FAILED` : 'ALL OK');
  await b.close(); process.exit(fails ? 1 : 0);
})();
