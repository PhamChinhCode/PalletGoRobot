import json,re
F="2.126"
def sv(n,d): json.dump(d,open(f"project/{n}.test.txt","w",encoding="utf8"),ensure_ascii=False,indent=1)
def t(n,title,body,dep,cl,fo,tg,mx,down=(0,0,-1),sec=None):
    d=dict(title=title,format=F,target=tg,maxDeflection_mm=mx,body=body,dependsOn=dep,down=list(down),clamps=cl,forces=fo)
    if sec is not None: d["seconds"]=sec
    sv(n,d)
def c(n,p,**b): return dict(name=n,faces=[p],between=b) if b else dict(name=n,faces=[p])
g=9.81
NG=["nang.tam","nang.la","tru.tru","tru.dc_nang"]
# --- la cang: tay de 2 kg o mui; dam vao pallet 3 kg
t("la_cang","Lá càng, đè 2 kg","nang.la[0]",["nang.tam"],[c("Tấm xe nâng",[0,-55,53],z=[38,68])],[dict(name="Tay đè mũi",spot=[0,-161,2.5],newtons=[0,0,-19.62])],2,1.5)
t("la_cang_2","Lá càng, đẩy ngang","nang.la[0]",["nang.tam"],[c("Tấm xe nâng",[0,-55,53],z=[38,68])],[dict(name="Đâm vào pallet",faces=[[0,-171,0]],newtons=[0,40,0])],2,2)
# --- tam xe nang
t("tam_xe_nang","Tấm xe nâng","nang.tam",["nang.la","nang.truot_z"],[c("Con trượt",[0,-49,111],x=[-13.5,13.5],z=[92,133])],
  [dict(name="Lá càng, đè 2 kg",spot=[-19.5,-55,53],newtons=[0,0,-1])],2,0.5)
d=json.load(open("project/tam_xe_nang.test.txt",encoding="utf8"))
# mo men 2 kg x (161-52) mm chia cho hai vit moi la: luc keo/an tai z 45 va 61, tay don 16 mm
M=19.62*109; q=M/2/16
d["forces"]=[dict(name=f"Vít {a} {b}",faces=[[x,-52,z]],newtons=[0,round(s*q,1),-4.9],supports=False) for a,x in(("trái",-19.5),("phải",19.5)) for b,z,s in(("dưới",45,1),("trên",61,-1))]
sv("tam_xe_nang",d)
# --- ke dai oc: vit me ket 250 N
t("ke_dai_oc","Ke đai ốc, vít kẹt","nang.ke_dai_oc",["nang.tam","nang.dai_oc","tru.dc_nang"],[c("Vít dưới",[20,-49,117],x=[28,38],z=[109,119]),c("Vít trên",[20,-49,117],x=[28,38],z=[123,133])],[dict(name="Đai ốc bị ghì",faces=[[26,-18.5,109]],newtons=[0,0,-250])],2,1)
# --- de tru: luc tai mui + trong luong, truyen qua chan tru
W=(1.23+.56)*g+19.62; 
t("tam_de_tru","Tấm đế trụ, đè 2 kg","tru.de",NG+["tru.moay_o","tru.dc_quay"],[c("Mặt moay ơ",[-12,14,0],x=[-20,20],y=[-20,20])],[dict(name="Trụ, càng, tay đè",faces=[[-8,-34,6]],through=[0,-110,6],newtons=[0,0,-round(W,1)])],2,0.5)
d=json.load(open("project/tam_de_tru.test.txt",encoding="utf8")); 
d["forces"]=[dict(name="Vít chân trụ",faces=[[0,-26,5],[-20,-26,5],[0,-6,5]],through=[0,-110,6],newtons=[0,0,-round(W,1)],supports=False)]; sv("tam_de_tru",d)
# --- tam mui tay
t("tam_mui_tay","Tấm mũi tay, đè 2 kg","tay.mui",NG+["tru.moay_o","tay.nhom","tru.dc_quay"],[c("Nhôm phải",[46,20,6],x=[38,53]),c("Nhôm trái",[-46,20,6],x=[-53,-38])],[dict(name="Ổ xoay",faces=[[28.5*0.5,28.5*.8660,3],[-28.5*0.5,28.5*.8660,3],[28.5*0.5,-28.5*.8660,3],[-28.5*0.5,-28.5*.8660,3],[28.5,0,3],[-28.5,0,3]],through=[0,-110,6],newtons=[0,0,-round(W,1)])],2,0.5)
# --- nhom tay: nua tai, ngam o cap con truot
Ptip=19.62; R=[]  # mo men ve con truot truoc (y the gioi -118)
t("nhom_tay","Nhôm tay thò hết","tay.nhom[0]",NG+["tay.mui","tay.o_xoay"],[dict(name="Con trượt trước",faces=[[10,6,216],[10,-6,216]],between=dict(z=[196,236]))],[dict(name="Nửa tải ở mũi",spot=[6,10,20],newtons=[0,round(W/2,1),0],torque_Nmm=[round(-W/2*83),0,0],supports=False)],2,1,down=(0,1,0))
# --- ke ray: luc con truot
Mx=19.62*(459-118)+(1.23+.56)*g*(320-118)+.90*g*75
V=19.62+(1.23+.56+1.35)*g
fr=(Mx/140+V/2)/2; re_=(Mx/140-V/2)/2   # moi con truot: truoc an xuong, sau keo len
assert True; print("M",Mx,"front",fr,"rear",re_)
t("ke_ray","Ke đỡ tay, thò hết","ngang.ke_ray",NG+["tay.nhom"],[c(f"Vít {i+1}",[78,-115,0],x=[75,85],y=[y-5,y+5]) for i,y in enumerate((-123,-72,-16,32))],[dict(name="Con trượt trước",spot=[66,-118,18],newtons=[0,0,-1]),dict(name="Con trượt sau",spot=[66,22,18],newtons=[0,0,1])],2,0.5)
d=json.load(open("project/ke_ray.test.txt",encoding="utf8"))
d["forces"]=[dict(name="Con trượt trước",faces=[[68.5,y,z] for y in(-126,-110) for z in(10.5,25.5)],newtons=[0,0,-round(fr,1)]),dict(name="Con trượt sau",faces=[[68.5,y,z] for y in(14,30) for z in(10.5,25.5)],newtons=[0,0,round(re_,1)])]; sv("ke_ray",d)
# --- tam xe ngang
t("tam_xe_ngang","Tấm xe ngang, tay thò","ngang.tam",NG+["tay.nhom","ngang.con_truot"],[c(n,[x,y+0,0],x=[x-22,x+22],y=[y-13,y+13]) for n,x,y in(("Trước trái",-48,-115),("Trước phải",48,-115),("Sau trái",-48,54),("Sau phải",48,54))],
 [dict(name="Ke đỡ tay, phía trước",faces=[[s*80,-123,3] for s in(1,-1)]+[[s*80,-72,3] for s in(1,-1)],newtons=[0,0,-round(2*fr,1)]),dict(name="Ke đỡ tay, phía sau",faces=[[s*80,-16,3] for s in(1,-1)]+[[s*80,32,3] for s in(1,-1)],newtons=[0,0,round(2*re_,1)])],2,0.5)
