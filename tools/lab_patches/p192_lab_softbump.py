import sys
f=sys.argv[1];s=open(f,encoding='utf-8').read()
def rep(a,b_,cnt=1):
    global s;assert s.count(a)==cnt,(a[:90],s.count(a));s=s.replace(a,b_)
# SOFT BUMPS (prototype, Nov 27; lab NEW sizes only). Today a hit (stun, combo halved, coins spilled) fires whenever the
# blocked direction is over half speed, so driving diagonally past a mailbox counts as a crash. The bot log: an Icebreaker
# in the Cul-de-sac takes 36 hits in 72 s, nearly all diagonal grazes of 7x5 px props. Pros only punish real impacts:
# here a hit needs the machine to be going more INTO the obstacle than along it (contact angle over ~50 degrees);
# a graze just slides along, like scraping a wall in a racing game. Head-on crashes still count.
# ?softk=<ratio> changes the angle (1.2 default), ?softbump=0 turns it off.
rep("function turnAssist(tid,nf,dt){",
    "const SOFTQS=(()=>{try{return new URLSearchParams(location.search);}catch(e){return new Map();}})(),SOFT_K=parseFloat(SOFTQS.get('softk'))||1.2,SOFT_ON=SOFTQS.get('softbump')!=='0';\n"
    "function hardHit(a,o){return !(SOFT_ON&&labSizeNew())||Math.abs(a)>=Math.abs(o)*SOFT_K;}\n"
    "function turnAssist(tid,nf,dt){")
rep("if(Math.abs(P.vx)>full*0.5&&b==='ob'&&P.bumpCd<=0)", "if(Math.abs(P.vx)>full*0.5&&hardHit(P.vx,P.vy)&&b==='ob'&&P.bumpCd<=0)")
rep("if(Math.abs(P.vy)>full*0.5&&b==='ob'&&P.bumpCd<=0)", "if(Math.abs(P.vy)>full*0.5&&hardHit(P.vy,P.vx)&&b==='ob'&&P.bumpCd<=0)")
open(f,'w',encoding='utf-8').write(s)
print('p192 lab soft bumps: grazes slide, head-on impacts still hit (lab NEW sizes only; ?softk, ?softbump=0)')
