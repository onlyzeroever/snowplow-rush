# BOSS CHASERS go round the wild trees and bushes (Dec 6). A chaser's path map (6 px cells) only knew props, while its
# moves are blocked by the wilds, so it routed into tree strips and got tangled there: Benny Bear spent Opening Day in the
# pines along the edge (playthrough review, Dec 5: "feet in the trees"), and he and the Forklift (Festival) even started
# inside a strip. Six of the eight bosses had wild cells in their path maps (Opening Day 18%, Snowball 20%, Yeti 38%).
# Wild cells now count as blocked in the path map, and a chaser that starts in the wilds moves out to the nearest clear
# spot (up to 60 px), so bosses hunt you as designed ("Bosses have a chaser hunting you all job").
import sys
f=sys.argv[1];s=open(f,encoding='utf-8').read()
def rep(a,b_,cnt=1):
    global s;assert s.count(a)==cnt,(a[:90],s.count(a));s=s.replace(a,b_)
rep("if(ok)for(const o of G2.obstacles)if(x<o.x+o.w&&x+hz.w>o.x&&y<o.y+o.h&&y+hz.h>o.y){ok=false;break;}hz.pass[r*cols+c2]=ok?1:0;}",
    "if(ok)for(const o of G2.obstacles)if(x<o.x+o.w&&x+hz.w>o.x&&y<o.y+o.h&&y+hz.h>o.y){ok=false;break;}if(ok&&wildHit({x,y,w:hz.w,h:hz.h}))ok=false;hz.pass[r*cols+c2]=ok?1:0;}")
rep("const spiral=(kind,hz,x0,y0,w,h,set)=>{if(free(kind,hz,x0,y0,w,h))return;for(let d=2;d<=30;d+=2)for(let a=0;a<16;a++){",
    "const spiral=(kind,hz,x0,y0,w,h,set,R2)=>{if(free(kind,hz,x0,y0,w,h))return;for(let d=2;d<=(R2||30);d+=2)for(let a=0;a<16;a++){")
rep("for(const hz of g.hazards){if(['dog','cart','ped','sheep','bumper'].includes(hz.kind)&&!hz.gull&&!hz.ghost)spiral(",
    "for(const hz of g.hazards)if(hz.kind==='chaser')spiral('chaser',hz,hz.x,hz.y,hz.w,hz.h,(x,y)=>{hz.x=x;hz.y=y;},60);\n  for(const hz of g.hazards){if(['dog','cart','ped','sheep','bumper'].includes(hz.kind)&&!hz.gull&&!hz.ghost)spiral(")
open(f,'w',encoding='utf-8').write(s)
print('p201 chasers: path round the wilds, start outside them')
