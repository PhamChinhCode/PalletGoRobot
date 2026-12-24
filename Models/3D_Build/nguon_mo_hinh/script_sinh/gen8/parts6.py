# phan moi: tay chu L truot, mang ca tru xoay. Nap sau gen_parts (ghi de file cu)
import os,math
from gen_parts import w,alu,bent,bought,PET,BED,STEEL,D,nep
DROP=["kep_dai_e","lung_cang","dau_xe_nang","dai_day_cang","ga_xe_nang","ga_cong_tac_day","tam_quay","dem_mam","dai_mam","giang_truoc","mui_truoc","tam_hong_truoc","nep_noc_truoc","tam_dau_tru","canh_dong_co_nang","tam_dc_quay"]
for n in DROP:
    f=f"{D}/{n}.part.txt"
    if os.path.exists(f): os.remove(f)
    BED.pop(n,None)
BED.pop("ga_dong_co_x")
SOLID=PET.replace("walls: 4, infill: 40","walls: 6, infill: 100")
LAS=lambda: alu("laser then drill",'  or made by waterjet then drill\n  or made by machine')
BED.update(ga_line_truoc="chan.top",kep_dai_truoc="khoi.back",kep_dai_sau="khoi.front",u_chan_tay="khoi.bottom",ga_cong_tac_quay="de.bottom",ga_puly_x="than.bottom",nap_che_x="khoi.front",ga_cong_tac_nang="vach.left",cu_chan_pallet="mat.front",ga_camera="de.front",kep_camera="tuong.sides.near([0, -52, 152])",nap_2020="nap.front",ga_day_tay="than.left",kep_dai_x="than.bottom")
# --- khung
ma=lambda:None
w("ma_treo","Má hông đỡ tay",LAS()+'''
  // Bắt mặt trong thanh dọc đáy, mang hai dầm ray ngang. Mép trước dừng ngay sau động cơ bánh trước. y theo robot, z từ sàn
  // Cửa nhỏ giữa: bên trái cho đai trục ngang chui ra ngoài; bên phải hai lỗ cạnh cửa giữ gá puly
  sketch v on yz { r = polygon([[-130, 20], [68, 20], [68, 85], [-130, 85]], corner: 4) - rect(20, 22, center: [-59.5, 42], corner: 4) - rect(46, 26, center: [7, 43], corner: 6) }
  tam = extrude(v, 5)
  lo_doc = hole(tam.right, at: [[-120, 75], [-90, 75], [-55, 75], [0, 75], [55, 75]], d: 5.4)
  lo_dam = hole(tam.right, at: [[-115, 30], [54, 30]], d: 5.4)
  lo_puly = hole(tam.right, at: [[-77.5, 42], [-41.5, 42]], d: 5.4)''')
w("gia_vom","Giá vòm bánh trước",bent("laser then bend then drill")+'''
  // Gốc ở tâm bánh theo y; x, z theo robot (bên phải). Bắt trên mặt thanh dọc đáy
  sketch v on xz(-28) { r = polygon([[171, 85], [188.5, 85], [192, 88.5], [192, 128], [190, 128], [190, 89.3], [187.7, 87], [171, 87]]) }
  than = extrude(v, 56)
  lo_doc = hole(than.top.near([178, 0, 87]), at: [[180, -18], [180, 18]], d: 5.4)
  sketch lv on yz(190) { r = repeat(circle(d: 5.4), at: [[-16, 117.5], [16, 117.5]]) }
  lo_vom = cut(lv, depth: 6, both: true)''')
w("nap_2020","Nắp đầu nhôm 2020",PET+'''
  // Bịt hai đầu trước của thanh dọc đáy, không để cạnh sắc
  sketch v on xz { r = rect(20, 20, corner: 3) }
  nap = extrude(v, 4)
  lo = hole(nap.front, at: [0, 0], d: 5.4, countersink_d: 10.5)''')
