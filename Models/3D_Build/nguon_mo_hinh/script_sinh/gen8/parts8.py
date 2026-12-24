# phan moi: hai pin 4S2P trong hai khay ben, dong co bang tai dong truc sau. Nap sau parts6 (ghi de)
import os
import parts6   # chay gen_parts roi parts6 truoc
from gen_parts import w,alu,bent,bought,PET,BED,STEEL,D
for n in("pin_4s","khay_pin","dai_treo_pin"):
    f=f"{D}/{n}.part.txt"
    if os.path.exists(f): os.remove(f)
    BED.pop(n,None)
PETG=PET.replace('"PETG-CF" (density: 1250 kg/m3)','"PETG" (density: 1270 kg/m3)').split("\n  or made")[0]
LAS=lambda: alu("laser then drill",'  or made by waterjet then drill\n  or made by machine')
# ---- bo tri khay: u = 115 - s*... ; mach: (u, v, xoay 90 do), lo gan theo mach
C_R,C_L=35,137.5                     # tim pin theo y
ur=lambda y:y-115
ul=lambda y:115-y
MACH=dict(
 phai=dict(mach_nguon=(ur(141),160,0),mach_f4=(ur(58),268,0),minipid=[(ur(217.5),160,1),(ur(141),225,0),(ur(141),267.5,0),(ur(190),232,1)],cau_chi_tong=(ur(12),214.5,0),cau_chi_buoc=(ur(60),214.5,0)),
 trai=dict(jetson=(ul(34.5),175.5,0),driver_buoc=(ul(68),281,0),nguon_jetson=(ul(165),264,0),cau_chi_jetson=(ul(137.5),214.5,0)))
LO=dict(mach_nguon=(50,37.5),mach_f4=(50,37.5),minipid=(24,16.5),jetson=(45,39),driver_buoc=(46,26),cau_chi_tong=(15,0),cau_chi_buoc=(15,0),cau_chi_jetson=(15,0))
def lo(side):
    H=[]
    for n,c in MACH[side].items():
        if n not in LO: continue
        for u,v,q in(c if isinstance(c,list) else [c]):
            a,b=LO[n]; a,b=(b,a) if q else (a,b)
            H+=sorted({(round(u+i*a,2),round(v+j*b,2)) for i in(-1,1) for j in(-1,1)})
    return H
hs=lambda L:"["+", ".join("[%g, %g]"%p for p in L)+"]"
def khay(n,t,side,k,c,dn,extra=""):
    # k = +1: duoi xe o u duong
    R=lambda u0,u1,v0,v1:"rect(%g, %g, center: [%g, %g])"%(u1-u0,v1-v0,k*(u0+u1)/2,(v0+v1)/2)
    f="[[118, 0], [226.5, 0], [226.5, 14], [259.5, 14], [259.5, 0], [311, 0], [311, 67], [118, 67]]"
    r="[[129, 0], [226.5, 0], [226.5, 14], [269, 14], [269, 0], [311, 0], [311, 67], [118, 67], [118, 45], [129, 45]]"
    c1,c2=(f,r) if k>0 else (r,f)
    w(n,t,bent("laser then bend")+f'''
  // Gốc giữa hai cột, z = 0 là mặt quay vào khoang, y là cao độ tính từ sàn; hai cánh bẻ ra ngoài, bắt vào cột. Tấm hông là nắp
  // Khoét góc trước cho ke tầng 2; hai góc phía đuôi cho động cơ GA25 hai tầng thò qua và cho tua vít tới
  sketch v on xy {{ r = rect(270, 193, center: [0, 214.5]) - {R(-136,-111.2,226.5,259.5)} - {R(98,136,226.5,269)} - {R(98,136,117,129)} }}
  tam = extrude(v, 2)
  sketch c1 on yz(-135) {{ r = polygon({c1}) }}
  canh_1 = extrude(c1, 2)
  sketch c2 on yz(133) {{ r = polygon({c2}) }}
  canh_2 = extrude(c2, 2)
  // Khoan suốt cả hai cánh
  lo_cot = hole(canh_1.left, at: [[-140, 58], [-210, 58], [-290, 58]], d: 5.4)
  // Lỗ 3.4 bắt cột đệm đỡ mạch và đế cầu chì
  lo_mach = hole(tam.top, at: {hs(lo(side))}, d: 3.4)
  // Bốn lỗ M4 bắt hộc pin
  lo_hoc = hole(tam.top, at: {hs([(c+i*36,v) for i in(-1,1) for v in(136,184)])}, d: 4.5)
  // Nút ở cánh phía đuôi xe
  sketch ln on yz({k*134}) {{ c = circle(d: {dn}, center: [215, 24]) }}
  lo_nut = cut(ln, depth: 4, both: true)'''+extra)
