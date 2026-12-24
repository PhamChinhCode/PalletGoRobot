import trimesh,numpy as np,re,fcl,sys,collections
LT,LX,PART=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
def names(f):
    L=[]
    for l in open(f"sw7/{f}.txt",encoding="utf8"):
        m=re.match(r'"([^"]+)".*?x (-?[\d.]+)\.\.(-?[\d.]+), y (-?[\d.]+)\.\.(-?[\d.]+), z (-?[\d.]+)\.\.(-?[\d.]+) mm',l)
        if m: g=[float(v) for v in m.groups()[1:]]; L.append((m[1],np.array([g[0],g[2],g[4]]),np.array([g[1],g[3],g[5]])))
    return L
def load(f,pre):
    m=trimesh.load(f"sw7/{f}.stl"); m.merge_vertices(); N=names(f); out=collections.defaultdict(list)
    for c in m.split(only_watertight=False):
        lo,hi=c.bounds; best=None
        for n,a,b in N:
            if (lo>=a-.3).all() and (hi<=b+.3).all():
                v=np.prod(b-a+.1)
                if best is None or v<best[0]: best=(v,n)
        out[pre+(best[1] if best else "?")].append(c)
    return {k:trimesh.util.concatenate(v) for k,v in out.items()}
P=trimesh.load("sw7/pallet.stl")
def T(x=0,y=0,z=0,r=0):
    M=trimesh.transformations.rotation_matrix(np.radians(r),[0,0,1]); M[:3,3]=[x,y,z]; return M
S={}
for f,p in(("khung","khung."),("gam_xe","gam."),("vo_xe","vo."),("dan_dong_ngang","ngang_tinh."),("hop_dien_phai","hop_phai."),("hop_dien_trai","hop_trai.")): S.update(load(f,p))
tk=load("tang_khoang","")
for t,z in((1,119),(2,259)):
    for k,m in tk.items(): c=m.copy(); c.apply_translation([0,0,z]); S[f"tang_{t}.{k}"]=c
for sx in(1,-1):
    for y in(215,-152):
        c=trimesh.creation.cylinder(50.5,49,sections=64); c.apply_transform(trimesh.transformations.rotation_matrix(np.pi/2,[0,1,0])); c.apply_translation([sx*228.5,y,50.5]); S[f"banh_{sx}_{y}"]=c
G=dict(ngang=load("xe_ngang","ngang."),tay=load("tay_l","tay."),tru=load("tru_quay","tru."),nang=load("xe_nang","nang."))
for sg in(1,-1):
    c=trimesh.creation.box([20,158,14]); c.apply_translation([sg*83,149,79]); G["ngang"][f"ngang.VONG_DAY{sg}"]=c
print("bodies",len(S),{k:len(v) for k,v in G.items()},[k for k in list(S)+sum((list(v) for v in G.values()),[]) if '?' in k],"pallet",P.bounds.round(1).tolist())
def obj(m):
    b=fcl.BVHModel(); b.beginModel(len(m.vertices),len(m.faces)); b.addSubModel(m.vertices,m.faces); b.endModel(); return fcl.CollisionObject(b)
O={g:{k:obj(m) for k,m in d.items()} for g,d in G.items()}
OS={k:obj(m) for k,m in S.items()}; po=obj(P)
def tf(x,e,q,z):
    A=T(x); B=T(x,-96-e); C=B@T(r=q); D=C@T(z=z); return dict(ngang=A,tay=B,tru=C,nang=D)
def setT(o,M): o.setTransform(fcl.Transform(M[:3,:3],M[:3,3]))
BOLT={("ngang.VONG_DAY1","tay.ga_day"),("ngang.VONG_DAY-1","tay.ga_day_trai"),("ngang.VONG_DAY1","tay.duoi"),("ngang.VONG_DAY-1","tay.duoi"),("tay.o_xoay","tru.moay_o"),("tay.mam","tru.dai_quay"),("tay.kep_quay","tru.dai_quay")}
FLEX=("tay.dai","ngang.dai_omega")
creq=fcl.CollisionRequest(num_max_contacts=1); hits={}; near={}; MG=6.0
CB={(g,k):trimesh.bounds.corners(m.bounds) for g in G for k,m in G[g].items()}; CP=trimesh.bounds.corners(P.bounds)
SB={k:(m.bounds[0],m.bounds[1]) for k,m in S.items()}
def test(tag,cfg,carry,stat):
    M=tf(*cfg); mv=[]
    for g in O:
        for k,o in O[g].items():
            if k in FLEX: continue
            setT(o,M[g]); c=CB[g,k]@M[g][:3,:3].T+M[g][:3,3]; mv.append((k,o,g,(c.min(0),c.max(0))))
    if carry:
        X=M["nang"]@T(y=-131,z=-19.4)
        if cfg[2]==180 and cfg[1]<28: # belts hold it once it is down
            rest=119.4 if cfg[3]<211 else 259.4; X[2,3]=max(X[2,3],rest)
        setT(po,X); c=CP@X[:3,:3].T+X[:3,3]; mv.append(("PALLET",po,"nang",(c.min(0),c.max(0))))
    st=[(k,o,SB[k]) for k,o in OS.items() if k not in FLEX]+stat
    def chk(k1,o1,b1,k2,o2,b2):
        if (b1[0]>b2[1]+MG).any() or (b2[0]>b1[1]+MG).any() or (k1,k2) in BOLT: return
        d=fcl.distance(o1,o2,fcl.DistanceRequest(),fcl.DistanceResult()); K=(k1,k2); r=tuple(round(float(v),1) for v in cfg)
        if d<=0: hits.setdefault(K,[]).append((tag,r))
        elif K not in near or d<near[K][0]: near[K]=(d,tag,r)
    for k,o,g,b in mv:
        for k2,o2,b2 in st: chk(k,o,b,k2,o2,b2)
    for i in range(len(mv)):
        for j in range(i+1,len(mv)):
            if mv[i][2]!=mv[j][2]: chk(mv[i][0],mv[i][1],mv[i][3],mv[j][0],mv[j][1],mv[j][3])