nep("nep_noc_sau","Nẹp nóc trái",-41,270,(-14,246),"","[0, -30], [0, 260]")
nep("nep_noc_sau_phai","Nẹp nóc phải, đế nút dừng",-41,270,(-14,246),"","[0, 260]"," + rect(49, 44, center: [-9.5, 248])","\n  lo_giua = hole(nua_tren.top, at: [0, -30], d: 5.4)\n  // Lỗ ép ren đồng M3 giữ hộp nút dừng\n  lo_nut = hole(nua_tren.top, at: [[-26, 248], [6, 236]], d: 4, depth: 7)",", counterbore_d: 21, counterbore_depth: 5")
w("ga_line_truoc","Gá thanh dò line trước",PET+'''
  // Bắt vào rãnh dưới của dầm ray trước; z tính từ sàn, y = 0 là mép phía mắt dò
  sketch c on xy(15) { r = rect(144, 22, center: [0, 11], corner: 1) + rect(8.5, 30, center: [-67.75, 15], corner: 1) + rect(8.5, 30, center: [67.75, 15], corner: 1) - rect(16, 16, center: [-56.25, 24]) - rect(16, 16, center: [56.25, 24]) - rect(6, 14, center: [-11.5, 22]) }
  chan = extrude(c, 5)
  sketch d on xy(15) { r = repeat(circle(d: 7), at: [[-67, 5], [67, 5], [-67, 25], [67, 25]]) }
  tru = extrude(d, 4.4, down: true)
  lo_mach = hole(chan.top, at: [[-67, 5], [67, 5], [-67, 25], [67, 25]], d: 3.4)
  lo_dam = hole(chan.top, at: [[-30, 15], [30, 15]], d: 5.4)''')
w("ga_dong_co_x","Gá động cơ trục ngang",bent("laser then bend then drill")+'''
  // x, y theo robot, z từ sàn. Nhôm chữ L bắt mặt ngoài thanh dọc đáy bên trái, động cơ nằm ngoài khung, sau bánh trước
  sketch v on xy(20) { r = polygon([[-190, 0], [-190, -49.5], [-192.5, -52], [-245, -52], [-245, -48], [-194, -48], [-194, 0]]) }
  than = extrude(v, 64)
  // Bốn lỗ dài cho động cơ trượt ra ngoài để căng đai
  sketch l on xz(48) { r = slot(from: [-216, 42], to: [-222, 42], width: 22.6) + repeat(slot(from: [2, 0], to: [-4, 0], width: 3.4), at: [[-233.5, 26.5], [-233.5, 57.5], [-202.5, 26.5], [-202.5, 57.5]]) }
  lo_dc = cut(l, depth: 10, both: true)
  sketch g on yz(-194) { r = repeat(circle(d: 5.4), at: [[-34, 75], [-8, 75]]) }
  lo_khung = cut(g, depth: 10, both: true)
  sketch n on xz(48) { r = repeat(circle(d: 2.5), at: [[-238, 69], [-206, 69]]) }
  lo_nap = cut(n, depth: 10, both: true)''')
w("nap_che_x","Nắp che puly ngang",PET+'''
  // Che puly và đai ở bên hông xe. x, y theo robot, z từ sàn; hở phía trong cho đai đi vào gầm
  sketch m on xz(72) { r = rect(50, 44, center: [-220, 42], corner: 3) + repeat(circle(d: 9), at: [[-238, 68.5], [-206, 68.5]]) + rect(9, 6, center: [-238, 65]) + rect(9, 6, center: [-206, 65]) }
  khoi = extrude(m, 20, down: true)
  sketch t on xz(70) { r = rect(60, 39, center: [-213, 42], corner: 2) }
  long = cut(t, depth: 18)
  lo = hole(khoi.front, at: [[-238, 69], [-206, 69]], d: 3.4)''')
# --- xe ngang
w("tam_xe_ngang","Tấm xe ngang",LAS()+'''
  param day: length = 6 in 4..8 "Bề dày"
  // x, y theo robot khi xe ở giữa. Bốn cửa chỉ để giảm nặng; khuyết mép phải cho công tắc gốc
  sketch v on xy { r = rect(176, 200, center: [0, -30], corner: 4) - rect(36, 36, center: [0, -104], corner: 5) - rect(36, 26, center: [0, -29], corner: 5) - rect(30, 66, center: [44, -58], corner: 5) - rect(30, 66, center: [-44, -58], corner: 5) - rect(20, 14, center: [84, -99], corner: 2) }
  tam = extrude(v, day)
  // Bốn con trượt MGN12H của trục ngang, vít đầu chìm vì tay lướt sát trên mặt tấm
  lo_truot = hole(tam.top, at: grid(center: [-48, -115], count: [2, 2], step: [20, 20]) + grid(center: [48, -115], count: [2, 2], step: [20, 20]) + grid(center: [-48, 54], count: [2, 2], step: [20, 20]) + grid(center: [48, 54], count: [2, 2], step: [20, 20]), d: 3.4, countersink_d: 6.5)
  // Taro M5 ngay trong tấm, không có đai ốc bên dưới
  lo_ke_ray = hole(tam.top, at: [[-80, -123], [-80, -72], [-80, -16], [-80, 32], [80, -123], [80, -72], [80, -16], [80, 32]], thread: "M5")
  lo_dc_giua = hole(tam.top, at: [6, 18], d: 22.6)
  lo_dc = hole(tam.top, at: grid(center: [6, 18], count: [2, 2], step: [31, 31]), d: 3.4, countersink_d: 6.5)
  lo_lan = hole(tam.top, at: [[-6.4, 5.8], [-6.4, 30.2]], thread: "M3")
  lo_chan = hole(tam.top, at: [[29, 9], [29, 36]], d: 4.4)
  lo_kep = hole(tam.top, at: [[-8, -71.8], [8, -71.8]], d: 3.4, countersink_d: 6.5)
  // Khe dây rút giữ đầu tĩnh của hai vòng dây
  sketch kd on tam.top { r = repeat(rect(2, 5), at: [[-85, 62], [-78, 62], [85, 62], [78, 62]]) }
  khe_day = cut(kd)
  lo_cong_tac = hole(tam.top, at: [[-31.75, 9.5], [-22.25, 9.5]], d: 2.4)''')