khay("khay_mach_phai","Khay mạch phải","phai",1,ur(C_R),19.2)
nu,nv,_=MACH["trai"]["nguon_jetson"]
khay("khay_mach_trai","Khay mạch trái","trai",-1,ul(C_L),20.2,f'''
  // Bốn khe luồn dây rút giữ bộ nguồn Jetson
  sketch kr on tam.top {{ r = repeat(slot(from: [0, -5], to: [0, 5], width: 4), at: {hs([(nu+i*42,nv+j*16) for i in(-1,1) for j in(-1,1)])}) }}
  khe_day_rut = cut(kr)''')
# ---- pin
w("pin_4s2p","Pin 4S2P 21700",bought("Pin tự đóng 4S2P, 8 cell BAK INR21700-45D, tối đa 94x52x78",'"LiPo" (density: 1900 kg/m3)',"#4f79b8",650)+'''
  // Khối bao lớn nhất: 2 hàng x 4 cell đứng, kèm giá cell, mạch BMS, giấy cách điện và màng co. x+ là mặt quay ra cửa hông
  sketch v on xy { r = rect(52, 94, corner: 6) }
  than = extrude(v, 78)
  // Nửa đầu nối XT60 nằm sát mặt ngoài, dưới cửa hông
  sketch x on yz(26) { r = rect(18, 16, center: [-11, 64], corner: 2) }
  xt60 = extrude(x, 8.2)
  color xt60 "#e0a800"
  sketch n on yz(26) { r = rect(60, 16, center: [0, 44], corner: 2) }
  nhan = extrude(n, 0.2)
  color nhan "#f0701e"''')
w("giac_xt60","Đầu XT60 phía robot",bought("Đầu nối XT60 đực, kèm nắp đuôi",'"ABS"',"#e0a800",5)+'''
  // Cắm vào đầu XT60 của pin
  sketch x on xy { r = rect(8.2, 16, corner: 1) }
  than = extrude(x, 22)''')
BED["hoc_pin"]="vach.left"
w("hoc_pin","Hộc pin",PETG+'''
  // x = 0 áp vào khay nhôm, mở về phía cửa hông; y dọc xe, z = 0 là đáy. Lòng hộc 96 x 79.5, pin 94 x 78
  sketch v on yz { r = rect(100.8, 84.9, center: [0, 42.45], corner: 4) }
  vach = extrude(v, 4)
  sketch lg on yz(4) { r = rect(100.8, 84.9, center: [0, 42.45], corner: 4) - rect(96, 79.5, center: [0, 42.75], corner: 2) }
  thanh = extrude(lg, 61)
  // Miệng hộc chạy tới sát tấm hông để vỏ pin không cọ mép nhôm
  // Đầu vít M4 chìm hẳn, không chạm vỏ pin
  lo_vit = hole(vach.right, at: [[-36, 18], [36, 18], [-36, 66], [36, 66]], d: 4.5, countersink_d: 9.4)
  // Khe thoáng ở vách, hai bên và đáy
  sketch kv on yz { r = repeat(slot(from: [0, 27], to: [0, 58], width: 6), at: [[-24, 0], [-12, 0], [0, 0], [12, 0], [24, 0]]) }
  khe_vach = cut(kv, depth: 10, both: true)
  sketch kb on xz { r = repeat(slot(from: [0, 18], to: [0, 66], width: 6), at: [[16, 0], [28, 0], [40, 0], [52, 0]]) }
  khe_ben = cut(kb, depth: 110, both: true)
  sketch kd on xy { r = repeat(slot(from: [14, 0], to: [42, 0], width: 6), at: [[0, -32], [0, -16], [0, 0], [0, 16], [0, 32]]) }
  khe_day = cut(kd, depth: 8, both: true)
  // Chừa mép trên cho dây và đầu XT60 đi lên cầu chì
  sketch kt on xy(80) { r = rect(30, 56, center: [52, 0], corner: 2) }
  cua_day = cut(kt, depth: 12, both: true)''')