def mkstat(skip):
    r=[]
    for t,z in((1,119.4),(2,259.4)):
        for x in(-55,55):
            for y in(8,102,196):
                if (t,x) in skip and y==8: continue
                o=obj(P); M=T(x,y,z); setT(o,M); r.append((f"hang_t{t}_x{x}_y{y}",o,(P.bounds[0]+[x,y,z],P.bounds[1]+[x,y,z])))
    return r

STEP=np.array([2.0,2.0,1.0,2.0]); n=0
def run(name,Q,stat):
    global n
    for i in range(1,len(Q)):
        a,b=np.array(Q[i-1][0],float),np.array(Q[i][0],float); k=max(1,int(np.ceil(np.max(np.abs(b-a)/STEP))))
        for j in range(k+1): test(f"{name}#{i}",a+(b-a)*j/k,Q[i-1][1],stat(i) if callable(stat) else stat); n+=1
t,x=LT,LX; hi=(156.5,296.5)[t-1]; lo=hi-25; full=mkstat(()); op=mkstat({(t,x)}); RZ=156.5
R=((0,0,0,110),0); S0=27; W=140
if PART=="cat":   # san -> khoang
    run("cat",[R,((0,100,0,110),0),((0,100,0,13),0),((0,192,0,13),1),((0,192,0,hi),1),((0,192,180,hi),1),((x,192,180,hi),1),((x,S0,180,hi),1),((x,S0,180,lo),0),((x,W,180,lo),0),((x,W,180,hi),0),((0,W,180,hi),0),((0,W,0,hi),0),((0,W,0,110),0),R],lambda i: op if i<=8 else full)
if PART=="lay":   # khoang -> san / ke
    run("lay",[R,((0,W,0,110),0),((0,W,0,RZ),0),((0,W,180,RZ),0),((x,W,180,lo if t==2 else RZ),0),((x,W,180,lo),0),((x,S0,180,lo),1),((x,S0,180,hi),1),((x,192,180,hi),1),((0,192,180,hi),1),((0,192,0,hi),1),((0,192,0,13),0),((0,100,0,13),0),((0,100,0,110),0),R],lambda i: full if i<=6 else op)
if PART=="ke":
    for zs in((38,158) if t==1 else (258,283)):
        run(f"ke{zs}",[R,((0,100,0,110),0),((0,100,0,zs),0),((0,192,0,zs),0),((0,192,0,zs+14),1),((0,100,0,zs+14),1),((0,100,0,hi),1),((0,132,0,hi),1),((0,132,180,hi),1),((x,132,180,hi),1),((x,S0,180,hi),1)],op)
if PART=="xoay":
    if t==1:
        for e in(132,160,192): run(f"xoay{e}",[((0,e,0,156.5),1),((0,e,180,156.5),1)],op)
        for e in(122,): run(f"xoayrong{e}",[((0,e,0,156.5),0),((0,e,180,156.5),0)],full)
        run("ngang0",[((-75,0,0,110),0),((75,0,0,110),0)],full); run("cho",[((0,0,0,40),1),((0,0,0,156.5),1),((0,192,0,156.5),1)],full)
        run("ngang_san",[((-75,100,0,13),0),((75,100,0,13),0),((75,192,0,13),0),((-75,192,0,13),0)],full)
    else:
        run("ngang_san_co",[((-75,192,0,13),1),((75,192,0,13),1),((75,100,0,27),1),((-75,100,0,27),1)],op)
        run("z",[((0,0,0,65),0),((0,0,0,297),0)],full); run("z2",[((0,192,180,100),0),((0,192,180,297),0)],full); run("z3",[((0,192,0,10),0),((0,192,0,297),0)],full)
        run("ngang180",[((-75,122,180,131.5),0),((75,122,180,131.5),0),((75,122,180,297),0),((-75,122,180,297),0)],full)
print("LANE",t,x,PART,"positions",n,"HITS",len(hits))
for k,v in sorted(hits.items(),key=lambda t:-len(t[1])): print(" ",len(v),k,v[0],v[-1])
print("NEAREST")
for k,v in sorted(near.items(),key=lambda t:t[1][0])[:40]: print("  %.2f"%v[0],k,v[1:])