w("ke_ray","Ke L đỡ con trượt tay",alu("machine")+'''
  // Nhôm góc 30x30x5, hạ còn 22 x 28. x, y theo robot (bên phải), z = 0 là mặt trên tấm xe ngang
  sketch v on xz(130) { r = polygon([[66, 0], [88, 0], [88, 5], [71, 5], [71, 28], [66, 28]]) }
  than = extrude(v, 173, down: true)
  lo_truot = hole(than.right.near([71, 0, 20]), at: [[-126, 10.5], [-110, 10.5], [-126, 25.5], [-110, 25.5], [14, 10.5], [30, 10.5], [14, 25.5], [30, 25.5]], d: 3.4)
  lo_de = hole(than.top.near([80, 0, 5]), at: [[80, -123], [80, -72], [80, -16], [80, 32]], d: 5.4)
  // Khuyết cho công tắc gốc trục ngang
  sketch n on xy { r = rect(20, 14, center: [84, -99], corner: 2) }
  khuyet = cut(n, depth: 12, both: true)''')
w("kep_dai_x","Kẹp đai trục ngang",PET+'''
  // z = 0 là mặt dưới tấm xe ngang, x và y theo robot
  sketch k on xy(-8) { r = rect(24, 20, center: [0, -66.3], corner: 1) }
  than = extrude(k, 8)
  // Khe răng giữ nhánh đai trên
  sketch khe on yz { r = rect(8.4, 1.4, center: [-59.5, -5.71]) }
  ranh = cut(khe, depth: 40, both: true)
  lo = hole(than.top, at: [[-8, -71.8], [8, -71.8]], d: 4, depth: 6.5)''')
w("u_chan_tay","Ụ chặn hai đầu tay",SOLID+'''
  // Mặt trước chặn tay khi thụt hết, mặt sau chặn khi thò hết. Dán đệm cao su 1 mm ở hai mặt
  sketch v on xy { r = rect(10, 44, center: [29, 22.5], corner: 1) }
  khoi = extrude(v, 15)
  lo = hole(khoi.bottom, at: [[29, -9], [29, -36]], d: 5.6, depth: 9)''')
w("dai_omega","Đai GT2 trục tay, vòng qua puly",'''  material "Neoprene" (density: 1200 kg/m3)
  color "#5d6166"
  bought
  designation "Cùng sợi với đai trục tay, không mua thêm"
  // Phần đai vắt chữ omega, đi theo xe ngang
  sketch v on xy {
    d = stroke([-10.88, 9.16], arc([-6.4, 11.4], center: [-6.4, 5.8], way: cw), line([6, 11.4]), arc([6, 24.6], center: [6, 18], way: ccw), line([-6.4, 24.6]), arc([-10.88, 26.84], center: [-6.4, 30.2], way: cw), width: 0.9)
  }
  than = extrude(v, 6)''')
