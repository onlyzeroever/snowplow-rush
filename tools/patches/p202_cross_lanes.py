# CROSSINGS keep to clear rows (Dec 6). Sledders and tugs cross the whole map at the player's row and went straight
# through whatever stood there: the Junkyard's mini train through both side fences (playthrough review, Dec 5), and in
# general hedges, fences, cranes and props on 28-96% of rows (/tmp/laneaudit.js). They now cross on the clear row
# (no props or bushes right across the map) nearest to where they would have crossed, within 90 px, so still beside the
# player. Where a map has no clear row near the player they cross as before (Stadium, Castle and Sled Hill have almost
# none without moving their props). The Junkyard's side fences get a gap at 21 crossing lanes, one between each row of
# wrecks, and its train only ever comes through a gap (if none is near, it waits for the next turn).
import sys
f=sys.argv[1];s=open(f,encoding='utf-8').read()
def rep(a,b_,cnt=1):
    global s;assert s.count(a)==cnt,(a[:90],s.count(a));s=s.replace(a,b_)
rep("for(let y=0;y<ph;y+=204){ob(fenceSprite(206),0,y,0,0,12,206);ob(fenceSprite(206),168,y,0,0,12,206);}",
    "{const lanes=[68];for(let ry=90;ry<ph-60;ry+=150)lanes.push(ry+128);g.crossFixed=lanes;const cuts=lanes.map(y=>[y-4,y+13]).concat([[ph,ph]]);"
    "for(const fx of [0,168]){let y=0;for(const [a,c] of cuts){while(y<a){const hh=Math.min(206,a-y);ob(fenceGapSprite(hh,a<ph&&y+hh>=a),fx,y,0,0,12,hh);y+=hh;}y=c;}}}")
rep("function fenceSprite(h){",
    "// a fence piece that ends at a gap gets a post at its bottom end too (Dec 6)\n"
    "function fenceGapSprite(h,end){const c=fenceSprite(h);if(end){const g=c.getContext('2d');R(g,0,h-4,12,4,K);R(g,1,h-3,10,2,'#55321d');R(g,1,h-3,10,1,'#8a5a34');}return c;}\n"
    "function fenceSprite(h){")
rep("const fromLeft=Math.random()<0.5,y=clamp(P.y+rnd(-50,40),30,G.ph-20);",
    "const fromLeft=Math.random()<0.5,y=crossRow(sp.kind,clamp(P.y+rnd(-50,40),30,G.ph-20));if(y==null)continue;")
rep("function updateHazards(dt,tid){",
    "// crossings keep to rows clear of props and bushes right across the map (Dec 6)\n"
    "function crossLanes(kind){const g=G,key='_cl'+kind;if(g[key])return g[key];if(g.crossFixed&&kind==='tug')return g[key]=g.crossFixed.slice();\n"
    "  const h=kind==='tug'?9:6,out=[];for(let y=30;y<=g.ph-20;y+=2){const band={x:0,y:y-2,w:g.pw,h:h+4};let ok=!wildHit(band);if(ok)for(const o of g.obstacles)if(overlap(band,o)){ok=false;break;}if(ok)out.push(y);}\n"
    "  return g[key]=out;}\n"
    "function crossRow(kind,y0){const L=crossLanes(kind);let best=null,bd=91;for(const y of L){const d=Math.abs(y-y0);if(d<bd){bd=d;best=y;}}\n"
    "  if(best!=null)return best;return G.crossFixed&&kind==='tug'?null:y0;}\n"
    "function updateHazards(dt,tid){")
open(f,'w',encoding='utf-8').write(s)
print('p202 crossings: clear rows; Junkyard fence gaps')