# --- ma treo: dau dam ray truoc, xe ngang het hanh trinh 75 ve mot ben
Lb=2*fr*(165+75)/330; print("dau dam truoc",Lb); Lb=max(100,round(Lb*1.0,0))
t("ma_treo","Má hông đỡ tay","ngang_tinh.ma_treo[0]",NG+["tay.nhom","ngang.tam"],[c(f"Vít {i+1}",[5,-105,80],y=[y-5,y+5],z=[70,80]) for i,y in enumerate((-120,-90,-55,0,55))],[dict(name="Đầu dầm ray trước",faces=[[2.5,-115,30]],newtons=[0,0,-Lb]),dict(name="Xe quẹt ngang",faces=[[2.5,54,30]],newtons=[50,0,0]),dict(name="Đai kéo gá puly",faces=[[2.5,-77.5,42],[2.5,-41.5,42]],newtons=[-80,0,0])],2,0.5)
# --- vom
t("gia_vom","Giá vòm, tay kéo 5 kg","vo.gia_vom",["khung.doc_day","vo.vom"],[c("Vít trước",[180,0,85],x=[174,186],y=[-24,-12]),c("Vít sau",[180,0,85],x=[174,186],y=[12,24])],[dict(name="Tay kéo vòm",faces=[[191,-16,117.5],[191,16,117.5]],newtons=[50,0,0])],1.5,3)
# --- nhua
t("cu_chan_pallet","Cữ chặn, đẩy 4 kg","nang.cu_chan",["nang.tam","ngang.dc_tay"],[c("Chân giữa",[0,-55,32]),c("Chân trái",[-33.5,-55,32]),c("Chân phải",[33.5,-55,32])],[dict(name="Pallet bị kẹt",spot=[25,-85,40],newtons=[0,40,0])],3,1,sec=0)
t("u_chan_tay","Ụ chặn, tay đâm 10 kg","ngang.u_chan",["tay.mui","tay.duoi","ngang.tam"],[c("Vít trước",[29,22,0],y=[4,14]),c("Vít sau",[29,22,0],y=[31,41])],[dict(name="Tay chạm cuối",faces=[[29,.5,8]],newtons=[0,100,0])],3,0.5,sec=0)
t("ga_puly_x","Gá puly, căng đai 80 N","ngang_tinh.ga_puly",["ngang_tinh.dc","ngang_tinh.dai"],[c("Vít sau",[157,-37,35],y=[-47,-36],z=[36,48]),c("Vít trước",[157,-82,35],y=[-83,-72],z=[36,48])],[dict(name="Đai kéo chốt",faces=[[143.5,-50.8,42],[143.5,-68.2,42]],newtons=[-80,0,0])],3,1,sec=0)
t("ga_dong_co_x","Gá động cơ ngang, đai 80 N","ngang_tinh.ga_dc",["ngang_tinh.dc","ngang_tinh.dai"],[c("Vít M5 sau",[-194,-20,60],y=[-13,-3],z=[70,80]),c("Vít M5 trước",[-194,-20,60],y=[-39,-29],z=[70,80])],[dict(name="Đai kéo trục",faces=[[x,-50,42+z+1.7] for x in(-234.5,-203.5) for z in(-15.5,15.5)],through=[-218,-59.5,42],newtons=[80,0,0],supports=False)],2,1)
t("tam_de_tru_2","Đế trụ, đai quay 80 N","tru.de",["tru.dc_quay","tru.dai_quay","tru.moay_o"],[c("Mặt moay ơ",[-12,14,0],x=[-20,20],y=[-20,20])],[dict(name="Đai kéo động cơ quay",faces=[[-53.5+a+.75,26.5+b+1.52,3] for a in(-15.5,15.5) for b in(-15.5,15.5)],through=[-53.5,26.5,-4],newtons=[71.7,-35.5,0],supports=False)],2,0.3)
t("moay_o","Vấu chặn xoay, 120 N","tru.moay_o",["tru.dc_quay","tay.mam"],[c("Mặt trên",[17.5,8,17])],[dict(name="Vấu chạm cuối hốc",faces=[[24,4,2.6]],newtons=[0,-120,0])],2,0.2)
# --- giu nguyen: doi lai phu thuoc
for n in("ga_dong_co_banh","goi_o_bi_banh"):
    s=open(f"parked/{n}.test.txt",encoding="utf8").read(); d=json.loads(s); 
    d["dependsOn"]=[x.replace("khung.cot[4]","khung.cot[2]").replace("khung.cot[5]","khung.cot[3]") for x in d["dependsOn"]]; sv(n,d)