# --- tay chu L (goc: truc quay, z tu san)
w("tam_mui_tay","Tấm mũi tay",LAS()+'''
  param day: length = 6 in 5..8 "Bề dày"
  // Gốc ở trục quay, y dương về đuôi xe. Bắt dưới hai nhôm 2020, đỡ ổ xoay RU42. Không còn gì treo dưới tấm này
  sketch v on xy { r = rect(107, 142, center: [0, 24], corner: 4) - rect(48, 18, center: [0, 73], corner: 4) }
  tam = extrude(v, day)
  lo_giua = hole(tam.top, at: [0, 0], d: 22)
  lo_nhom = hole(tam.bottom, at: [[-46, 34], [-46, 10], [-46, -14], [-46, -40], [-46, -64], [-46, -86], [46, 34], [46, 10], [46, -14], [46, -40], [46, -64], [46, -86]], d: 5.4, countersink_d: 10.4)
  lo_o_xoay = hole(tam.bottom, at: ring(center: [0, 0], d: 57, count: 6), d: 3.4, countersink_d: 6.5)
  lo_cong_tac = hole(tam.bottom, at: [[-15, -42], [-15, -54]], d: 3.4, countersink_d: 6.5)
  lo_kep = hole(tam.bottom, at: [[-21, -89.5], [-3, -89.5]], d: 3.4, countersink_d: 6.5)''')
def kep_tay(n,t,y0,y1,lo):
    w(n,t,PET+f'''
  // Gốc ở trục quay, z = 0 là mặt trên tấm mũi. Khe răng giữ đai ở x = -12
  sketch v on xy {{ r = rect(24, {y1-y0:g}, center: [-12, {(y0+y1)/2:g}], corner: 1) }}
  khoi = extrude(v, 9)
  sketch k on xz {{ r = rect(1.4, 8.2, center: [-12, 3]) }}
  khe = cut(k)
  {lo}''')
kep_tay("kep_dai_truoc","Kẹp đai tay, đầu trước",84.5,94.5,"lo = hole(khoi.bottom, at: [[-21, -89.5], [-3, -89.5]], d: 4, depth: 7)")
kep_tay("kep_dai_sau","Kẹp đai tay, đầu sau",326,334,"lo = hole(khoi.back, at: [[21, 4.5], [3, 4.5]], d: 4, depth: 6)")
w("tam_duoi_tay","Tấm nối đuôi tay",LAS()+'''
  // Giữ hai nhôm song song ở đuôi, vít M5 vào lỗ taro đầu thanh. z = 0 là đáy nhôm
  sketch v on xz(-334) { r = rect(112, 20, center: [0, 10], corner: 3) + rect(168, 15, center: [0, 12.5], corner: 3) }
  tam = extrude(v, 4, down: true)
  lo_nhom = hole(tam.back, at: [[-46, 10], [46, 10]], d: 5.4)
  lo_kep = hole(tam.back, at: [[21, 4.5], [3, 4.5]], d: 3.4)
  // Hai tai ngoài giữ gá dây
  lo_day = hole(tam.back, at: [[-78.5, 14], [78.5, 14]], d: 3.4)''')
w("ga_day_tay","Gá dây ở đuôi tay",PET+'''
  // Gốc ở trục quay, z = 0 là đáy nhôm. Đỡ đầu động của dây dẹt, dây rút luồn qua hai khe
  sketch v on yz(73) { r = polygon([[308, 4], [334, 4], [334, 19], [326, 19], [326, 6.5], [308, 6.5]]) }
  than = extrude(v, 11)
  lo = hole(than.back.near([78, 334, 14]), at: [-78.5, 14], d: 4, depth: 6)
  sketch k on xy(4) { r = repeat(rect(2, 4), at: [[75.2, 314], [81.8, 314]]) }
  khe = cut(k, depth: 10, both: true)''')
w("dai_tay","Đai GT2 trục tay, nhánh thẳng",'''  material "Neoprene" (density: 1200 kg/m3)
  color "#5d6166"
  bought
  designation "Đai GT2 hở, bản 6 mm, cắt khoảng 320 mm"
  // Hai đầu kẹp trên tay. rough: vẽ liền qua chỗ đai vòng lên puly
  sketch v on xy { d = rect(0.9, 249.5, center: [-12, 209.25]) }
  than = extrude(v, 6)''')
w("ga_cong_tac_quay","Gá công tắc trục quay",PET+'''
  // Gốc ở trục quay, z = 0 là mặt trên tấm mũi. Trụ đứng giữa hai nhôm, công tắc nằm trên đỉnh, thấp hơn tấm đế trụ
  sketch v on xy { r = rect(14, 23, center: [-15, 48], corner: 1) }
  de = extrude(v, 22)
  lo = hole(de.bottom, at: [[-15, -42], [-15, -54]], d: 4, depth: 7)
  lo_m2 = hole(de.top, at: [[-13, 43.25], [-13, 52.75]], d: 1.8, depth: 8)''')
