# AB+TT+LMR
import json,os
from urllib.request import Request,urlopen
U=os.environ["MAKEFUN_ENV_URL"]
def post(p,b):
 q=Request(U+p,data=json.dumps(b).encode(),headers={"content-type":"application/json"})
 return json.load(urlopen(q))
bl=int.bit_length;I=300000
ST=[];JP=[]
for s in range(32):
 r,f=s>>2,(s&3)*2+((s>>2)&1);a=[];c=[]
 for dr,df in((1,1),(1,-1),(-1,1),(-1,-1)):
  r1,f1=r+dr,f+df
  if 0<=r1<8 and 0<=f1<8:
   a.append(r1*4+(f1>>1))
   r2,f2=r+2*dr,f+2*df
   if 0<=r2<8 and 0<=f2<8:c.append((r1*4+(f1>>1),r2*4+(f2>>1)))
 ST.append(a);JP.append(c)
def jc(sd,pos,tk,pa,kg,occ,op,out):
 ex=0
 for md,ld in JP[pos]:
  if not kg and (ld>>2<pos>>2)==(sd==0):continue
  if op>>md&1 and not tk>>md&1 and not (occ&~tk)>>ld&1:
   ex=1
   if not kg and ld>>2==7-7*sd:out.append(pa+(ld,))
   else:jc(sd,ld,tk|1<<md,pa+(ld,),kg,occ,op,out)
 if not ex and len(pa)>1:out.append(pa)
def caps(B,W,K,sd):
 out=[];m=(B,W)[sd]
 while m:
  l=m&-m;s=bl(l)-1;m^=l
  jc(sd,s,0,(s,),(K>>s)&1,(B|W)^(1<<s),(W,B)[sd],out)
 return out
def steps(B,W,K,sd):
 occ=B|W;out=[];m=(B,W)[sd]
 while m:
  l=m&-m;s=bl(l)-1;m^=l;kg=(K>>s)&1
  for t in ST[s]:
   if not kg and (t>>2<s>>2)==(sd==0):continue
   if not occ>>t&1:out.append((s,t))
 return out
def moves(B,W,K,sd):
 c=caps(B,W,K,sd)
 return (c,1)if c else(steps(B,W,K,sd),0)
def apply(B,W,K,sd,p):
 s,e=p[0],p[-1];kg=(K>>s)&1;cm=0
 for a,b in zip(p,p[1:]):
  if abs(a//4-b//4)==2:
   ra,fa=a>>2,(a&3)*2+((a>>2)&1);rb,fb=b>>2,(b&3)*2+((b>>2)&1)
   cm|=1<<(((ra+rb)//2)*4+(((fa+fb)//2)>>1))
 if sd==0:B=B&~(1<<s)|1<<e;W&=~cm
 else:W=W&~(1<<s)|1<<e;B&=~cm
 K&=~(1<<s|cm)
 if kg or e>>2==7-7*sd:K|=1<<e
 return B,W,K
AV=[0,0,2,4,7,11,16,0]
def _p(s):
 r,f=s>>2,(s&3)*2+((s>>2)&1)
 v=AV[r]+3*(2<=f<=5)-(f%7==0)
 if r==0:v+=(0,8,4,8)[f//2]
 return 100+v
PS=[_p(s)for s in range(32)]
def ev(B,W,K):
 sb=sw=mb=mw=n=0;x=B
 while x:
  l=x&-x;s=bl(l)-1;x^=l;n+=1
  k=K>>s&1;sb+=190 if k else PS[s];mb+=100+90*k
 x=W
 while x:
  l=x&-x;s=bl(l)-1;x^=l;n+=1
  k=K>>s&1;sw+=190 if k else PS[31-s];mw+=100+90*k
 t=(mb-mw)*(24-n)
 return sb-sw+(t//96 if t>=0 else-((-t)//96))
TT={};ND=[0];LM=[0];TN=[0]
class TO(Exception):pass
def qs(B,W,K,sd,a,b,ncp):
 ND[0]+=1
 if ND[0]>LM[0]:raise TO
 if ncp>=40:return 0
 c=caps(B,W,K,sd)
 if not c:
  if not steps(B,W,K,sd):return-100000
  e=ev(B,W,K);return e*(1-sd*2)
 bs=-I
 for p in c:
  B2,W2,K2=apply(B,W,K,sd,p)
  v=-qs(B2,W2,K2,1-sd,-b,-a,0)
  if v>bs:bs=v
  if v>a:a=v
  if a>=b:break
 return bs
def sr(B,W,K,sd,d,a,b,ply,ncp):
 ND[0]+=1
 if ND[0]>LM[0]:raise TO
 if ncp>=40:return 0
 if d<=0:return qs(B,W,K,sd,a,b,ncp)
 k=(B,W,K,sd);e=TT.get(k);bm=None
 if e:
  bm=e[3]
  if e[0]>=d:
   v,fl=e[1],e[2]
   if fl==0:return v
   if fl==1:a=max(a,v)
   else:b=min(b,v)
   if a>=b:return v
 mv,ic=moves(B,W,K,sd)
 if not mv:return-100000+ply
 if bm in mv:mv.remove(bm);mv.insert(0,bm)
 a0,b0=a,b;bs=-I;bp=None;q=0 if ic else ncp+1;i=0
 for p in mv:
  B2,W2,K2=apply(B,W,K,sd,p);i+=1
  if i<4 or ic or d<3:v=-sr(B2,W2,K2,1-sd,d-1,-b,-a,ply+1,q)
  else:
   v=-sr(B2,W2,K2,1-sd,d-2,-a-1,-a,ply+1,q)
   if v>a:v=-sr(B2,W2,K2,1-sd,d-1,-b,-a,ply+1,q)
  if v>bs:bs=v;bp=p
  if v>a:a=v
  if a>=b:break
 TT[k]=(d,bs,2 if bs<=a0 else 1 if bs>=b0 else 0,bp)
 return bs
def choose(B,W,K,sd,ncp):
 mv,ic=moves(B,W,K,sd)
 if len(mv)==1:return mv[0]
 if len(TT)>400000:TT.clear()
 LM[0]=70000 if TN[0]<=8000000 else 20000;ND[0]=0;bp=mv[0];d=1
 while d<=30:
  try:sr(B,W,K,sd,d,-I,I,0,ncp)
  except TO:break
  e=TT.get((B,W,K,sd))
  if e and e[3]:bp=e[3]
  if ND[0]>=LM[0]:break
  d+=1
 TN[0]+=ND[0]
 return bp
def nm(s):return"abcdefgh"[(s&3)*2+((s>>2)&1)]+str((s>>2)+1)
def parse(g):
 f=g.split();B=W=K=0
 for i,ch in enumerate(f[0]):
  if ch==".":continue
  if ch in"bB":B|=1<<i
  else:W|=1<<i
  if ch.isupper():K|=1<<i
 return B,W,K,0 if f[1]=="b" else 1,int(f[2])
while True:
 g=post("/game",{})
 if g["status"]=="done":break
 while g["status"]=="your_move":
  B,W,K,sd,ncp=parse(g["position"])
  ms="".join(nm(s)for s in choose(B,W,K,sd,ncp))
  L=g["legal_moves"]
  if ms not in L:ms=L[0]
  g=post("/move",{"game":g["game"],"move":ms})