def h(p,N): return dict(name="Tay nhấc",spot=p,newtons=N)
def cc(n,p,x,y): return dict(name=n,faces=[p],between=dict(x=x,y=y))
P=(4,-30,18)
t("nep_noc_sau","Nẹp nóc, bị nhấc","khung.nep_sau_trai",["khung.cot[2]","khung.cot[3]"],[cc("Vít sau",[6,260,18],[-10,10],[250,270]),cc("Vít giữa",[6,-30,18],[-10,10],[-40,-20])],[h([-9.5,y,0],[0,0,51.5]) for y in(90,120,150)],3,3,sec=0)
t("nep_noc_sau_phai","Đế nút dừng, ấn 100 N","khung.nep_sau",["khung.cot[1]","gam.dung_khan"],[cc("Đỉnh cột",[7,260,0],[-10,10],[250,270])],[dict(name="Tay ấn nút",spot=[-10,248,18],newtons=[-30,0,-100])],3,1,sec=0)
t("nep_noc_sau_phai_2","Nẹp có nút, bị nhấc","khung.nep_sau",["khung.cot[0]","khung.cot[1]"],[dict(name="Vít sau",faces=[[7,260,13]]),cc("Vít giữa",[6,-30,18],[-10,10],[-40,-20])],[h([-9.5,y,0],[0,0,51.5]) for y in(90,120,150)],3,3,sec=0)

