# Test hook (test mode only): window.__noDraw makes __STEP skip drawing, so the balance bot runs ~2.4x faster.
# Results differ slightly from a drawn run (drawing uses the same random numbers), so compare like with like.
import sys
f=sys.argv[1];s=open(f,encoding='utf-8').read()
def rep(a,b_,cnt=1):
    global s;assert s.count(a)==cnt,(a[:90],s.count(a));s=s.replace(a,b_)
rep("update(dt||1/30);if(dr&&i%dr===0)draw();}draw();};", "update(dt||1/30);if(dr&&i%dr===0)draw();}if(!window.__noDraw)draw();};")
open(f,'w',encoding='utf-8').write(s)
print('p196 test hook: __noDraw for fast bot runs')
