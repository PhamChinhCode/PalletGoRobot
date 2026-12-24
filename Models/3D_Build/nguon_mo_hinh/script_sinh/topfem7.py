# khung 3D dan hoi: co / khong co thanh noc. mm, N
import numpy as np,sys,itertools
AL=(69000,26000); AREA,I,J=160,7000,800   # 2020 ranh 6
def run(load,kr,rows=(-30,260),fix=None,ma=True):
    N={};B=[];spr=[];X=180
    def nd(*p): N.setdefault(p,len(N)); return N[p]
    def beam(a,b,E=AL[0],G=AL[1],A=AREA,Iy=I,Iz=I,Jt=J,tag=""): B.append((nd(*a),nd(*b),E,G,A,Iy,Iz,Jt,tag,a,b))
    def joint(a,b,k=kr): spr.append((nd(*a),nd(*b),k))
    for s in(1,-1):
        ys=[-190,-152,-130,-115,-30,54,70,215,260]
        for a,b in zip(ys,ys[1:]): beam((s*X,a,75,0),(s*X,b,75,0),tag="doc_day")
        # ma hong 5x65 ghep voi thanh doc
        m=[-130,-115,-30,54,70]
        if ma:
            for a,b in zip(m,m[1:]): beam((s*X,a,53,6),(s*X,b,53,6),A=5*45,Iy=65*125/12,Iz=5*50**3/12,Jt=1500,tag="ma")
            for y in m[1:-1]: joint((s*X,y,53,6),(s*X,y,75,0),kr*3)
        for y in rows:
            zs=[75,107,247,333]
            for a,b in zip(zs,zs[1:]): beam((s*X,y,a,1),(s*X,y,b,1),tag="cot")
            joint((s*X,y,75,0),(s*X,y,75,1))
        for z1,z2 in((107,333),(333,107)): beam((s*X,-30,z1,1),(s*X,260,z2,1),A=40,Iy=1,Iz=1,Jt=1,tag="hong")
        q=dict(E=4000,G=1500,A=360,Iy=9000,Iz=14000,Jt=9000,tag="nep"); m=[-30,0,80,160,260]
        for a,b in zip(m,m[1:]): beam((s*X,a,333,3),(s*X,b,333,3),**q)
        for y in rows: joint((s*X,y,333,3),(s*X,y,333,1),kr*.2)
    for y,z in((260,75),(-30,107),(260,107),(-30,247),(260,247)):
        beam((-X,y,z,4),(X,y,z,4),tag="ngang")
        for s in(1,-1): joint((s*X,y,z,4),(s*X,y,z,0 if z==75 else 1),kr*2)
    for y in(-115,54):
        xs=[-X,-60,60,X]
        for a,b in zip(xs,xs[1:]): beam((a,y,30,7),(b,y,30,7),tag="dam_ray")
        for s in(1,-1): joint((s*X,y,30,7),(s*X,y,53,6),kr)
    FX=fix
    n=len(N); KK=np.zeros((6*n,6*n)); F=np.zeros(6*n); P=[None]*n
    for k,i in N.items(): P[i]=np.array(k[:3],float)
    el=[]
    for a,b,E,G,A,Iy,Iz,Jt,tag,_,_ in B:
        d=P[b]-P[a];L=np.linalg.norm(d);x=d/L; up=np.array([0,0,1.]) if abs(x[2])<.9 else np.array([1.,0,0]); y=np.cross(up,x);y/=np.linalg.norm(y);z=np.cross(x,y)
        k=np.zeros((12,12))
        def ad(i,j,v): k[i,j]+=v; 
        for (i,j,v) in((0,6,E*A/L),(3,9,G*Jt/L)): k[i,i]+=v;k[j,j]+=v;k[i,j]-=v;k[j,i]-=v
        for (u,r,u2,r2,II,s) in((1,5,7,11,Iz,1),(2,4,8,10,Iy,-1)):
            c=E*II/L**3; m=c*np.array([[12,6*L*s,-12,6*L*s],[6*L*s,4*L*L,-6*L*s,2*L*L],[-12,-6*L*s,12,-6*L*s],[6*L*s,2*L*L,-6*L*s,4*L*L]])
            ix=[u,r,u2,r2]; k[np.ix_(ix,ix)]+=m
        R=np.kron(np.eye(4),np.array([x,y,z])); ids=list(range(6*a,6*a+6))+list(range(6*b,6*b+6))
        KK[np.ix_(ids,ids)]+=R.T@k@R; el.append((ids,R,k,tag,A,Iy,Iz))
    for a,b,k in spr:
        for d in range(6):
            v=1e5 if d<3 else k*1000
            KK[6*a+d,6*a+d]+=v;KK[6*b+d,6*b+d]+=v;KK[6*a+d,6*b+d]-=v;KK[6*b+d,6*a+d]-=v
    def f(p,v): 
        i=N[p]; F[6*i:6*i+3]+=v
    load(f,X)
    if FX is None: FX=[((s*X,y,75,0),(2,)+((0,1) if y>0 else ())) for s in(1,-1) for y in(-152,215)]
    fix=[6*N[p]+d for p,ds in FX for d in ds]
    fr=[i for i in range(6*n) if i not in set(fix)]
    KK+=np.eye(6*n)*1e-3
    U=np.zeros(6*n); U[fr]=np.linalg.solve(KK[np.ix_(fr,fr)],F[fr])
    out={}
    for ids,R,k,tag,A,Iy,Iz in el:
        q=k@(R@U[ids]); 
        if tag in("hong",): s=abs(q[0])/A
        else:
            c=10 if tag!="giang" else 12
            if tag=="giang": s=max(abs(q[0])/A+abs(q[r])/Iy*12+abs(q[r2])/Iz*2 for r,r2 in((4,5),(10,11)))
            elif tag=="nep": s=max(abs(q[0])/A+abs(q[r])/Iy*8+abs(q[r2])/Iz*10 for r,r2 in((4,5),(10,11)))
            else: s=max(abs(q[0])/A+(abs(q[r])+abs(q[r2]))/I*10 for r,r2 in((4,5),(10,11)))
        out[tag]=max(out.get(tag,0),s)
    m=max((np.linalg.norm(U[6*i:6*i+3]),k) for k,i in N.items()); mj=max(np.linalg.norm(U[6*a+3:6*a+6]-U[6*b+3:6*b+6])*k*1000 for a,b,k in spr)
    return m,out,mj/1000
