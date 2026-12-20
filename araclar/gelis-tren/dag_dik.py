import numpy as np
from PIL import Image
g=np.asarray(Image.open('tren/h/dag_d.png').convert('RGB')).astype(np.float32); A=g[:,:2048]; B=A[:,::-1]; H=A.shape[0]
def kucuk(x): return np.asarray(Image.fromarray(x.clip(0,255).astype('uint8')).resize((512,H//4),Image.BOX)).astype(np.float32)
a,b=kucuk(A),kucuk(B); h=a.shape[0]; W=40
def esle(L,R,xl,xr):
    best=(1e9,)
    for i in xl:
        P=L[40:h-40,i:i+W]
        for j in xr:
            if abs(j-(512-W-i))<130: continue
            for d in range(-36,37,3):
                Q=R[40+d:h-40+d,j:j+W]; e=((P-Q)**2).mean()
                if e<best[0]: best=(e,i,j,d)
    return best
m1=esle(a,b,range(330,472,4),range(0,330,4)); m2=esle(b,a,range(max(m1[2]+180,330),470,4),range(0,200,4)); print(m1,m2)
def kay(X,d): return np.roll(X,-d,0) if d==0 else np.concatenate([X[d:],np.repeat(X[-1:],d,0)]) if d>0 else np.concatenate([np.repeat(X[:1],-d,0),X[:d]])
def dikis(P,Q):   # iki şeridin farkının en az olduğu yol, çevresi yumuşak
    e=((P-Q)**2).sum(2); C=e.copy(); n=e.shape[1]
    for y in range(1,len(C)):
        p=np.pad(C[y-1],1,constant_values=1e18); C[y]+=np.minimum(np.minimum(p[:-2],p[1:-1]),p[2:])
    yol=np.zeros(len(C),int); yol[-1]=C[-1].argmin()
    for y in range(len(C)-2,-1,-1): k=yol[y+1]; s=max(0,k-1); yol[y]=s+C[y,s:k+2].argmin()
    x=np.arange(n)[None]; w=np.clip((x-yol[:,None])/14+.5,0,1)[...,None]; return P*(1-w)+Q*w
w=W*4; i,j,d=m1[1]*4,m1[2]*4,m1[3]*4; B2=kay(B,d)
orta=dikis(A[:,i:i+w],B2[:,j:j+w]); P=np.concatenate([A[:,:i],orta,B2[:,j+w:]],1); n=P.shape[1]
# gök: her sütunda sırtın üstü, tek satır geçişiyle boyanır
mavi=(P[...,2]>P[...,0]+18)&(P[...,2]>95)
sr=np.array([np.argmax(~mavi[:,x][150:])+150 for x in range(n)]); from scipy.ndimage import median_filter,gaussian_filter1d; sr=np.minimum(sr,median_filter(sr,9))
t=np.arange(H); G=np.array([np.median(P[y][sr>y+6],0) if (sr>y+6).sum()>60 else [np.nan]*3 for y in range(H)]); son=np.where(~np.isnan(G[:,0]))[0][-1]; G[son+1:]=G[son]; G=gaussian_filter1d(G,12,axis=0)
m=np.clip((sr[None]-5-t[:,None])/8,0,1)[...,None]; P=P*(1-m)+G[:,None]*m+m*np.random.default_rng(1).normal(0,1.1,(H,n,1))
Q=np.concatenate([P,P[:,::-1]],1); im=Image.fromarray(Q.clip(0,255).astype('uint8')); im.resize((4096,round(H*4096/(2*n))),Image.LANCZOS).save('tren/h/dagp_d.png'); Image.fromarray(P.clip(0,255).astype('uint8')).resize((1600,int(1600*H/n))).save('tren/_dag.jpg'); print('genislik',n,'oran',H/n)
