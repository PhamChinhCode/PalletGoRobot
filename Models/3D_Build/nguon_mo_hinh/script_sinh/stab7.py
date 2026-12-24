from masses import grp
G={g:grp(lambda n,g=g:n.startswith(g+".")) for g in("ngang","tay","tru","nang")}; G["st"]=grp(lambda n:not n.startswith(("ngang.","tay.","tru.","nang.")))
g=9.81
def cfg(e=0,z=110,x=0,load=(),q=0,nohold=True):
    P=[]
    for k,(m,c) in G.items():
        c=list(c)
        if k!="st": c[0]+=x
        if k in("tay","tru","nang"): c[1]-=e
        if k=="nang": c[2]+=z-110
        P.append((m/1000,c))
    P+=load; M=sum(p[0] for p in P); return M,[sum(p[0]*p[1][i] for p in P)/M for i in range(3)]
def r(n,M,c,yf,ht=225): print(f"{n:34s} m {M:5.2f} CoM {c[0]:6.1f} {c[1]:6.1f} {c[2]:6.1f}  phanh {g*(c[1]-yf)/c[2]:5.1f}  lui {g*(215-c[1])/c[2]:5.1f}  ngang {g*(ht-abs(c[0]))/c[2]:5.1f}")
full=[(3.6,[0,102,217.0])]
for yf in(-228,-152):
    print("yf",yf)
    r("rong, tay thut",*cfg(),yf); r("rong, cang cao",*cfg(z=297),yf); r("rong, cang cao, x75",*cfg(z=297,x=75),yf)
    r("day 12, tay thut",*cfg(load=full),yf); r("day 12, cang cao x75",*cfg(z=297,x=75,load=full),yf)
    r("tho 300g",*cfg(e=192,z=156.5,load=[(.3,[0,-419,177])]),yf); r("tho 300g, cao, x75",*cfg(e=192,z=297,x=75,load=[(.3,[75,-419,317])]),yf)
    M,c=cfg(e=192,z=156.5); r("tho rong",M,c,yf); print("   khoi luong o mui (y-459) de lat tinh: %.1f kg"%(M*(c[1]-yf)/(459+yf)))