# --- tru
RMX,RMY=-53.5,26.5; GQ=math.degrees(math.atan2(RMY,RMX)); GK=78.0   # tam dong co quay tren de tru; huong kep dai tren vanh
pt=lambda r,a:f"[{r*math.cos(math.radians(a)):.3f}, {r*math.sin(math.radians(a)):.3f}]"
def pr(x,y,a): a=math.radians(a); return f"[{x*math.cos(a)-y*math.sin(a):.3f}, {x*math.sin(a)+y*math.cos(a):.3f}]"
w("puly_mam","Puly vành cố định",alu("machine")+f'''
  // Đứng yên trên vành ngoài ổ xoay, đai kín ôm quanh; động cơ trên đế trụ chạy vòng quanh vành này
  sketch g on xy {{ c = circle(r: 35) - circle(r: 22.5) }}
  go = extrude(g, 9.7)
  sketch v on xy(9.7) {{ c = circle(r: 34) - circle(r: 22.5) }}
  than = extrude(v, 6.3)
  // Hốc cho kẹp đai
  sketch kr on xy(16) {{ r = polygon([{pr(31,-5.5,GK)}, {pr(37,-5.5,GK)}, {pr(37,5.5,GK)}, {pr(31,5.5,GK)}]) }}
  hoc_kep = cut(kr, depth: 8.7)
  // Hốc mặt dưới cho vấu của moay ơ chạy 180 độ, hai đầu hốc là cữ chặn cứng
  sketch h on xy {{ c = circle(r: 25.8) - path([0, 0], line({pt(40,191.8)}), arc({pt(40,348.2)}, through: {pt(40,270)}), line([0, 0])) + repeat(circle(d: 2.4), at: [{pt(25,191.8)}, {pt(25,-11.8)}]) }}
  hoc = cut(h, depth: 10.4, both: true)
  lo_o_xoay = hole(than.top, at: ring(center: [0, 0], d: 57, count: 6), d: 3.4, counterbore_d: 6.2, counterbore_depth: 9)
  frame huong = place(origin: [{34*math.cos(math.radians(GK)):.4f}, {34*math.sin(math.radians(GK)):.4f}, 13], z: [{math.cos(math.radians(GK)):.6f}, {math.sin(math.radians(GK)):.6f}, 0], x: [0, 0, 1])
  lo_kep = hole(huong, at: [0, 0], d: 2.5, depth: 10)''')
M4H=[(15*math.cos(math.radians(a)),15*math.sin(math.radians(a))) for a in(0,60,120,180)]
m4h="["+", ".join(f"[{x:.3f}, {y:.3f}]" for x,y in M4H)+"]"
w("moay_o","Moay ơ trụ quay",alu("machine")+f'''
  // Bắt vào vành trong ổ xoay, đội tấm đế trụ lên trên puly vành. Vấu nhỏ ở chân chạy trong hốc của puly vành
  sketch v on xy {{ c = circle(r: 21.5) - circle(d: 16) }}
  than = extrude(v, 17)
  sketch u on xy(0.6) {{ r = rect(10, 8, center: [20.2, 0]) }}
  vau = extrude(u, 4)
  lo_o_xoay = hole(than.top, at: ring(center: [0, 0], d: 28, count: 6, start: 30 deg), d: 3.4, counterbore_d: 6.2, counterbore_depth: 12)
  lo_de = hole(than.top, at: {m4h}, thread: "M4", depth: 9)''')
w("kep_dai_quay","Kẹp đai quay",alu("machine")+'''
  // Ép đai vào hốc của puly mâm bằng một vít M3 đầu chìm xuyên đai. Nằm lọt trong vành nên không quệt nhôm tay
  sketch v on yz(-33.2) { r = rect(9.6, 8, center: [0, 5.5], corner: 1) }
  than = extrude(v, 1.7)
  lo = hole(than.left, at: [0, 6], d: 3.4, countersink_d: 6)''')
_a,_b,_C=34.0,20/math.pi-.25,math.hypot(RMX,RMY); _s=(_b-_a)/_C; _c=math.sqrt(1-_s*_s)
def _bao(t):
    A=_a+t;B=_b+t
    # truc doc: tam puly mam (0,0) -> dong co (0,60)
    return f"path([{A*_c:.3f}, {-A*_s:.3f}], line([{B*_c:.3f}, {_C-B*_s:.3f}]), arc([{-B*_c:.3f}, {_C-B*_s:.3f}], through: [0, {_C+B:.3f}]), line([{-A*_c:.3f}, {-A*_s:.3f}]), arc([{A*_c:.3f}, {-A*_s:.3f}], through: [0, {-A:.3f}]))"
