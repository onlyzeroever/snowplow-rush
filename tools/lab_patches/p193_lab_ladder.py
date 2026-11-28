import sys
f=sys.argv[1];s=open(f,encoding='utf-8').read()
def rep(a,b_,cnt=1):
    global s;assert s.count(a)==cnt,(a[:90],s.count(a));s=s.replace(a,b_)
# LINEAR MACHINE LADDER (Alex, Nov 28: "implement the 20% smaller ones ... shrink everything from the Super Plow up ...
# a linear, game-mechanics-balancing-based scale"). Lab NEW sizes only (?labsize=old = today's game).
#  - Blades (cells; x2 = px), when bought -> fully upgraded: Super 40->46 (80->92 px), Loader 44->50, Snowcat 48->54,
#    Rotary 52->58, Icebreaker 56->62 (112->124 px = 69% of the screen). Each machine is 8 px wider than the last and
#    every WIDTH level adds exactly one 2 px cell. No machine reaches ~153 px, the width where one straight pass clears
#    85% of a 180 px map (3 stars without steering).
#  - Wild Rides: their own widths under your best machine (Mech x1.0, Monster x0.935, Jet x0.87, Dragon x0.81 of its
#    blade; the UFO beam keeps its rule), same power as before (narrower = faster) up to today's top ride speed.
#  - Job clocks where the area's machine lost width: City +5%, Theme Park +10%, Harbour +10%, North +10%, Wild Ride jobs
#    +10% (economy sim: winter 1 in 306 jobs vs 300 today; every job checked with the job checker).
#  - ?labmax (review saves): every owned machine's SPEED and WIDTH maxed, for testing.
rep("function labSizeNew(){return labSizeMode()!=='old';}",
"""function labSizeNew(){return labSizeMode()!=='old';}
var LADDER={super:[40,46],loader:[44,50],snowcat:[48,54],rotary:[52,58],icebreaker:[56,62]},LADDER_CLOCK={city:1.05,themepark:1.1,harbour:1.1,north:1.1,secret:1.1},
  RIDE_W2={mech:1,monster:0.935,jet:0.87,dragon:0.81},RIDE_VMAX=190,ladderOn=false;
function labLadderApply(){ladderOn=!!(PROTO&&labSizeNew());
  if(PROTO&&REVIEW_MODE&&LABQS.has('labmax')){for(let j=0;j<=Math.min(save.tool|0,BASE_TOOLS-1);j++){const m=mLv(TOOLS[j].id);m.speed=MUP_LV;m.size=MUP_LV;}_tc.k='';persist();}
  if(!ladderOn)return;
  for(const id in LADDER){const t=TOOLS.find(q=>q.id===id);if(t&&t.width0==null){t.width0=t.width;t.width=LADDER[id][0];}}
  for(const k in _mspec)delete _mspec[k];_tc.k='';
  for(const L of LEVELS){const c=LADDER_CLOCK[L.area];if(c&&L.time0==null){L.time0=L.time;L.time=Math.round(L.time*c);}}}""")
# width caps for the ladder (one cell per WIDTH level)
rep("return _mspec[tid]={speedPer:(scap-1)/MUP_LV,sizePer:(wcap-1)/MUP_LV",
    "if(ladderOn&&LADDER[tid])wcap=LADDER[tid][1]/LADDER[tid][0];return _mspec[tid]={speedPer:(scap-1)/MUP_LV,sizePer:(wcap-1)/MUP_LV")
# Wild Rides: own widths, capped at your best machine's blade; speed keeps their power, up to today's fastest ride
rep("w=Math.max(8,Math.min(80,Math.round(b.w*Math.sqrt(RIDE_BOOST)*(ufo?UFO_BEAM:(RIDE_WIDE[t.id]||1)))));",
    "w=ladderOn&&!ufo&&RIDE_W2[t.id]?Math.max(8,Math.min(b.w,Math.round(b.w*RIDE_W2[t.id]))):Math.max(8,Math.min(80,Math.round(b.w*Math.sqrt(RIDE_BOOST)*(ufo?UFO_BEAM:(RIDE_WIDE[t.id]||1)))));")
rep(":Math.round(RIDE_BOOST*b.w*b.sp/w*10)/10,value:",":Math.round((ladderOn?Math.min(RIDE_VMAX,RIDE_BOOST*b.w*b.sp/w):RIDE_BOOST*b.w*b.sp/w)*10)/10,value:")
# switch it on at boot, after the save is loaded (lab mode is fixed for the session)
rep("save.rides[TOOLS[i].id]=true;save.labAll=1;persist();}}",
    "save.rides[TOOLS[i].id]=true;save.labAll=1;persist();}} labLadderApply();")
open(f,'w',encoding='utf-8').write(s)
print('p193 lab ladder: linear blades (Super 80-92 ... Icebreaker 112-124 px), ride widths, clocks City+5/Park+10/Harbour+10/North+10/Rides+10 (lab NEW only; ?labmax)')
