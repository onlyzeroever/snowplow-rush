# MACHINE SIZES (Alex, Dec 5: "merge lab to main"): what the lab tested from Nov 20 to Nov 28, now in every build.
#  1. Fairer collision boxes (lab p153): the long machines' boxes are 1-4 px tighter than the art, so bumps feel fair.
#  2. Turn assist (lab p153): a big machine whose turn is blocked eases up to 10 px forward/back or across to where the
#     turn fits.
#  3. Soft bumps (lab p192): a hit (stun, combo halved, coins spilled) needs the machine to be going more INTO the
#     obstacle than along it (contact angle over ~50 degrees); a graze slides along. ?softk=<ratio> (1.2) and
#     ?softbump=0 for tests.
#  4. Linear machine ladder (lab p193): blades when bought -> fully upgraded: Super 80->92 px, Loader 88->100,
#     Snowcat 96->108, Rotary 104->116, Icebreaker 112->124; every WIDTH level adds one 2 px cell. Wild Rides get their
#     own widths under your best machine (Mech x1, Monster x0.935, Jet x0.87, Dragon x0.81; the UFO keeps its rule),
#     same power as before up to 190 px/s. Job clocks: City +5%, Theme Park, Harbour, North and Wild Ride jobs +10%.
#  Folding wings and the SMALL blade curve stay lab-only (off).
import sys
f=sys.argv[1];s=open(f,encoding='utf-8').read()
def rep(a,b_,cnt=1):
    global s;assert s.count(a)==cnt,(a[:90],s.count(a));s=s.replace(a,b_)

# 1. collision boxes
rep("function footprint(tid,x,y,f){if(isKidTool(tid))return{x:x-5,y:y-5,w:10,h:6};const s=VSPEC[tid];",
    "var CSPEC={loader:{hw:11,hh:20},icebreaker:{hw:12,hh:20},super:{hw:11,hh:20},snowcat:{hw:12,hh:19},rotary:{hw:12,hh:20},monster:{hw:11,hh:14},jet:{hw:10,hh:18},mech:{hw:13,hh:12},dragon:{hw:8,hh:17}};\n"
    "function footprint(tid,x,y,f){if(isKidTool(tid))return{x:x-5,y:y-5,w:10,h:6};const s=(CSPEC&&CSPEC[tid])||VSPEC[tid];")

# 2. turn assist + 3. soft bumps
rep("if(nf!==P.f&&!blockedBy(footprint(tid,P.x,P.y,nf)))P.f=nf;",
    "if(nf!==P.f){if(!blockedBy(footprint(tid,P.x,P.y,nf)))P.f=nf;else if(!isKidTool(tid)&&!window.__noTA)turnAssist(tid,nf,dt);}")
rep("function updatePlay(dt){",r"""const SOFTQS=(()=>{try{return new URLSearchParams(location.search);}catch(e){return new Map();}})(),SOFT_K=parseFloat(SOFTQS.get('softk'))||1.2,SOFT_ON=SOFTQS.get('softbump')!=='0';
function hardHit(a,o){return !SOFT_ON||Math.abs(a)>=Math.abs(o)*SOFT_K;}
function turnAssist(tid,nf,dt){const vert=P.f===0||P.f===2,st=Math.max(1,moveSpeed()*dt),sgF=(P.f===0||P.f===3)?-1:1,sgT=(nf===1||nf===2)?1:-1;
  for(let d=1;d<=10;d++)for(const ax of vert?['y','x']:['x','y'])for(const sg of (ax===(vert?'y':'x')?[sgF,-sgF]:[sgT,-sgT])){const ox=ax==='x'?sg*d:0,oy=ax==='y'?sg*d:0;
    if(blockedBy(footprint(tid,P.x+ox,P.y+oy,nf))||blockedBy(footprint(tid,P.x+ox,P.y+oy,P.f)))continue;
    const m=Math.min(d,st)*sg,mx=ax==='x'?m:0,my=ax==='y'?m:0;if(blockedBy(footprint(tid,P.x+mx,P.y+my,P.f)))return;P.x+=mx;P.y+=my;run.taN=(run.taN||0)+1;
    if(!blockedBy(footprint(tid,P.x,P.y,nf)))P.f=nf;return;}}
function updatePlay(dt){""")
rep("if(Math.abs(P.vx)>full*0.5&&b==='ob'&&P.bumpCd<=0)", "if(Math.abs(P.vx)>full*0.5&&hardHit(P.vx,P.vy)&&b==='ob'&&P.bumpCd<=0)")
rep("if(Math.abs(P.vy)>full*0.5&&b==='ob'&&P.bumpCd<=0)", "if(Math.abs(P.vy)>full*0.5&&hardHit(P.vy,P.vx)&&b==='ob'&&P.bumpCd<=0)")

# 4. ladder: widths and caps, ride widths, clocks (applied once at boot, before the save loads)
rep("function mspec(tid){",
"""var LADDER={super:[40,46],loader:[44,50],snowcat:[48,54],rotary:[52,58],icebreaker:[56,62]},LADDER_CLOCK={city:1.05,themepark:1.1,harbour:1.1,north:1.1,secret:1.1},
  RIDE_W2={mech:1,monster:0.935,jet:0.87,dragon:0.81},RIDE_VMAX=190,ladderOn=true;
function ladderApply(){if(ladderApply.done)return;ladderApply.done=1;
  for(const id in LADDER){const t=TOOLS.find(q=>q.id===id);if(t&&t.width0==null){t.width0=t.width;t.width=LADDER[id][0];}}
  for(const k in _mspec)delete _mspec[k];try{_tc.k='';}catch(e){}
  for(const L of LEVELS){const c=LADDER_CLOCK[L.area];if(c&&L.time0==null){L.time0=L.time;L.time=Math.round(L.time*c);}}}
function mspec(tid){""")
rep("return _mspec[tid]={speedPer:(scap-1)/MUP_LV,sizePer:(wcap-1)/MUP_LV",
    "if(ladderOn&&LADDER[tid])wcap=LADDER[tid][1]/LADDER[tid][0];return _mspec[tid]={speedPer:(scap-1)/MUP_LV,sizePer:(wcap-1)/MUP_LV")
rep("w=Math.max(8,Math.min(80,Math.round(b.w*Math.sqrt(RIDE_BOOST)*(ufo?UFO_BEAM:(RIDE_WIDE[t.id]||1)))));",
    "w=ladderOn&&!ufo&&RIDE_W2[t.id]?Math.max(8,Math.min(b.w,Math.round(b.w*RIDE_W2[t.id]))):Math.max(8,Math.min(80,Math.round(b.w*Math.sqrt(RIDE_BOOST)*(ufo?UFO_BEAM:(RIDE_WIDE[t.id]||1)))));")
rep(":Math.round(RIDE_BOOST*b.w*b.sp/w*10)/10,value:",":Math.round((ladderOn?Math.min(RIDE_VMAX,RIDE_BOOST*b.w*b.sp/w):RIDE_BOOST*b.w*b.sp/w)*10)/10,value:")
rep("loadSave();save.sess=(save.sess||0)+1;", "ladderApply();loadSave();save.sess=(save.sess||0)+1;")
open(f,'w',encoding='utf-8').write(s)
print('p195 machine sizes: fairer boxes, turn assist, soft bumps, linear ladder (Super 80-92 ... Icebreaker 112-124 px), ride widths, clocks')