w("dai_quay","Đai GT2 trục quay",f'''  material "Neoprene" (density: 1200 kg/m3)
  color "#5d6166"
  bought
  designation "Đai GT2 vòng kín 260 mm, bản 6"
  // rough: vẽ tròn liền ở chỗ hốc kẹp
  sketch v on xy {{ vong = {_bao(.9)} - {_bao(0)} }}
  than = extrude(v, 6)''')
w("tam_de_tru","Tấm đế trụ",alu("machine")+f'''
  param day: length = 6 in 5..10 "Bề dày"
  // Gốc ở trục quay. Mang trụ, vít me, động cơ nâng (phải) và động cơ quay (trái). Khuyết trước cho đầu dưới ray trụ
  sketch v on xy {{ r = circle(r: 37.5) + circle(r: 12.5, center: [26, -28]) + polygon([[10, -36.1], [26, -40.5], [26, -28], [10, -28]]) + polygon([[0, 0], [38, -24], [72, 9], [50, 27]]) + rect(44, 44, center: [50, 27], corner: 4) + rect(44, 44, center: [{RMX}, {RMY}], corner: 4) + polygon([[0, 0], [-32, -18], [-75.5, 8.5], [-36, 48.5], [0, 37]]) + circle(d: 11, center: [-26, 42]) - rect(13, 14, center: [0, -43.1]) }}
  tam = extrude(v, day)
  lo_moay_o = hole(tam.top, at: {m4h}, d: 4.4, countersink_d: 8.6)
  lo_tru = hole(tam.bottom, at: [0, 26], d: 5.4, countersink_d: 10.5)
  lo_ke = hole(tam.bottom, at: [[-20, 26], [0, 6]], d: 4.4, countersink_d: 8.6)
  lo_bi = hole(tam.top, at: [26, -28], d: 10, counterbore_d: 16, counterbore_depth: 5)
  // Hai động cơ treo ngược trên cột đồng, lỗ dài để căng đai. Động cơ nâng ba cột, góc thứ tư chừa cho đai
  lo_truc = hole(tam.top, at: [[50, 27], [{RMX}, {RMY}]], d: 12)
  sketch l on xy {{ r = repeat(slot(from: [-0.8, -1.8], to: [0.8, 1.8], width: 3.4), at: [[65.5, 11.5], [34.5, 42.5], [65.5, 42.5]]) + repeat(slot(from: [1.7, -0.84], to: [-1.7, 0.84], width: 3.4), at: [[{RMX-15.5}, {RMY-15.5}], [{RMX+15.5}, {RMY-15.5}], [{RMX-15.5}, {RMY+15.5}], [{RMX+15.5}, {RMY+15.5}]]) }}
  lo_cot = cut(l)
  // Chốt bấm công tắc gốc treo dưới tấm
  lo_chot = hole(tam.top, at: [-26, 42], d: 3.4, countersink_d: 6.5)
  lo_cong_tac = hole(tam.top, at: [-23.5, -8], thread: "M3")''')
w("goi_vit_tren","Gối trên vít me",alu("machine")+'''
  // Gốc ở trục quay, z = 0 là mép dưới tai. Tai bắt vào rãnh phải của trụ, đầu trên giữ vòng bi 688
  sketch t on yz(10) { r = rect(20, 27, center: [-26, 13.5], corner: 1) }
  tai = extrude(t, 4)
  sketch d on xy(25) { r = rect(28, 22, center: [24, -27], corner: 3) }
  dau = extrude(d, 11)
  lo_tai = hole(tai.right, at: [[-26, 5], [-26, 17]], d: 5.4, countersink_d: 10.2)
  lo_bi = hole(dau.top, at: [26, -28], d: 10, counterbore_d: 16, counterbore_depth: 5)''')
w("ga_cong_tac_nang","Gá công tắc trục nâng",PET+'''
  // Gốc ở trục quay, z = 0 là mặt trên tấm đế trụ
  sketch b on yz(-29.8) { r = rect(36, 9, center: [-20, 4.5], corner: 0.8) }
  vach = extrude(b, 2.4)
  sketch d on xy { r = rect(11.8, 12, center: [-23.9, -8], corner: 1) }
  de = extrude(d, 3)
  lo_m3 = hole(de.top, at: [-23.5, -8], d: 3.4)
  lo_m2 = hole(vach.left, at: [[32.75, 3], [23.25, 3]], d: 1.8)''')
