import os,sys,json,urllib.request
# Checkers engine: 8x8 English draughts (OpenSpiel rules). Board = 32 dark
# squares in env order (a1 c1 e1 g1 b2 ... h8); values 1/-1 man, 2/-2 king
# (white + / black -). Men step/capture FORWARD only, kings 1 step any
# diagonal, captures forced, multi-jump must finish, crowning ends a move.
# Search: negamax alpha-beta + iterative deepening + capture quiescence,
# fixed node budget (deterministic, no clock). Env loop at the bottom.
RC=[(i//4,(i%4)*2+i//4%2) for i in range(32)]
def _sq(r,c):
 return r*4+c//2 if 0<=r<8 and 0<=c<8 and (r+c)%2==0 else -1
NB=[];JP=[]
for i,(r,c) in enumerate(RC):
 NB.append([( _sq(r+dr,c+dc),dr) for dr,dc in ((-1,-1),(-1,1),(1,-1),(1,1)) if _sq(r+dr,c+dc)>=0])
 JP.append([( _sq(r+dr,c+dc),_sq(r+2*dr,c+2*dc),dr) for dr,dc in ((-1,-1),(-1,1),(1,-1),(1,1)) if _sq(r+dr,c+dc)>=0 and _sq(r+2*dr,c+2*dc)>=0])
# PST: man advancement (white view, row 7->0), king centrality
PM=[0,2,4,8,12,18,26,0]
PK=[0,2,4,6,6,4,2,0]
N=[0]*1
LIM=30000
def ev(b,s):
 t=0
 for i,v in enumerate(b):
  if not v:continue
  r,c=RC[i];a=abs(v)
  if a==1:t+=(100+PM[7-r] if v>0 else -(100+PM[r]))+(8 if (v>0 and r==7) or (v<0 and r==0) else 0)
  else:t+=(300+PK[c] if v>0 else -(300+PK[c]))
 return t*s
def caps(b,s,i,path,cap,out):
 p=b[i];k=abs(p)==2
 for m,l,dr in JP[i]:
  if not k and dr!=-s:continue
  if b[m] and b[m]*s<0 and not b[l]:
   q=b[:];q[m]=0;q[i]=0;q[l]=p;nc=cap+(m,)
   r=RC[l][0]
   if not k and (r==0 if s>0 else r==7):
    q[l]=2*s;out.append((tuple(path+[l]),nc));continue
   n=len(out);caps(q,s,l,path+[l],nc,out)
   if len(out)==n:out.append((tuple(path+[l]),nc))
def moves(b,s):
 out=[]
 for i,v in enumerate(b):
  if v*s>0:caps(b,s,i,[i],(),out)
 if out:return out
 for i,v in enumerate(b):
  if v*s<=0:continue
  for j,dr in NB[i]:
   if (abs(v)==2 or dr==-s) and not b[j]:out.append(((i,j),()))
 return out
def apply(b,m):
 q=b[:];p=q[m[0][0]];q[m[0][0]]=0
 for x in m[1]:q[x]=0
 q[m[0][-1]]=p
 if abs(p)==1:
  r=RC[m[0][-1]][0]
  if (p>0 and r==0) or (p<0 and r==7):q[m[0][-1]]=2*(1 if p>0 else -1)
 return q
def qs(b,s,a,be):
 N[0]+=1;v=ev(b,s)
 if v>=be:return be
 if v>a:a=v
 ms=moves(b,s)
 if not ms:return -100000
 for m in ms:
  if not m[1]:continue
  v=-qs(apply(b,m),-s,-be,-a)
  if v>=be:return be
  if v>a:a=v
 return a
def sr(b,s,d,a,be):
 N[0]+=1
 if N[0]>LIM:raise TimeoutError
 if d<=0:return qs(b,s,a,be)
 ms=moves(b,s)
 if not ms:return -100000+d
 ms.sort(key=lambda m:(-len(m[1]),-(abs(b[m[0][-1]]) if False else 0)))
 for m in ms:
  v=-sr(apply(b,m),-s,d-1,-be,-a)
  if v>=be:return be
  if v>a:a=v
 return a
def best(b,s,lim=30000):
 global LIM; LIM=lim;N[0]=0;bm=None
 for d in (2,4,6,8,10):
  N[0]=0
  try:
   ms=moves(b,s)
   if not ms:return None
   bb=-10**9;cb=None
   for m in ms:
    v=-sr(apply(b,m),-s,d-1,-10**9,10**9)
    if v>bb:bb=v;cb=m
   bm=cb
  except TimeoutError:break
 return bm
def sqname(i):
 return chr(97+(i%4)*2+i//4%2)+str(i//4+1)
def start():
 b=[0]*32
 for i in range(12):b[i]=-1
 for i in range(20,32):b[i]=1
 return b
def post(p,b):
 try:
  q=urllib.request.Request(U+p,data=json.dumps(b).encode(),headers={'content-type':'application/json'})
  with urllib.request.urlopen(q) as r:return json.load(r)
 except Exception as e:
  sys.stderr.write(p+' '+str(e)+'\n');return {'status':'done'}
MP={'.':0,'w':1,'W':2,'b':-1,'B':-2}
def parse(p):
 f=p.split();return [MP[c] for c in f[0]],-1 if f[1]=='b' else 1
if __name__=='__main__':
 U=os.environ.get('MAKEFUN_ENV_URL') or sys.exit('MAKEFUN_ENV_URL is not set')
 while 1:
  g=post('/game',{})
  if g['status']=='done':break
  while g['status']=='your_move':
   b,s=parse(g['position']);m=best(b,s)
   v=''.join(sqname(x) for x in m[0]) if m else ''
   if v not in g['legal_moves']:v=g['legal_moves'][0] if g['legal_moves'] else ''
   g=post('/move',{'game':g['game'],'move':v}) if v else post('/resign',{'game':g['game']})
  print('game',g.get('game'),g.get('outcome'),g.get('reason'),file=sys.stderr)
 print('done',g.get('wins'),g.get('draws'),g.get('losses'),file=sys.stderr)