# --- job pin hai ben + dong co bang tai (gen8)
sys_g=3*9.81
def vit6(k): return [c(f"Vít {'trước' if k*x<0 else 'sau'} {i+1}",[x,z+4,46],y=[z-6,z+6],z=[52,64]) for x in(-135,135) for i,z in enumerate((140,210,290))]
def khay(n,title,body,uc,cot,oth,k):
    F=[[uc+i*36,v,2] for i in(-1,1) for v in(136,184)]
    q=.745*sys_g   # pin + hoc, 3 g
    t(n,title,body,oth+cot,vit6(k),[dict(name="Pin và hộc, 3 g xuống",faces=[[uc+18,150,2]],newtons=[0,-round(q,1),0],spots=None)],2,3)
    d=json.load(open(f"project/{n}.test.txt",encoding="utf8"))
    m=q*28/48/2   # mo men do pin nam xa vach 28 mm: hang vit tren keo ra, hang duoi ep vao
    d["forces"]=[dict(name=f"Vít hộc {a}{i}",spot=[uc+x,v,2],newtons=[0,-round(q/4,1),round(s*m,1)],supports=False) for a,v,s in(("dưới ",136,-1),("trên ",184,1)) for i,x in((1,-36),(2,36))]+[dict(name="Tay tì 5 kg",spot=[0 if k>0 else 20,240,2],newtons=[0,0,-49])]
    d["down"]=[0,-1,0]; sv(n,d)
khay("khay_mach_trai","Khay trái, pin nảy 3 g","hop_trai.de",-22.5,["khung.cot[2]","khung.cot[3]"],["hop_trai.pin","hop_trai.jetson","hop_trai.nguon_jetson"],-1)
khay("khay_mach_phai","Khay phải, pin nảy 3 g","hop_phai.de",-80,["khung.cot[0]","khung.cot[1]"],["hop_phai.pin","hop_phai.mach_nguon"],1)
vh=[c(f"Vít {i+1}",[4,y+7,z],y=[y-7,y+7],z=[z-7,z+7]) for i,(y,z) in enumerate(((-36,18),(36,18),(-36,66),(36,66)))]
t("hoc_pin","Hộc pin, nảy 3 g","hop_phai.hoc",["hop_phai.pin"],vh,[dict(name="Pin đè đáy, 3 g",faces=[[30,24,3]],newtons=[0,0,-19.1])],3,2,sec=0)
t("hoc_pin_2","Hộc pin, phanh 3 g","hop_phai.hoc",["hop_phai.pin"],vh,[dict(name="Pin tì vách bên, 3 g",faces=[[10,48,40]],newtons=[0,19.1,0])],3,2,sec=0)
t("nap_cua_pin","Nắp cửa pin, hất 3 g","vo.nap_pin_phai",["hop_phai.pin"],[c("Vít trên",[6,49,0],x=[-6,6],y=[42,54]),c("Vít dưới",[6,-49,0],x=[-6,6],y=[-54,-42])],[dict(name="Pin ép ra, 3 g",faces=[[0,-14.5,-8.5]],newtons=[0,0,19.1])],3,2,down=(0,-1,0),sec=0)
t("tam_hong_sau_trai","Tấm hông trái, xô dọc 100 N","vo.hong_sau_trai",["khung.cot[2]","hop_trai.pin"],[c(f"Vít cột {i+1}",[x,z+6,0],x=[x-7,x+7],y=[z-7,z+7]) for i,(x,z) in enumerate(((1,14),(1,86),(-289,14),(-289,86)))],[dict(name="Khoang hàng xô dọc",faces=[[1,230,1],[-289,230,1]],newtons=[100,0,0])],2,1,down=(0,-1,0))
t("ma_ngoai","Má khoang, đai kéo ổ sau","tang_2.ngoai_phai",["tang_2.dc[0]","tang_2.dai[0]"],[c("Ke trước",[1.5,-8,-16],y=[-15,-1],z=[-30,-16]),c("Ke sau",[1.5,238,-16],y=[231,245],z=[-30,-16])],[dict(name="Đai làn kéo trục",faces=[[0,230,-13]],newtons=[0,-120,0]),dict(name="Mô men động cơ a",faces=[[0,218,-20.25]],newtons=[0,-30,0],supports=False),dict(name="Mô men động cơ b",faces=[[0,242,3.75]],newtons=[0,30,0],supports=False)],2,1)
t("ga_ga25","Tấm treo GA25, kẹt 1 Nm","tang_2.ga_dc",["tang_2.dc[0]"],[c("Tai dưới",[-12,-14.5,0],x=[-16.5,-8.5],y=[-16.5,-8.5]),c("Tai trên",[12,14.5,0],x=[8.5,16.5],y=[8.5,16.5])],[dict(name="Động cơ kẹt, 1 Nm",faces=[[8,-8,3]],newtons=[0,0,0],torque_Nmm=[0,0,1000],supports=False)],2,0.5)