BED["nap_cua_pin"]="tam.top"
w("nap_cua_pin","Nắp cửa pin",PET+'''
  // x dọc xe, y lên trên, z = 0 áp mặt ngoài tấm hông; gốc ở giữa cửa 97 x 81.5
  sketch v on xy { r = rect(104, 109, corner: 5) }
  tam = extrude(v, 3)
  // Gờ định vị lọt trong cửa
  sketch g on xy { r = rect(96, 80.5, corner: 3.5) - rect(91, 75.5, corner: 2) }
  go = extrude(g, 2, down: true)
  // Gân đỡ hai dải xốp 3 mm tì vào pin
  sketch s on xy { r = rect(84, 14, center: [0, -20], corner: 2) + rect(12, 44, center: [-38, 4], corner: 2) + rect(12, 44, center: [38, 4], corner: 2) - rect(78, 8, center: [0, -20], corner: 1) - rect(6, 38, center: [-38, 4], corner: 1) - rect(6, 38, center: [38, 4], corner: 1) }
  gan = extrude(s, 8.5, down: true)
  sketch k on tam.top { r = repeat(slot(from: [-5, -11], to: [5, 11], width: 5), at: [[-20, 6], [-4, 6], [12, 6]]) }
  khe_gio = cut(k)
  // Hai vít tai M4 có long đen giữ, vặn tay vào đai ốc tán M4 trên tấm hông
  lo_vit = hole(tam.top, at: [[0, 48], [0, -48]], d: 4.5)''')
w("xop_pin","Dải xốp cửa pin",bought("Xốp EVA dán, dày 3 mm",'"Silicone rubber" (density: 1200 kg/m3, modulus: 2.5 MPa, yield: 5 MPa)',"#2f3236",1)+'''
  sketch s on xy { r = rect(84, 14, center: [0, -20], corner: 2) + rect(12, 44, center: [-38, 4], corner: 2) + rect(12, 44, center: [38, 4], corner: 2) }
  than = extrude(s, 3)''')
w("vit_tai_m4","Vít tai M4",bought("Vít núm vặn tay M4x12, kèm long đen giữ",'"304 stainless"',"#b4bac0",5)+'''
  sketch n on xy { c = circle(d: 14) }
  num = extrude(n, 9)
  sketch t on xy { c = circle(d: 3.9) }
  than = extrude(t, 9, down: true)''')
# ---- tam hong co cua pin
HS=(14,86,158,230)
def hong(n,t,c):
    tren=[(36+i*52/3,190) for i in range(13)]; duoi=[(x,46) for x,_ in tren if x+12.5<c-52 or x-2.5>c+52]
    w(n,t,'''  material "5052-H32" (density: 2680 kg/m3, modulus: 70 GPa, yield: 193 MPa)
  color "#5f646b"
  made by laser then coat
  or made by waterjet then coat
  or made by cnc_router
  param day: length = 2 in 1.5..3 "Bề dày"
  // Tấm chịu cắt thay thanh chéo. x = chiều dọc robot, y = chiều cao. Mép dưới khoét theo bánh để tháo tấm mà không phải tháo bánh
  // Cửa pin 97 x 81.5; hai lỗ 6 mm trên và dưới cửa cho đai ốc tán M4
  sketch v on xy { r = rect(308, 241, center: [143, 120.5], corner: 2) - circle(d: 106, center: [244, -39.5]) - rect(97, 81.5, center: [%g, 70.25], corner: 4) }
  tam = extrude(v, day)
  // Khe gió dưới và trên cho mạch đặt bên trong. Tháo tấm này là tới được mọi mạch
  sketch thong_gio on tam.top { r = repeat(slot(from: [0, 0], to: [10, 22], width: 5), at: %s) }
  khe_gio = cut(thong_gio)
  lo_vit = hole(tam.top, at: %s, d: 5.4)
  lo_vom = hole(tam.top, at: [[228, 27.5], [260, 27.5]], d: 5.4)
  lo_tan = hole(tam.top, at: [[%g, 118.25], [%g, 22.25]], d: 6)'''%(c,hs([(round(a,2),b) for a,b in duoi+tren]),hs([(x,h) for x in(-1,289) for h in HS]),c,c))
