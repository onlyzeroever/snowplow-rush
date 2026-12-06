# SNOWBALL THROWERS never stand with a prop on their head (Dec 6). The start-of-job check (bodyClear) only looks at props
# drawn in FRONT of a figure, so a prop just behind one passed even when it read as sitting on the figure: the Corner
# Shop gnome stood on a thrower's cap (playthrough review, Dec 5), and an audit of every job found three more (a Street
# lamp post growing out of one, the Playground slide ending on one, an Allotments plot on one). At the start of a job a
# thrower now also steps to the nearest clear spot (the same spiral as before, up to 64 px; a few px in practice) when a
# prop behind it has 3+ opaque pixels in or next to its sprite box and either the prop's base is at its head or neck
# (3 px above to 7 px below the top of its head) or the prop is small (20 px tall or less) and peeks round it. A figure
# standing in front of something tall (a building, a greenhouse, a post with its base at the figure's waist) is fine.
import sys
f=sys.argv[1];s=open(f,encoding='utf-8').read()
def rep(a,b_,cnt=1):
    global s;assert s.count(a)==cnt,(a[:90],s.count(a));s=s.replace(a,b_)
rep("function mClear(kind,hz,x,y){return bodyClear(moverBox(kind,hz,x,y));}",
"""function mClear(kind,hz,x,y){return bodyClear(moverBox(kind,hz,x,y));}
// a prop drawn just behind a standing thrower, its bottom edge on the thrower's head, reads as standing on it (Dec 6)
function headHit(x,y){const s=SPR.thrower,w=s.width,h=s.height,bx=Math.round(x)-6,by=Math.round(y)-14,pb=propBands();
  for(let k=Math.floor((by-3)/64);k<=Math.floor((by+h)/64);k++)for(const q of (pb.get(k)||[])){if(q.base<by-3||q.base>=by+h)continue;if(q.base>by+7&&q.h>20)continue;
    const x0=Math.max(bx-1,q.x),x1=Math.min(bx+w+1,q.x+q.w),y0=Math.max(by-3,q.y),y1=Math.min(by+h,q.y+q.h);if(x1<=x0||y1<=y0)continue;
    const qa=aMask(q.spr);let n=0;for(let yy=y0;yy<y1;yy++)for(let xx=x0;xx<x1;xx++)if(qa[(yy-q.y)*q.w+(xx-q.x)]&&++n>=3)return true;}
  return false;}""")
rep("else if(hz.kind==='thrower'&&hz.sx!=null&&!mClear('thrower',hz,hz.sx,hz.sy)){",
    "else if(hz.kind==='thrower'&&hz.sx!=null&&(!mClear('thrower',hz,hz.sx,hz.sy)||headHit(hz.sx,hz.sy))){")
rep("if(ok&&mClear('thrower',hz,hz.sx+dx,hz.sy+dy)){",
    "if(ok&&mClear('thrower',hz,hz.sx+dx,hz.sy+dy)&&!headHit(hz.sx+dx,hz.sy+dy)){")
open(f,'w',encoding='utf-8').write(s)
print('p200 throwers: no prop standing on their heads')
