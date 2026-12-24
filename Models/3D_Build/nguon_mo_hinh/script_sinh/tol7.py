exec(open("sw7head.py",encoding="utf8").read())
t,x=LT,LX; hi=(156.5,296.5)[t-1]; lo=hi-25; full=mkstat(()); op=mkstat({(t,x)}); JOB=PART
def ok(cfgs,c,stat):
    hits.clear()
    for q in cfgs: test("w",q,c,stat)
    return not hits
def win(name,vals,mk,c,stat):
    good=[];bad=[]
    for v in vals:
        if ok(mk(v),c,stat): good.append(v)
        else: bad.append((v,[(k,h[0][1]) for k,h in list(hits.items())[:2]]))
    print(name,"LANE",t,x,"CLEAR",[round(float(g),2) for g in good]); [print("    xx",round(float(v),2),h) for v,h in bad]; sys.stdout.flush()
Q=range(0,181,4)
o=obj(P); M=T(0,-419,.5); setT(o,M); fl=[("floor",o,(P.bounds[0]+[0,-419,.5],P.bounds[1]+[0,-419,.5]))]
if JOB=="vao": win("cat co pallet",[-3,-2,-1.5,-1,0,1,1.5,2,3],lambda d:[(x,e,180,hi+d) for e in range(27,193,4)],1,op)
if JOB=="ra": win("rut khong tai",[-4,-3,-2,-1,0,1,2,3],lambda d:[(x,e,180,lo+d) for e in range(27,142,5)],0,full)
if JOB=="san": win("vao pallet tren san",[-6,-5,-4,-3,-2,-1,0,1,2,3,4,5,6],lambda d:[(0,e,0,13+d) for e in range(100,193,5)],0,full+fl)
if JOB=="xoaye":
    win("xoay co pallet z156.5, e min",range(116,140,2),lambda e:[(0,e,q,156.5) for q in Q],1,op); win("xoay rong z156.5, e min",range(100,126,2),lambda e:[(0,e,q,156.5) for q in Q],0,full)
if JOB=="xoayz1": win("xoay co pallet e132, z min",[130,140,145,150,154,200,297],lambda z:[(0,132,q,z) for q in Q],1,op)
if JOB=="xoayz2": win("xoay co pallet e192, z min",[60,80,100,120,140,150],lambda z:[(0,192,q,z) for q in Q],1,op)
if JOB=="xoayz3": win("xoay rong e192, z min",[60,75,85,95,110,130],lambda z:[(0,192,q,z) for q in Q],0,full); win("xoay rong e132, z min",[85,95,110,130,145],lambda z:[(0,132,q,z) for q in Q],0,full)
if JOB=="thap": win("cang thap quay truoc, e min",range(80,108,3),lambda e:[(0,e,0,z) for z in range(10,66,5)],0,full); win("thap co pallet",range(80,108,3),lambda e:[(0,e,0,z) for z in range(27,66,5)],1,op)
if JOB=="ngang":
    win("chay ngang q180 rong, e min",range(110,142,4),lambda e:[(xx,e,180,z) for xx in (-75,-65,-60,-50,-30,-10,10,30,50,60,65,75) for z in (131.5,156.5,271.5,296.5)],0,full)
    win("chay ngang q180 co pallet, e min",range(118,146,4),lambda e:[(xx,e,180,z) for xx in (-75,-65,-60,-50,-30,-10,10,30,50,60,65,75) for z in (156.5,296.5)],1,op)
if JOB=="z0": win("q0 thut het, z",[45,55,65,80,95,110,200,290,297],lambda z:[(xx,e,0,z) for xx in (-75,-40,0,40,75) for e in range(0,101,10)],0,full); win("q0 e0 co pallet, z",[30,40,65,110,156.5,200,297],lambda z:[(xx,e,0,z) for xx in(-75,-40,0,40,75) for e in range(0,101,10)],1,op)

if JOB=="q0z":
    for z in(11,15,20,30,45,60): win(f"q0 rong z{z}, e",[0,10,20,40,80,192],lambda e:[(xx,e,0,z) for xx in(-75,-50,-25,0,25,50,75)],0,full)
if JOB=="q0zp":
    for z in(27,35,45,60,110): win(f"q0 co pallet z{z}, e",[0,20,40,60,80,100,192],lambda e:[(xx,e,0,z) for xx in(-75,-50,-25,0,25,50,75)],1,op)
if JOB=="san75": win("lay san moi x",[-75,-55,-25,0,25,55,75],lambda xx:[(xx,e,0,z) for e in range(80,193,8) for z in(13,20,27)],0,full); win("lay san moi x, co pallet",[-75,-55,-25,0,25,55,75],lambda xx:[(xx,e,0,z) for e in range(80,193,8) for z in(27,35,45)],1,op)
