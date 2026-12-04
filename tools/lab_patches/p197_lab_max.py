# Lab only: ?labmax in a review save maxes SPEED and WIDTH of every owned machine (from p193; the ladder itself is in
# main since Dec 5, p195).
import sys
f=sys.argv[1];s=open(f,encoding='utf-8').read()
def rep(a,b_,cnt=1):
    global s;assert s.count(a)==cnt,(a[:90],s.count(a));s=s.replace(a,b_)
rep("save.rides[TOOLS[i].id]=true;save.labAll=1;persist();}}",
    "save.rides[TOOLS[i].id]=true;save.labAll=1;persist();}}\n"
    "if(PROTO&&REVIEW_MODE&&LABQS.has('labmax')){for(let j=0;j<=Math.min(save.tool|0,BASE_TOOLS-1);j++){const m=mLv(TOOLS[j].id);m.speed=MUP_LV;m.size=MUP_LV;}_tc.k='';persist();}")
open(f,'w',encoding='utf-8').write(s)
print('p197 lab: ?labmax')