# --- xe nang (goc: truc quay, z = 0 la tam la cang)
w("tam_xe_nang","Tấm xe nâng",alu("machine")+'''
  param day: length = 6 in 5..8 "Bề dày"
  // Lá càng thép bắt thẳng vào tấm này; tấm bắt thẳng lên con trượt MGN12H của trụ
  sketch v on xz(49) { r = rect(80, 106, center: [0, 81], corner: 4) - rect(44, 18, center: [0, 80], corner: 4) }
  tam = extrude(v, day)
  lo_truot = hole(tam.front, at: grid(center: [0, 111], count: [2, 2], step: [20, 20]), d: 3.4, countersink_d: 6.5)
  lo_cang = hole(tam.back, at: [[-19.5, 45], [-19.5, 61], [19.5, 45], [19.5, 61]], d: 4.4, countersink_d: 8.6)
  lo_ke = hole(tam.front, at: [[33, 114], [33, 128], [-33.2, 114], [-33.2, 125]], d: 3.4, countersink_d: 6.5)
  lo_chan = hole(tam.back, at: [[0, 40], [-33.5, 40], [33.5, 40]], d: 4.4, countersink_d: 8.6)
  lo_camera = hole(tam.back, at: [[-24, 128], [24, 128]], d: 3.4, countersink_d: 6.5)''')
w("la_cang","Lá càng thép",'''  material "Mild steel" (density: 7850 kg/m3, modulus: 205 GPa, yield: 250 MPa)
  color "#f0701e"
  made by saw then bend then drill
  or made by laser then bend
  param rong: length = 15 in 10..20 "Bề rộng"
  param day: length = 5 in 3..6 "Bề dày"
  // Thép dẹt 15x5 bẻ L; cửa pallet 27 x 18 nên hở 6 mm mỗi bên. Gốc ở trục quay, mũi vát để tự dẫn vào cửa
  sketch v on yz(-rong / 2) { r = polygon([[-171, -0.8], [-161, -day / 2], [-55, -day / 2], [-55, 68], [-60, 68], [-60, day / 2], [-161, day / 2], [-171, 0.8]]) }
  than = extrude(v, rong)
  sketch mui on xy(10) { r = polygon([[-20, -172], [-4, -172], [-20, -156]]) + polygon([[20, -172], [4, -172], [20, -156]]) }
  vat_mui = cut(mui, depth: 20)
  lo_vit = hole(than.near([0, -60, 50]), at: [[0, 45], [0, 61]], thread: "M4")''')
w("cu_chan_pallet","Cữ chặn pallet",SOLID+'''
  // Mặt trước chạm hông pallet khi càng vào hết, cách trục quay 85 mm. Nằm trên lá càng 30 mm nên lọt qua răng gờ chặn
  sketch m on xz(80) { r = rect(80, 20, center: [0, 40], corner: 2) }
  mat = extrude(m, 5)
  sketch c on xz(55) { r = rect(12, 20, center: [0, 40]) + rect(11, 20, center: [-33.5, 40]) + rect(11, 20, center: [33.5, 40]) }
  chan = extrude(c, 25)
  // Lỗ ép ren đồng M4
  sketch l on xz(55) { r = repeat(circle(d: 5.6), at: [[0, 40], [-33.5, 40], [33.5, 40]]) }
  lo = cut(l, depth: 18, both: true)''')
w("ke_dai_oc","Ke đai ốc nâng",bent("laser then bend then drill")+'''
  // Gốc ở trục quay, z = 0 là tâm lá càng
  sketch v on yz(15.5) { r = polygon([[-49, 105], [-16, 105], [-16, 109], [-45, 109], [-45, 133], [-49, 133]]) }
  than = extrude(v, 22.5)
  lo_giua = hole(than.top.near([26, -28, 109]), at: [26, -28], d: 10.6)
  lo_dai_oc = hole(than.top.near([26, -20, 109]), at: ring(center: [26, -28], d: 16, count: 4, start: 45 deg), d: 3.4)
  sketch l on xz(49) { r = repeat(circle(d: 3.4), at: [[33, 114], [33, 128]]) }
  lo_tam = cut(l, depth: 12, both: true)''')
w("ke_bam_cong_tac","Ke bấm công tắc nâng",bent("laser then bend then drill")+'''
  // Gốc ở trục quay, z = 0 là tâm lá càng
  sketch v on yz(-38) { r = polygon([[-49, 105], [-18, 105], [-18, 108], [-46, 108], [-46, 131], [-49, 131]]) }
  than = extrude(v, 9.5)
  sketch l on xz(49) { r = repeat(circle(d: 3.4), at: [[-33.2, 114], [-33.2, 125]]) }
  lo_tam = cut(l, depth: 8, both: true)''')