hong("tam_hong_sau","Tấm hông phải, có cửa pin",C_R+29)
hong("tam_hong_sau_trai","Tấm hông trái, có cửa pin",C_L+29)
# ---- dong co bang tai dong truc voi truc sau
w("ma_ngoai","Má khoang ngoài",alu("laser","  or made by waterjet\n  or made by cnc_router")+'''
  // Giống má giữa, thêm ổ MR128 và hai lỗ ren M3 treo động cơ GA25 đồng trục với trục sau
  sketch v on yz(-1.5) { r = polygon([[-38, -2], [-19, -2], [-19, -30], [249, -30], [249, -2], [268, -2], [268, 14], [-28, 14], [-38, 4]], corner: 1) }
  tam = extrude(v, 3)
  lo_truc_truoc = hole(tam.right, at: [-10, -7], d: 5.1)
  lo_bi_sau = hole(tam.right, at: [230, -7], d: 12)
  lo_do_dai = hole(tam.right, at: [[20, -8], [100, -8], [140, -8]], d: 3.4)
  lo_ke = hole(tam.right, at: [[-8, -23], [238, -23]], d: 5.4)
  lo_mat = hole(tam.right, at: [[8, 6], [196, 6]], d: 6)
  // Khoan 2.5 rồi taro M3
  lo_dc = hole(tam.right, at: [[218, -19], [242, 5]], d: 2.5)''')
w("noi_truc_8","Khớp nối trục 5 và 4 mm",'''  material "1018 steel"
  color "#9ba1a7"
  made by machine
  // Ngoài 8 h6 chạy trong ổ MR128. Lỗ 5 H7 dán trục sau bằng keo Loctite 638, lỗ 4 H7 nhận trục động cơ, vít hãm M3x3 tì vào mặt vát
  sketch v on xy { c = circle(d: 8) }
  than = extrude(v, 14.5)
  lo_5 = hole(than.bottom, at: [0, 0], d: 5, depth: 6.35)
  lo_4 = hole(than.top, at: [0, 0], d: 4, depth: 8.15)
  sketch h on xz { c = circle(d: 2.5, center: [0, 8.4]) }
  lo_ham = cut(h, depth: 6)''')
w("ga_ga25","Tấm treo động cơ GA25",alu("laser then drill","  or made by waterjet then drill\n  or made by machine")+'''
  // z = 0 quay về má khoang, động cơ áp mặt z = 3. Hai tai treo bằng vít M3 và đệm silicone, động cơ chỉ truyền mô men
  sketch v on xy { r = circle(d: 25) + slot(from: [-12, -12], to: [12, 12], width: 9) - circle(d: 7.4) }
  tam = extrude(v, 3)
  lo_dc = hole(tam.bottom, at: [[-6.01, -6.01], [6.01, 6.01]], d: 3.2, countersink_d: 6)
  lo_tai = hole(tam.top, at: [[-12, -12], [12, 12]], d: 3.4)''')
# ---- gam: hai tay do thanh do line doc
w("tay_do_line","Tay đỡ thanh dò line dọc",bent("laser then bend then drill","  or made by saw then bend then drill\n")+'''
  // Thanh 25 x 3 bẻ chữ Z, bắt dưới thanh dọc đáy bên phải; thay hai quai treo pin
  sketch v on xz(-12.5) { r = stroke([[189, 63.5], [150, 63.5], [150, 20.5], [98, 20.5]], width: 3) }
  than = extrude(v, 25)
  lo = hole(than.bottom.near([180, 0, 62]), at: [180, 0], d: 5.4)
  lo_line = hole(than.top.near([105, 0, 22]), at: [[112, -8], [112, 8]], d: 3.4)''')
s=open(f"{D}/ga_line_doc.part.txt",encoding="utf8").read(); open(f"{D}/ga_line_doc.part.txt","w",encoding="utf8",newline="\n").write(s.replace("Bắt dưới hai quai treo pin","Bắt dưới hai tay đỡ"))