g=9.81
W=16.0
def st(f,X):
    for s in(1,-1):
        for y in(-30,260): f((s*X,y,247,1),(0,0,-(1.8+2.2)*g/4))
def arm(F=(0,0,-60),y=-115,M=None):
    def L(f,X):
        # cum tay 4.5 kg + pallet, tay thò het: luc 4 con truot MGN12
        st(f,X)
        for x in(-60,60): f((x,-115,30,7),(0,0,-(65+0)/2*1.5)); f((x,54,30,7),(0,0,(20)/2*1.5))
    return L
def knock(d):
    def L(f,X):
        for s in(1,-1):
            for y in(-30,260):
                f((s*X,y,247,1),np.array(d)*1.5*g*(4.0+1.6)/4); f((s*X,y,333,1),np.array(d)*1.5*g*.6/4)
        for x in(-60,60): f((x,-115,30,7),np.array(d)*1.5*g*4.5/2)
    return L
def estop(f,X): f((X,260,333,1),(0,0,-100))
def lift(f,X):
    for s in(1,-1):
        for y in(-152,-30,215,260): f((s*X,y,75,0),(0,0,-W*g*1.5/8))
        for x in(-60,60): pass
def pull(p,d):
    def L(f,X): f(p,np.array(d)*50.)
    return L
def three(f,X):
    st(f,X)
    for s in(1,-1):
        for y in(-152,215): f((s*X,y,75,0),(0,0,-1.5*g))
    for x in(-60,60): f((x,-115,30,7),(0,0,-4.5*g/2)); 
X=180
lf=[((s*X,y,333,3),(0,1,2)) for s in(1,-1) for y in(0,160)]
f3=[((180,215,75,0),(0,1,2)),((-180,215,75,0),(1,2)),((-180,-152,75,0),(2,)),((180,-152,75,0),(2,))]
f3b=[((180,215,75,0),(0,1,2)),((-180,215,75,0),(2,)),((-180,-152,75,0),(2,)),((180,-152,75,0),(1,))]
def armx(f,X):
    st(f,X)
    f((60,-115,30,7),(75*0+0,0,-103*1.5*.95)); f((-60,-115,30,7),(0,0,-103*1.5*.05)); f((60,54,30,7),(0,0,52*1.5*.95)); f((-60,54,30,7),(0,0,52*1.5*.05))
C=[("a2 tay thò, lệch x75, x1.5",armx,None),("a trong luong + tay thò x1.5",arm(),None),("b 1.5g ngang x",knock((1,0,0)),None),("b 1.5g doc y",knock((0,1,0)),None),("c an E-stop 100N",estop,None),("d nang 17kg x1.5",lift,lf),
("e keo 50N x mut thanh doc truoc",pull((X,-190,75,0),(1,0,0)),None),("e keo 50N z mut truoc",pull((X,-190,75,0),(0,0,1)),None),("e keo 50N y mut truoc",pull((X,-190,75,0),(0,1,0)),None),("e keo 50N x dinh cot giua",pull((X,-30,333,1),(1,0,0)),None),("e keo 50N y dinh cot giua",pull((X,-30,333,1),(0,1,0)),None),("f mot banh truoc hut dat",three,f3b)]
if __name__=="__main__":
  for kr in(300,1000):
    print("== khop",kr)
    for n,l,fx in C:
        for name,ma in(("co ma hong dai",True),):
            m,o,mj=run(l,kr,fix=fx,ma=ma)
            print(f"{n:34s}{m[0]:6.2f} mm {m[1][:3]}",{k:round(float(v),1) for k,v in o.items() if v>.5}, "khop %.1f"%mj)