w("ga_camera","Đế camera",PET+'''
  // Bắt mặt trước tấm xe nâng, hai tai ôm hai đầu camera. Nới hai vít M3 ở tai để chỉnh góc nhìn lên xuống
  sketch b on xz(55) { r = rect(109, 17, center: [0, 124.5], corner: 2) }
  de = extrude(b, 4)
  sketch t on yz(50.5) { r = polygon([[-59, 116], [-52, 116], [-52, 158], [-69, 158], [-69, 134]], corner: 2) }
  tai_phai = extrude(t, 4)
  tai_trai = mirror(tai_phai, across: yz)
  lo = hole(de.front, at: [[-24, 128], [24, 128]], d: 4, depth: 3.6)
  lo_chot = hole(tai_phai.right, at: [-61, 152], d: 3.4)
  ''')
w("kep_camera","Tấm kẹp camera",PET+'''
  // Áp lưng camera, nghiêng xuống 15 độ. Khoét giữa cho ray trụ, hai má bên ép ren đồng M3 làm trục chỉnh góc
  frame lung = place(origin: [0, -48.926, 155.235], z: [0, 0.9659258, 0.2588190], x: [1, 0, 0])
  sketch v on lung { r = rect(100, 24, corner: 1) - rect(30, 20, center: [0, 8.5]) }
  tuong = extrude(v, 3.4)
  sketch m on yz(46) { r = polygon([[-67, 146], [-55, 146], [-48, 148], [-48, 160], [-55, 158], [-67, 158]], corner: 1) }
  ma_phai = extrude(m, 4)
  ma_trai = mirror(ma_phai, across: yz)
  lo_cam = hole(lung, at: [[-22.5, 0], [22.5, 0]], d: 3.4)
  // Lỗ ép ren đồng M3
  lo_chot = hole(ma_phai.right, at: [-61, 152], d: 4)''')
w("ga_puly_x","Gá puly căng trục ngang",SOLID+'''
  // x, y theo robot, z từ sàn. Bắt mặt trong má hông phải bằng hai M5, hai tai đỡ chốt puly ở hai đầu. In úp mặt dưới nên lực kéo đai nằm trong lớp in
  sketch v on xy(32) { r = rect(8, 50, center: [161, -59.5], corner: 1) + rect(22, 7, center: [149, -50.8], corner: 1) + rect(22, 7, center: [149, -68.2], corner: 1) }
  than = extrude(v, 19)
  lo_ma = hole(than.left.near([157, -40, 42]), at: [[77.5, 42], [41.5, 42]], d: 5.4)
  lo_truc = hole(than.front.near([146, -71.7, 42]), at: [146, 42], d: 5)''')
w("ban_ma_day","Bản mã góc đáy",LAS()+'''
  // Bắt dưới góc thanh dọc đáy và thanh ngang sau (bên phải), để góc trong trống cho đuôi tay lướt ngang. x, y theo robot
  sketch v on xy { r = rect(60, 20, center: [160, 260], corner: 2) + rect(20, 34, center: [180, 253], corner: 2) }
  tam = extrude(v, 4)
  lo = hole(tam.top, at: [[180, 243], [180, 260], [159, 260], [138, 260]], d: 5.4)''')
HS=(14,86,158,230)
w("tam_hong_sau","Tấm hông khoang hàng",'''  material "5052-H32" (density: 2680 kg/m3)
  color "#5f646b"
  made by laser then coat
  or made by waterjet then coat
  or made by cnc_router
  param day: length = 2 in 1.5..3 "Bề dày"
  // Tấm chịu cắt thay thanh chéo. x = chiều dọc robot, y = chiều cao. Mép dưới khoét theo bánh để tháo tấm mà không phải tháo bánh
  sketch v on xy { r = rect(308, 241, center: [143, 120.5], corner: 2) - circle(d: 106, center: [244, -39.5]) }
  tam = extrude(v, day)
  // Khe gió dưới và trên cho mạch đặt bên trong. Tháo tấm này là tới được mọi mạch
  sketch thong_gio on tam.top { r = repeat(slot(from: [0, 0], to: [10, 22], width: 5), at: row(from: [36, 46], to: [244, 46], count: 13)) + repeat(slot(from: [0, 0], to: [10, 22], width: 5), at: row(from: [36, 190], to: [244, 190], count: 13)) }
  khe_gio = cut(thong_gio)
  lo_vit = hole(tam.top, at: ['''+", ".join(f"[{x}, {h}]" for x in(-1,289) for h in HS)+'''], d: 5.4)
  lo_vom = hole(tam.top, at: [[228, 27.5], [260, 27.5]], d: 5.4)''')
