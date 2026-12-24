import os
D=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),"project")
AL="#c4c8cc"; BK="#585b60"; OR="#f0701e"; ST="#9ba1a7"
BED=dict(ga_dong_co_x="mat_ga.back",ga_puly_x="tai.front",kep_dai_x="than.left",ga_xe_nang="mat_truoc.front",dau_xe_nang="mat_dc.right",kep_dai_e="de.bottom",do_dai="mat.top",nep_noc_truoc="nua_tren.top",nep_noc_sau="nua_tren.top",nep_noc_sau_phai="nua_tren.top",khay_pin="day_khay.bottom",ga_line="tam.front",vom_banh="vach.bottom",mui_truoc="than.back",goi_truc_sau="than.right",ga_cong_tac="than.back",ga_cong_tac_day="than.left",ga_camera="ma.right",kep_camera="tuong.sides.near([0, -65.36, 68.93])")
def w(n,title,body):
    if n in BED: body=body.rstrip()+"\n  // Mặt đặt xuống bàn in\n  frame print_bed = place(%s, at: [0, 0])"%BED[n]
    open(f"{D}/{n}.part.txt","w",encoding="utf8",newline="\n").write('partdown 2\npart "%s" {\n%s\n  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n}\n'%(title,body.strip("\n")))
def alu(proc,ors=""): return f'  material "6061-T6"\n  color "{AL}"\n  made by {proc}\n{ors}'
def bent(proc,ors=""): return alu(proc,ors).replace('"6061-T6"','"5052-H32" (density: 2680 kg/m3, modulus: 70 GPa, yield: 193 MPa)')
PET=f'  material "PETG-CF" (density: 1250 kg/m3)\n  color "{BK}"\n  made by print(walls: 4, infill: 40)\n  or made by print(process: "SLS"), material "PA12"\n  or made by print(process: "MJF"), material "PA12"'
def bought(d,mat,col,mass=None): return f'  material {mat}\n  color "{col}"\n  bought\n  designation "{d}"'+(f'\n  mass {mass} g' if mass else '')
STEEL='"1018 steel"'
w("nhom_2020","Nhôm định hình 2020",'''
  material "6063-T5" (density: 2700 kg/m3, modulus: 69 GPa, yield: 145 MPa)
  color "#c4c8cc"
  made by saw then drill
  or made by "cut to length"
  designation "Nhôm định hình 2020 x {dai}"
  param dai: length = 340 in 20..600 "Chiều dài"
  // Biên dạng 20 x 20, rãnh 6 cho đai ốc chữ T M5, lỗ giữa 4.2 để taro M5
  // rough: góc lượn nhỏ trong rãnh được bỏ qua
  sketch bien_dang on xy {
    ngoai = rect(20, 20, corner: 1)
    ranh = spin(polygon([[-3.1, 10.5], [-3.1, 8.2], [-5.5, 8.2], [-5.5, 6.6], [-2.9, 4], [2.9, 4], [5.5, 6.6], [5.5, 8.2], [3.1, 8.2], [3.1, 10.5]]), count: 4)
    loi = circle(d: 4.2)
    mat_cat = ngoai - ranh - loi
  }
  than = extrude(bien_dang, dai)''')
w("ke_goc_2020","Ke góc nhôm 2020",bought("Ke góc đúc 2020 kèm 2 bu lông M5x8 + đai ốc T","\"6061-T6\"","#aeb3b8")+'''
  // Hai cánh 20 mm, một gân mỗi bên
  sketch canh on xz(-9) { l = polygon([[0, 0], [20, 0], [20, 4], [4, 4], [4, 20], [0, 20]]) }
  than = extrude(canh, 18)
  sketch gan_ben on xz(6.5) { g = polygon([[2, 2], [18, 2], [18, 4], [4, 18], [2, 18]]) }
  gan = extrude(gan_ben, 2.5)
  gan_doi = mirror(gan, across: xz)
  // Đầu bu lông M5
  sketch dau_1 on xy(3.5) { d = circle(d: 8.5, center: [12, 0]) }
  bu_long_1 = extrude(dau_1, 4)
  sketch dau_2 on yz(3.5) { d = circle(d: 8.5, center: [0, 12]) }
  bu_long_2 = extrude(dau_2, 4)''')
w("banh_mecanum","Bánh mecanum 101 mm (dùng lại)",bought("Bánh mecanum 101 mm, hốc lục giác 12 mm (robot cũ)",'"PA6" (density: 1150 kg/m3)',"#8d9298",190)+'''
  param d_banh: length = 101 "Đường kính lăn"
  // Hai má bánh
  sketch ma_ngoai on xy(21) { v = circle(d: 93) - circle(d: 7.9) - spin(circle(d: 13, center: [24, 0]), count: 6) }
  ma_1 = extrude(ma_ngoai, 3.1)
  sketch ma_trong on xy(-24.1) { v = circle(d: 93) - circle(d: 58) }
  ma_2 = extrude(ma_trong, 3.1)
  // Moay-ơ: mặt tựa ở z = -12.4, hốc lục giác 12 mm sâu 4.9, vít M3 từ phía ngoài
  sketch moay_a on xy(-12.4) { v = circle(d: 20) - polygon([[7.044, 0], [3.522, 6.1], [-3.522, 6.1], [-7.044, 0], [-3.522, -6.1], [3.522, -6.1]]) }
  moay_1 = extrude(moay_a, 4.9)
  sketch moay_b on xy(-7.5) { v = circle(d: 20) - circle(d: 4.5) }
  moay_2 = extrude(moay_b, 16.4)
  sketch moay_c on xy(8.9) { v = circle(d: 20) - circle(d: 7.9) }
  moay_3 = extrude(moay_c, 13.7)
  // Con lăn cao su nghiêng 45 độ, đo theo file cũ: 9 con lăn
  frame truc_lan = place(origin: [0, 39.5, 0], z: [0, 1, 0], x: [0.70710678, 0, 0.70710678])
  sketch bien_lan on truc_lan { b = path([-21, 0], line([-21, 7]), arc([21, 7], through: [0, 11]), line([21, 0])) }
  con_lan = revolve(bien_lan, axis: x)
  cac_con_lan = spin(con_lan, count: 9, about: z)
  sketch chot_lan on truc_lan { c = rect(64, 2, center: [0, 1]) }
  chot = revolve(chot_lan, axis: x)
  cac_chot = spin(chot, count: 9, about: z)
  color con_lan "#5d6166"
  color cac_con_lan "#5d6166"''')
w("dong_co_jgb37","Động cơ JGB37-520 (dùng lại)",bought("JGB37-520 có encoder (robot cũ)",STEEL,ST,160)+'''
  // Đo từ file STEP cũ: mặt bích z = 0, trục lệch 7 mm so với thân
  sketch hop_so on xy { v = circle(d: 37, center: [0, -7]) }
  hop = extrude(hop_so, 29, down: true)
  sketch than_dc on xy(-29) { v = circle(d: 35.8, center: [0, -7]) }
  than = extrude(than_dc, 28, down: true)
  sketch vai on xy { v = circle(d: 12) }
  vai_truc = extrude(vai, 6)
  sketch truc_ra on xy { v = circle(d: 6) - rect(6, 2, center: [0, 3.5]) }
  truc = extrude(truc_ra, 21.5)
  color than "#5d6166"''')
w("dong_co_ga25","Động cơ GA25-370 (dùng lại)",bought("GA25-370 có encoder (robot cũ)",STEEL,ST,100)+'''
  // Đo từ file STEP cũ: mặt bích z = 0, trục 4 mm dài 14
  sketch hop_so on xy { v = circle(d: 25) }
  hop = extrude(hop_so, 24, down: true)
  sketch than_dc on xy(-24) { v = circle(d: 24.4) }
  than = extrude(than_dc, 32, down: true)
  sketch vai on xy { v = circle(d: 7) }
  vai_truc = extrude(vai, 2.5)
  sketch truc_ra on xy { v = circle(d: 4) }
  truc = extrude(truc_ra, 14)
  color than "#5d6166"''')
w("nema17","Động cơ bước NEMA17",bought("NEMA17 1.8 độ, thân {than} mm, trục 5 dài {truc_dai} mm",'"1018 steel" (density: 3900 kg/m3)',"#5d6166")+'''
  param than: length = 40 in 20..60 "Chiều dài thân"
  param truc_dai: length = 24 in 10..30 "Chiều dài trục"
  // rough: khối lượng riêng hạ xuống để động cơ nặng đúng như hàng thật, khoảng 230 đến 280 g
  sketch than_v on xy { v = rect(42.3, 42.3, corner: 5) }
  lo = extrude(than_v, than, down: true)
  sketch nap on xy(-8) { v = rect(43, 43, corner: 5) - rect(42, 42, corner: 5) }
  sketch bich on xy { v = circle(d: 22) }
  go = extrude(bich, 2)
  sketch truc_v on xy { v = circle(d: 5) }
  truc = extrude(truc_v, truc_dai)
  vit = hole(lo.top, at: grid(center: [0, 0], count: [2, 2], step: [31, 31]), thread: "M3", depth: 4.5)
  color truc "#c4c8cc"'''.replace("  sketch nap on xy(-8) { v = rect(43, 43, corner: 5) - rect(42, 42, corner: 5) }\n",""))
w("ray_mgn","Ray trượt bi MGN",bought("Ray MGN{rong} x {dai}",STEEL,"#b4bac0")+'''
  param rong: length = 12 in 9..15 "Bề rộng ray"
  param cao: length = 8 in 5..10 "Chiều cao ray"
  param dai: length = 370 in 60..500 "Chiều dài"
  param buoc: length = 25 in 15..40 "Bước lỗ"
  param so_lo: count = 15 in 2..30 "Số lỗ"
  // Rãnh bi hai bên
  sketch tiet_dien on yz { v = rect(rong, cao, center: [0, cao / 2]) - circle(d: 2, center: [rong / 2, cao * 0.62]) - circle(d: 2, center: [-rong / 2, cao * 0.62]) }
  than = extrude(tiet_dien, dai, both: true)
  lo_vit = hole(than.top, at: row(from: [-(so_lo - 1) * buoc / 2, 0], to: [(so_lo - 1) * buoc / 2, 0], count: so_lo), d: 3.5, counterbore_d: 6, counterbore_depth: 3.5)''')
w("con_truot_mgn","Con trượt bi MGN-H",bought("Con trượt MGN{ray_rong}H",STEEL,"#a3a9b0")+'''
  param ray_rong: length = 12 in 9..15 "Cỡ ray"
  param rong: length = 27 in 15..40 "Bề rộng"
  param dai: length = 45.4 in 20..60 "Chiều dài"
  param cao: length = 13 in 8..20 "Cao tính từ đáy ray"
  param ho: length = 3 in 1..5 "Khe dưới"
  param lo_x: length = 20 "Bước lỗ dọc"
  param lo_y: length = 20 "Bước lỗ ngang"
  param cao_ray: length = 8 "Chiều cao ray"
  sketch tiet_dien on yz { v = rect(rong, cao - ho, center: [0, (cao + ho) / 2], corner: 0.8) - rect(ray_rong + 0.4, cao_ray + 0.3, center: [0, (cao_ray + 0.3) / 2]) }
  than = extrude(tiet_dien, dai, both: true)
  lo_vit = hole(than.top, at: grid(center: [0, 0], count: [2, 2], step: [lo_x, lo_y]), thread: "M3", depth: 3)
  // Hai nắp nhựa đầu con trượt
  color than.left "#f0701e"
  color than.right "#f0701e"''')
w("truc_tron","Trục thép tròn",'''  material "1018 steel"
  color "#c4c8cc"
  bought
  designation "Trục thép {d} x {dai}"
  param d: length = 12 in 3..20 "Đường kính"
  param dai: length = 80 in 10..500 "Chiều dài"
  sketch v on xy { c = circle(d: d) }
  than = extrude(v, dai)''')
w("vit_me_t8","Vít me T8 bước 2",'''  material "304 stainless"
  color "#b4bac0"
  bought
  designation "Vít me T8x2 (1 đầu mối, tự hãm) x {dai}"
  param dai: length = 363 in 50..500 "Chiều dài"
  // why: bước 2 mm để xe nâng không tự tụt khi mất điện hoặc dừng khẩn
  // rough: ren vẽ trơn, đường kính ngoài 8
  sketch v on xy { c = circle(d: 8) }
  than = extrude(v, dai)
  vat = chamfer(edges(than.top, than.sides), 0.8)''')
w("dai_oc_t8","Đai ốc đồng T8",bought("Đai ốc đồng T8x2 (1 đầu mối) mặt bích 22 mm",'"360 brass"',"#c9a24a")+'''
  // Mặt bích úp dưới tấm: z = 0 là mặt tì
  sketch bich_v on xy { v = circle(d: 22) - circle(d: 8.1) }
  bich = extrude(bich_v, 3.5, down: true)
  sketch co_v on xy { v = circle(d: 10.2) - circle(d: 8.1) }
  co = extrude(co_v, 1.5)
  co_duoi = extrude(co_v, 13.5, down: true)
  lo_vit = hole(bich.top, at: ring(center: [0, 0], d: 16, count: 4, start: 45 deg), d: 3.4)''')
w("vong_bi","Vòng bi",bought("Vòng bi {d_trong}x{d_ngoai}x{day}",STEEL,"#b4bac0")+'''
  param d_trong: length = 8 "Lỗ"
  param d_ngoai: length = 16 "Đường kính ngoài"
  param day: length = 5 "Bề dày"
  sketch v on xy { c = circle(d: d_ngoai) - circle(d: d_trong) }
  than = extrude(v, day)
  sketch r on than.top { c = circle(d: d_ngoai * 0.82 + 0.18 * d_trong) - circle(d: d_trong + 0.25 * (d_ngoai - d_trong)) }
  ranh = cut(r, depth: 0.3)''')
w("puly_gt2","Puly GT2",'''  material "6061-T6"
  color "#b4bac0"
  bought
  designation "Puly GT2 {rang} răng, lỗ {lo}, đai {ban}, dài {than_dai}"
  param rang: count = 20 in 14..80 "Số răng"
  param lo: length = 5 in 3..15 "Lỗ trục"
  param ban: length = 7 in 5..12 "Bề rộng lòng đai"
  param than_dai: length = 16 in 6..24 "Tổng chiều dài"
  let r_dinh = rang / pi - 0.25
  // rough: răng vẽ trơn ở đường kính đỉnh răng; dùng loại vành thấp để vành không cao hơn lưng đai
  sketch bien on xz { b = polygon([[lo / 2, 0], [r_dinh + 0.8, 0], [r_dinh + 0.8, 1], [r_dinh, 1], [r_dinh, 1 + ban], [r_dinh + 0.8, 1 + ban], [r_dinh + 0.8, than_dai], [lo / 2, than_dai]]) }
  than = revolve(bien, axis: y)''')
w("dai_vong","Đai GT2 vòng",'''  material "Neoprene" (density: 1200 kg/m3)
  color "#5d6166"
  bought
  designation "Đai GT2 vòng kín, bản {ban}, tâm {tam}"
  param rang_1: count = 20 in 14..80 "Số răng puly 1"
  param rang_2: count = 20 in 14..80 "Số răng puly 2"
  param tam: length = 100 in 10..500 "Khoảng cách tâm"
  param ban: length = 6 in 5..12 "Bản đai"
  let a = rang_1 / pi - 0.25
  let b = rang_2 / pi - 0.25
  let s = (b - a) / tam
  let c = sqrt(1 - s * s)
  // Bao tiếp tuyến ngoài của hai puly, dày 0.9
  let bao = formula(t, is: path([-(a + t) * s, (a + t) * c], line([tam - (b + t) * s, (b + t) * c]), arc([tam - (b + t) * s, -(b + t) * c], through: [tam + b + t, 0]), line([-(a + t) * s, -(a + t) * c]), arc([-(a + t) * s, (a + t) * c], through: [-(a + t), 0])))
  sketch v on xy { vong = bao(0.9) - bao(0) }
  than = extrude(v, ban)''')
w("dai_day_cang","Đai GT2 trục đẩy, nhánh thẳng",'''  material "Neoprene" (density: 1200 kg/m3)
  color "#5d6166"
  bought
  designation "Đai GT2 hở, bản 6 mm, cắt khoảng 300 mm"
  // Cùng một sợi với vòng omega trên xe nâng; nhánh này đi theo càng, hai đầu kẹp dưới ray
  // rough: vẽ liền qua chỗ đai vòng lên puly
  sketch v on yz(15.3) { d = rect(209, 0.9, center: [-0.5, 64]) }
  than = extrude(v, 6)''')
w("dai_omega","Đai GT2 trục đẩy, vòng qua puly",'''  material "Neoprene" (density: 1200 kg/m3)
  color "#5d6166"
  bought
  designation "Cùng sợi với đai trục đẩy, không mua thêm"
  // Phần đai vắt chữ omega, đứng yên theo xe nâng
  sketch v on yz(15.3) {
    d = stroke([-86.84, 65.12], arc([-84.6, 69.6], center: [-90.2, 69.6], way: ccw), line([-84.6, 98.5]), arc([-71.4, 98.5], center: [-78, 98.5], way: cw), line([-71.4, 69.6]), arc([-69.16, 65.12], center: [-65.8, 69.6], way: ccw), width: 0.9)
  }
  than = extrude(v, 6)''')
w("camera_d435i","Camera RealSense D435i",bought("Intel RealSense D435i",'"6061-T6"',"#b9bec4",72)+'''
  // Tâm thân ở gốc, ống kính nhìn về -Y
  sketch v on xz(-12.5) { r = rect(90, 25, corner: 12) }
  than = extrude(v, 25)
  sketch kinh on than.front { r = rect(82, 18, corner: 8.9) }
  mat_kinh = extrude(kinh, 0.4)
  sketch mat on mat_kinh.front { a = circle(d: 8, center: [-32, 0]) + circle(d: 8, center: [18, 0]) + circle(d: 7, center: [32, 0]) + circle(d: 6, center: [-12, 0]) }
  ong_kinh = extrude(mat, 0.4)
  lo_m3 = hole(than.back, at: [[-22.5, 0], [22.5, 0]], thread: "M3", depth: 4)
  color mat_kinh "#5a5d62"
  color ong_kinh "#7fa6c9"''')
w("jetson_orin_nano","Jetson Orin Nano Dev Kit",bought("NVIDIA Jetson Orin Nano Developer Kit",'"FR4" (density: 1850 kg/m3)',"#3f7d4e",176)+'''
  sketch chan_v on xy { c = repeat(circle(d: 5), at: grid(center: [0, 0], count: [2, 2], step: [90, 78])) }
  chan = extrude(chan_v, 6.5)
  sketch v on xy(6) { r = rect(103, 90.5, corner: 3) }
  bo = extrude(v, 1.6)
  // Tản nhiệt có quạt
  sketch t on bo.top { r = rect(69, 45, center: [-8, 8]) }
  tan_nhiet = extrude(t, 23)
  sketch k on tan_nhiet.top { r = repeat(rect(67, 1.6), at: row(from: [-8, -11], to: [-8, 27], count: 11)) }
  khe = cut(k, depth: 12)
  sketch q on bo.top { r = rect(16, 14, center: [40, -34]) + rect(30, 16, center: [8, -35]) + rect(16, 12, center: [-34, -36]) }
  cong = extrude(q, 13)
  color tan_nhiet "#8d9298"
  color cong "#c4c8cc"''')
w("mach_108x83","Mạch 108 x 83 (RobotControl)",'''  material "FR4" (density: 1850 kg/m3)
  color "#2f6fae"
  bought
  designation "Mạch RobotControl 108x83"
  mass 75 g
  sketch chan_v on xy { c = repeat(circle(d: 5), at: grid(center: [0, 0], count: [2, 2], step: [100, 75])) }
  chan = extrude(chan_v, 6.5)
  // Kích thước đo từ file PCB
  sketch v on xy(6) { r = rect(108, 83, corner: 3) }
  bo = extrude(v, 1.6)
  // rough: linh kiện chỉ là khối đại diện
  sketch dn on bo.top { r = repeat(rect(9, 10), at: row(from: [-44, -34], to: [30, -34], count: 7)) + repeat(rect(9, 10), at: row(from: [-44, 34], to: [30, 34], count: 7)) + rect(12, 22, center: [46, 0]) }
  dau_noi = extrude(dn, 10)
  sketch ic on bo.top { r = rect(16, 16, center: [-6, 0]) + rect(12, 12, center: [22, 6]) + rect(12, 12, center: [22, -10]) + rect(9, 9, center: [-32, 4]) }
  chip = extrude(ic, 4)
  color dau_noi "#e4e2d8"
  color chip "#5a5d62"''')
w("mach_minipid","MiniPID 2 động cơ",'''  material "FR4" (density: 1850 kg/m3)
  color "#2f6fae"
  bought
  designation "MiniPID 55x40"
  mass 25 g
  sketch chan_v on xy { c = repeat(circle(d: 4.5), at: grid(center: [0, 0], count: [2, 2], step: [48, 33])) }
  chan = extrude(chan_v, 6.5)
  sketch v on xy(6) { r = rect(55, 40, corner: 3) }
  bo = extrude(v, 1.6)
  sketch dn on bo.top { r = rect(10, 24, center: [-21, 0]) + rect(8, 12, center: [22, -8]) + rect(8, 12, center: [22, 8]) }
  dau_noi = extrude(dn, 10)
  sketch ic on bo.top { r = rect(12, 12, center: [2, 0]) }
  chip = extrude(ic, 4)
  color dau_noi "#58a06a"
  color chip "#5a5d62"''')
w("cum_tmc2209","Đế 4 driver TMC2209",'''  material "FR4" (density: 1850 kg/m3)
  color "#2f6fae"
  bought
  designation "4 x TMC2209 + đế cắm 100x60"
  mass 70 g
  sketch chan_v on xy { c = repeat(circle(d: 5), at: grid(center: [0, 0], count: [2, 2], step: [92, 52])) }
  chan = extrude(chan_v, 6.5)
  sketch v on xy(6) { r = rect(100, 60, corner: 3) }
  bo = extrude(v, 1.6)
  sketch dr on bo.top { r = repeat(rect(15.5, 20.5), at: row(from: [-36, 4], to: [36, 4], count: 4)) }
  driver = extrude(dr, 10)
  sketch tn on driver.top { r = repeat(rect(9, 9), at: row(from: [-36, 4], to: [36, 4], count: 4)) }
  tan_nhiet = extrude(tn, 8)
  sketch dn on bo.top { r = repeat(rect(12, 7), at: row(from: [-36, -22], to: [36, -22], count: 4)) }
  dau_noi = extrude(dn, 9)
  color tan_nhiet "#8d9298"
  color driver "#c0392b"
  color dau_noi "#e4e2d8"''')
w("pin_4s","Pin LiPo 4S",'''  material "LiPo" (density: 1900 kg/m3)
  color "#4f79b8"
  bought
  designation "Pin LiPo 4S 5200 mAh, khoảng 138x46x40"
  mass 480 g
  sketch v on xy { r = rect(138, 46, corner: 3) }
  than = extrude(v, 38)
  sketch nhan_v on than.top { r = rect(110, 34) }
  nhan = extrude(nhan_v, 0.3)
  color nhan "#f0701e"''')
w("nut_dung_khan","Nút dừng khẩn cấp",'''  material "ABS"
  color "#d8b52a"
  bought
  designation "Nút dừng khẩn 22 mm, tiếp điểm NC"
  mass 60 g
  sketch hop_v on xy { r = rect(44, 40, corner: 4) }
  hop = extrude(hop_v, 26)
  sketch co_v on hop.top { c = circle(d: 22) }
  co = extrude(co_v, 8)
  sketch dau_v on co.top { c = circle(d: 34) }
  dau = extrude(dau_v, 10)
  tron = fillet(edges(dau.top, dau.sides), 3)
  color dau "#cf2e26"
  color co "#5a5d62"''')
w("cam_bien_line","Cảm biến line 8 mắt",'''  material "FR4" (density: 1850 kg/m3)
  color "#2f6fae"
  bought
  designation "Thanh dò line 8 mắt + mạch F103, cột đệm {chan_cao}"
  mass 25 g
  param chan_cao: length = 5 in 2..20 "Chiều cao cột đệm"
  // Mắt dò quay xuống sàn, z = 0 là mặt dưới mạch
  sketch v on xy { r = rect(110, 20, corner: 2) }
  bo = extrude(v, 1.6)
  sketch m on bo.bottom { r = repeat(rect(4, 6), at: row(from: [-45.5, 0], to: [45.5, 0], count: 8)) }
  mat_do = extrude(m, 2.5)
  sketch c on bo.top { r = repeat(circle(d: 6), at: [[-32.5, 0], [32.5, 0]]) }
  cot = extrude(c, chan_cao)
  color mat_do "#5a5d62"''')
# ---------- chi tiet tu lam
w("ga_dong_co_banh","Tấm gá động cơ bánh",alu("laser then drill",'  or made by waterjet then drill\n  or made by machine')+'''
  param day: length = 4 in 2..6 "Bề dày"
  // Gốc ở trục bánh, mặt z = 0 tì vào nhôm khung
  sketch v on xy { r = rect(64, 62, center: [0, 4.2], corner: 5) }
  tam = extrude(v, day)
  // Trục lệch 7 mm so với hộp số. Chỉ dùng 3 vít M3 phía dưới của động cơ, lỗ rộng vì động cơ treo mềm trên đệm cao su
  lo_truc = hole(tam.top, at: [0, 0], d: 13)
  lo_dong_co = hole(tam.top, at: [[-13.42, -14.75], [13.42, -14.75], [0, -22.5]], d: 4.5)
  // Bốn vít M4x16 giữ gối đỡ ổ bi, đai ốc tự hãm phía động cơ
  lo_goi = hole(tam.top, at: [[-24, -5.5], [24, -5.5], [-24, 7.5], [24, 7.5]], d: 4.3)
  lo_khung = hole(tam.top, at: [[-22, 24.5], [0, 24.5], [22, 24.5]], d: 5.4)''')
w("ga_dong_co_x","Gá động cơ trục ngang",PET+'''
  // Gốc ở trục động cơ; mặt y = 0 áp vào lưng dầm X, thân lùi 20 mm chừa chỗ cho puly
  sketch m on xz(-20) { r = rect(46, 46, center: [0, 0], corner: 5) }
  mat_ga = extrude(m, 5, down: true)
  // Sàn chạy dưới nhánh đai dưới
  sketch t1 on xz { r = rect(6, 20, center: [-26, -12]) + rect(58, 5, center: [0, -12.5]) }
  tay = extrude(t1, 25, down: true)
  sketch noi on xz(-20) { r = rect(58, 20, center: [0, -12]) }
  ban_noi = extrude(noi, 5, down: true)
  // Tai bắt vào rãnh dầm bằng M5
  sketch tai_v on xz { r = rect(18, 20, center: [-38, -12], corner: 2) + rect(16, 20, center: [34, -12], corner: 2) }
  tai = extrude(tai_v, 5, down: true)
  lo_tai = hole(tai.front, at: [[-39, -12], [36.5, -12]], d: 5.4)
  lo_giua = hole(mat_ga.back, at: [0, 0], d: 23)
  lo_dc = hole(mat_ga.back, at: grid(center: [0, 0], count: [2, 2], step: [31, 31]), d: 3.4)''')
w("ga_puly_x","Gá puly căng trục ngang",PET+'''
  // Gốc ở trục puly; bắt vào lưng dầm X, lỗ dài 8 mm để căng đai
  sketch t on xz { r = rect(34, 18, center: [15, -12], corner: 3) }
  tai = extrude(t, 4, down: true)
  sketch g on xz { r = rect(16, 18, center: [24, -12], corner: 2) }
  khoi = extrude(g, 15.5, down: true)
  sketch m on xz(-12.5) { r = rect(38, 18, center: [13, -12], corner: 3) + rect(16, 14, center: [0, -5]) + circle(d: 16) }
  ma = extrude(m, 4, down: true)
  sketch l on xz { r = slot(from: [21, -12], to: [27, -12], width: 5.4) }
  lo_dai = cut(l)
  lo_truc = hole(ma.back, at: [0, 0], d: 5)''')
w("tam_xe_nang","Tấm xe nâng",alu("laser then drill",'  or made by waterjet then drill\n  or made by machine')+'''
  param day: length = 5 in 4..8 "Bề dày"
  // Gốc ở trục quay, z = 0 là mặt dưới tấm
  sketch v on xy {
    bao = polygon([[-43, -98], [43, -98], [43, 80], [28, 93], [-28, 93], [-43, 80]], corner: 3)
    cua_tru = rect(28.6, 38, center: [0, 41], corner: 2)
    khe_dai = rect(14.5, 42, center: [15.75, -78], corner: 0)
    nhe = rect(30, 44, center: [0, -20], corner: 6)
    t = bao - cua_tru - khe_dai - nhe
  }
  tam = extrude(v, day)
  // Hai con trượt MGN9H của trục đẩy
  lo_mgn9 = hole(tam.top, at: grid(center: [-33, -77], count: [2, 2], step: [15, 16]) + grid(center: [33, -77], count: [2, 2], step: [15, 16]), d: 3.4)
  lo_dai_oc_giua = hole(tam.top, at: [0, 78.5], d: 10.6)
  lo_dai_oc = hole(tam.top, at: ring(center: [0, 78.5], d: 16, count: 4, start: 45 deg), d: 3.4)
  lo_ga_z = hole(tam.top, at: [[-22, 32], [22, 32], [-22, 56], [22, 56]], d: 4.5)
  lo_cong_tac = hole(tam.top, at: [38.5, 70.5], d: 4.5)
  lo_dau_xe = hole(tam.top, at: [[-18, -48], [4, -48]], d: 4.5)''')
w("ga_xe_nang","Gá xe nâng trên ray đứng",PET.replace("walls: 4, infill: 40","walls: 6, infill: 100")+'''
  param day: length = 12 in 10..14 "Bề dày mặt bắt con trượt"
  // Hộp ôm trụ: mặt trước bắt con trượt MGN12H, hai má tam giác truyền mô-men xuống tấm xe
  sketch mt on xy { r = rect(60, day, center: [0, 23 - day / 2]) }
  mat_truoc = extrude(mt, 46)
  sketch ma_v on yz(24) { r = polygon([[11, 0], [66, 0], [66, 10], [36, 46], [11, 46]]) }
  ma_phai = extrude(ma_v, 7)
  ma_trai = mirror(ma_phai, across: yz)
  sketch de_v on xy { r = rect(14, 43, center: [21, 44.5]) + rect(14, 43, center: [-21, 44.5]) }
  de = extrude(de_v, 6)
  lo_truot = hole(mat_truoc.front, at: grid(center: [0, 15], count: [2, 2], step: [20, 20]), d: 3.4, counterbore_d: 6.5, counterbore_depth: 7)
  // Ren cấy M4 cho vít từ dưới tấm lên
  lo_de = hole(de.bottom, at: [[-22, -32], [22, -32], [-22, -56], [22, -56]], d: 5.6, depth: 5.2)''')
w("dau_xe_nang","Đầu xe: gá động cơ đẩy và camera",PET+'''
  // Gốc ở trục quay, z = 0 là mặt trên tấm xe. Mặt bên phải mang động cơ, kệ trên mang camera
  sketch mb on yz(9) { r = polygon([[-99, 2], [-99, 48.5], [-51.5, 48.5], [-51.5, 0], [-57, 0], [-57, 2]]) }
  mat_dc = extrude(mb, 5)
  // Lưỡi thò xuống khe tấm xe, mang hai con lăn dẫn đai
  sketch luoi_v on yz(9) { r = rect(37, 14, center: [-78, -3.4], corner: 3) }
  luoi = extrude(luoi_v, 5)
  sketch lg on yz(9) { r = rect(37, 10, center: [-78, 4]) }
  luoi_noi = extrude(lg, 5)
  sketch vs on xz(51.5) { r = rect(40, 48.5, center: [-6, 24.25]) }
  vach_sau = extrude(vs, 5)
  sketch ke_v on xy(45.5) { r = rect(40, 64, center: [-6, -67]) }
  ke = extrude(ke_v, 3)
  sketch chan_v on xy { r = rect(40, 18, center: [-6, -45], corner: 0) }
  chan = extrude(chan_v, 5)
  sketch gan_v on yz(-8) { r = polygon([[-53, 4], [-37, 4], [-53, 40]]) }
  gan = extrude(gan_v, 4)
  // Kệ mang đế camera chỉnh góc
  lo_ke = hole(ke.top, at: [[-14, -45], [2, -45]], thread: "M4")
  lo_giua = hole(mat_dc.right, at: [-78, 23.5], d: 22.6)
  lo_dc = hole(mat_dc.right, at: grid(center: [-78, 23.5], count: [2, 2], step: [31, 31]), d: 3.4)
  lo_lan = hole(mat_dc.right, at: [[-90.2, -5.4], [-65.8, -5.4]], d: 2.8)
  lo_chan = hole(chan.top, at: [[-18, -48], [4, -48]], d: 4.5)'''.replace("lo_lan = hole(mat_dc.right","lo_lan = hole(luoi.right").replace("[4, -48]], d: 4.5)","[4, -48]], d: 4.5)"))
w("lung_cang","Tấm lưng càng",bent("laser then bend then drill",'  or made by machine')+'''
  param day: length = 4 in 3..6 "Bề dày"
  // Gốc ở trục quay, z = 0 là tâm lá càng. Hai tai bẻ ra sau bắt dưới ray MGN9
  sketch v on xz(-21) { r = rect(80, 32, center: [0, 44], corner: 4) - rect(30, 12, center: [0, 44], corner: 5) }
  lung = extrude(v, day, down: true)
  sketch t on xy(60 - day) { r = rect(14, 41, center: [33, 41.5]) + rect(14, 41, center: [-33, 41.5]) }
  tai = extrude(t, day)
  lo_ray = hole(tai.top, at: [[-33, 29.5], [-33, 49.5], [33, 29.5], [33, 49.5]], d: 3.4)
  lo_cang = hole(lung.front, at: [[-19.5, 35], [-19.5, 51], [19.5, 35], [19.5, 51]], d: 4.5)''')
w("la_cang","Lá càng thép",'''  material "Mild steel" (density: 7850 kg/m3, modulus: 205 GPa, yield: 250 MPa)
  color "#f0701e"
  made by saw then bend then drill
  or made by laser then bend
  param rong: length = 15 in 10..20 "Bề rộng"
  param day: length = 5 in 3..6 "Bề dày"
  // Thép dẹt 15x5 bẻ L; cửa pallet 27 x 18 nên hở 6 mm mỗi bên. Mũi vát để tự dẫn vào cửa
  sketch v on yz(-rong / 2) { r = polygon([[-70, -0.8], [-60, -day / 2], [21, -day / 2], [21, 68], [16, 68], [16, day / 2], [-60, day / 2], [-70, 0.8]]) }
  than = extrude(v, rong)
  sketch mui on xy(10) { r = polygon([[-20, -71], [-4, -71], [-20, -55]]) + polygon([[20, -71], [4, -71], [20, -55]]) }
  vat_mui = cut(mui, depth: 20)
  lo_vit = hole(than.near([0, 16, 50]), at: [[0, 45], [0, 61]], thread: "M4")''')
w("kep_dai_e","Kẹp đầu đai trục đẩy",PET+'''
  // Bắt dưới đầu ray MGN9 bằng một vít M3, gốc ở lỗ ray, z = 0 là đáy ray
  param phia: count = 1 in -1..1 "Đầu trước -1, đầu sau 1"
  sketch de_v on xy(-4) { r = rect(9, 10, center: [0, phia * 6]) + rect(24, 7, center: [-8, phia * 10]) }
  de = extrude(de_v, 4)
  sketch kh on xy(-1) { r = rect(8, 7, center: [-14.5, phia * 10]) }
  khoi = extrude(kh, 9)
  sketch r_v on xz(20) { r = rect(6.6, 1.5, center: [-15, 4]) }
  ranh = cut(r_v)
  lo = hole(de.bottom, at: [0, -phia * 4], d: 3.2)''')
w("ma_giua","Má khoang giữa",alu("laser",'  or made by waterjet\n  or made by cnc_router')+'''
  // Trục x = 0 ở giữa bề dày, y theo robot, z = 0 là mặt đai
  sketch v on yz(-1.5) { r = polygon([[-38, -2], [-19, -2], [-19, -30], [249, -30], [249, -2], [268, -2], [268, 14], [-28, 14], [-38, 4]], corner: 1) }
  tam = extrude(v, 3)
  lo_truc_truoc = hole(tam.right, at: [-10, -7], d: 5.1)
  // Hai lỗ M3 bắt chung hai gối trục sau, mỗi làn một gối
  lo_goi = hole(tam.right, at: [[209, -9.5], [219.5, -11.5]], d: 3.4)
  lo_do_dai = hole(tam.right, at: [[20, -8], [100, -8], [140, -8]], d: 3.4)
  lo_ke = hole(tam.right, at: [238, -23], d: 5.4)
  lo_mat = hole(tam.right, at: [[8, 6], [196, 6]], d: 6)''')
w("ma_ngoai","Má khoang ngoài",alu("laser",'  or made by waterjet\n  or made by cnc_router')+'''
  // Giống má giữa, thêm chỗ bắt động cơ GA25
  sketch v on yz(-1.5) { r = polygon([[-38, -2], [-19, -2], [-19, -30], [249, -30], [249, -2], [268, -2], [268, 14], [-28, 14], [-38, 4]], corner: 1) }
  tam = extrude(v, 3)
  lo_truc_truoc = hole(tam.right, at: [-10, -7], d: 5.1)
  lo_bi_sau = hole(tam.right, at: [230, -7], d: 10)
  lo_do_dai = hole(tam.right, at: [[20, -8], [100, -8], [140, -8]], d: 3.4)
  lo_ke = hole(tam.right, at: [[-8, -23], [238, -23]], d: 5.4)
  lo_mat = hole(tam.right, at: [[8, 6], [196, 6]], d: 6)
  // Lỗ dài 4 mm để căng đai kéo
  sketch dc on yz(-5) { r = slot(from: [173, -17], to: [177, -17], width: 7.6) + slot(from: [173, -8.5], to: [177, -8.5], width: 3.4) + slot(from: [173, -25.5], to: [177, -25.5], width: 3.4) }
  lo_dc = cut(dc)''')
w("do_dai","Máng đỡ đai",PET+'''
  // Tâm làn x = 0, phía động cơ ở +x. Hai đường trượt đai dán băng PTFE 0.1 mm
  let day_dai = 0.9
  sketch v on xy(-day_dai) { r = polygon([[-52, 2], [52, 2], [52, 160], [45, 160], [45, 218], [-52, 218]]) - rect(46, 60, center: [0, 50], corner: 6) - rect(46, 60, center: [0, 130], corner: 6) }
  mat = extrude(v, 3, down: true)
  sketch th on xy(-day_dai) { r = rect(5, 158, center: [49.5, 81]) + rect(5, 158, center: [-49.5, 81]) + rect(4, 216, center: [27, 110]) + rect(4, 216, center: [-27, 110]) }
  gan_doc = extrude(th, 11, down: true)
  lo_phai = hole(gan_doc.right, at: [[20, -8], [100, -8], [140, -8]], d: 4, depth: 5)
  lo_trai = hole(gan_doc.left, at: [[-20, -8], [-100, -8], [-140, -8]], d: 4, depth: 5)''')
w("dai_treo_pin","Quai treo pin",bent("laser then bend then drill",'  or made by saw then bend then drill')+'''
  // Thanh 25 x 3 bẻ chữ U, bắt dưới hai thanh dọc
  sketch v on xz(-12.5) { r = stroke([[-189, 63.5], [-150, 63.5], [-150, 20.5], [150, 20.5], [150, 63.5], [189, 63.5]], width: 3) }
  than = extrude(v, 25)
  // Hai lỗ M4 giữ khay pin
  lo_khay = hole(than.top.near([0, 0, 22]), at: [[-65, 0], [65, 0]], d: 4.5)
  lo = hole(than.bottom.near([180, 0, 62]), at: [[-180, 0], [180, 0]], d: 5.4)
  // Lỗ M3 giữ thanh dò line dọc
  lo_line = hole(than.top.near([0, 0, 22]), at: [[112, -8], [112, 8]], d: 3.4)
  // Chân phải mang đế cầu chì tổng, sát đầu dây dương của pin
  sketch cc on yz(153) { r = repeat(circle(d: 3.4), at: [[0, 26], [0, 56]]) }
  lo_cau_chi = cut(cc, depth: 6)''')
w("khay_pin","Khay pin",PET+'''
  // Pin trượt ra từ bên hông giữa hai bánh; đai velcro luồn qua khe
  sketch v on xy { r = rect(150, 95, corner: 5) }
  day_khay = extrude(v, 3)
  sketch th on xy { r = rect(150, 3, center: [0, 26]) + rect(150, 3, center: [0, -26]) + rect(3, 52, center: [-73.5, 0]) }
  thanh = extrude(th, 26)
  sketch k on xy { r = repeat(rect(22, 4), at: [[-40, 32], [40, 32], [-40, -32], [40, -32]]) }
  khe_velcro = cut(k)
  lo = hole(day_khay.top.near([0, 40, 3]), at: [[-65, 40.5], [65, 40.5], [-65, -40.5], [65, -40.5]], d: 4.5)''')
w("ga_line","Gá cảm biến line",PET+'''
  // Bắt vào mặt thanh ngang đáy; z tính từ sàn, y = 0 là mặt thanh ngang
  sketch v on xz { r = polygon([[-30, 14], [30, 14], [30, 84], [18, 84], [10, 60], [-10, 60], [-18, 84], [-30, 84]], corner: 2) - rect(30, 26, center: [0, 38], corner: 5) }
  tam = extrude(v, 4, down: true)
  sketch c on xy(14) { r = rect(84, 20, center: [0, 10], corner: 2) }
  chan = extrude(c, 4)
  lo_khung = hole(tam.front, at: [[-24, 75], [24, 75]], d: 5.4)
  lo_mach = hole(chan.top, at: [[-32.5, 10], [32.5, 10]], d: 3.4)''')
def panel(n,t,wd,sau):
    # local x = along robot Y (0..wd), y = z above 90. Cot giua: hai tam cai rang luoc de deu bat trung ranh cot y = -30
    H=241; hs=(14,86,158,230); rc=lambda x0,x1,y0,y1: f"rect({x1-x0:g}, {y1-y0:g}, center: [{(x0+x1)/2:g}, {(y0+y1)/2:g}])"
    mine,other=((14,158),(86,230)) if sau else ((86,230),(14,158))
    if sau: tabs=[rc(-9,2,h-11,h+11) for h in mine]; cuts=[rc(-1,8,h-12,h+12.5) for h in other]; xa,xb,vb=-1,wd-8,(244,)
    else: tabs=[rc(wd-2,wd+9,h-11,h+11) for h in mine]; cuts=[rc(wd-8,wd+1,h-12,h+12.5) for h in other]; xa,xb,vb=wd+1,8,(40,)
    if not sau:
        x0,x1=22,wd-22
        for a,b in((44,112),(126,222)):
            cuts+=[f"polygon([[{x0}, {a}], [{x1-14}, {a}], [{x0}, {b-14}]], corner: 5)",f"polygon([[{x1}, {a+14}], [{x1}, {b}], [{x0+14}, {b}]], corner: 5)"]
    cuts.append(f"circle(d: 106, center: [{vb[0]}, -39.5])")
    v="" if not sau else """
  // Khe gió dưới và trên cho mạch đặt bên trong. Tháo tấm này là tới được mọi mạch
  sketch thong_gio on tam.top { r = repeat(slot(from: [0, 0], to: [10, 22], width: 5), at: row(from: [36, 46], to: [244, 46], count: 13)) + repeat(slot(from: [0, 0], to: [10, 22], width: 5), at: row(from: [36, 190], to: [244, 190], count: 13)) }
  khe_gio = cut(thong_gio)"""
    lo=", ".join(f"[{x:g}, {h}]" for x,k in((xa,mine),(xb,hs)) for h in k)
    vm=", ".join(f"[{c+d}, 27.5]" for c in vb for d in(-16,16))
    w(n,t,f'''  material "5052-H32" (density: 2680 kg/m3)
  color "#5f646b"
  made by laser then coat
  or made by waterjet then coat
  or made by cnc_router
  param day: length = 2 in 1.5..3 "Bề dày"
  // Tấm chịu cắt thay thanh chéo. x = chiều dọc robot, y = chiều cao. Mép ở cột giữa cài răng lược với tấm kia để mọi vít trúng rãnh cột. Mép dưới khoét theo bánh để tháo tấm mà không phải tháo bánh
  sketch v on xy {{ r = rect({wd}, {H}, center: [{wd/2:g}, {H/2:g}]) + {" + ".join(tabs)} - {" - ".join(cuts)} }}
  tam = extrude(v, day){v}
  lo_vit = hole(tam.top, at: [{lo}], d: 5.4)
  lo_vom = hole(tam.top, at: [{vm}], d: 5.4)''')
panel("tam_hong_sau","Tấm hông khoang hàng",297,True)
panel("tam_hong_truoc","Tấm hông vùng càng",237,False)
w("vom_banh","Vòm che bánh",PET+'''
  param r_trong: length = 55 in 53..60 "Bán kính trong"
  // Gốc ở tâm bánh, trục bánh theo z, y hướng lên. z = 0 là mặt áp tấm hông
  let g = 24 deg
  let quat = formula(r, is: path([r * cos(g), r * sin(g)], arc([-r * cos(g), r * sin(g)], through: [0, r])))
  sketch v on xy { r = quat(r_trong + 3) - quat(r_trong) }
  vo = extrude(v, 62)
  sketch t on xy { r = quat(r_trong + 3) & rect(140, 40, center: [0, 62]) + rect(50, 24, center: [0, 63], corner: 3) - circle(d: 104) }
  vach = extrude(t, 3)
  lo_vit = hole(vach.top, at: [[-16, 67], [16, 67]], d: 5.4)
  // Vạch cam nhận diện
  sketch s on xy(40) { r = quat(r_trong + 3.4) - quat(r_trong + 2) }
  vach_cam = extrude(s, 7)
  color vach_cam "#f0701e"''')
w("mui_truoc","Nẹp mũi",PET+'''
  // Ốp mặt trước dầm trên, chừa rãnh cho dải LED
  sketch v on yz { r = polygon([[0, -10], [-5, -7], [-5, 9], [0, 12]], corner: 1) }
  than = extrude(v, 330, both: true)
  sketch n on than.front { r = rect(250, 5, center: [0, 1], corner: 2.4) }
  dai_led = extrude(n, 0.8)
  lo = hole(than.front, at: [[-150, 1], [150, 1]], d: 5.4)
  color dai_led "#f0701e"''')
w("cam_bien_cua","Cảm biến quang khoang",'''  material "ABS"
  color "#5d6166"
  bought
  designation "Cảm biến hồng ngoại phản xạ loại nhỏ"
  mass 4 g
  sketch v on xy { r = rect(20, 12, corner: 1) }
  than = extrude(v, 7)''')
w("cong_tac","Công tắc hành trình",'''  material "ABS"
  color "#5d6166"
  bought
  designation "Công tắc hành trình KW12"
  mass 3 g
  sketch v on xy { r = rect(20, 6) }
  than = extrude(v, 10)
  lo = hole(than.front, at: [[-4.75, 3], [4.75, 3]], d: 2.4)
  sketch c on xz(3) { r = polygon([[-8, 9.5], [-7, 9.5], [-7, 10.4], [10, 13], [10, 13.4], [-8, 10.8]]) }
  can = extrude(c, 6, down: true)
  color can "#c4c8cc"''')

w("goi_truc_sau","Gối trục sau giữa hai làn",PET+'''
  // Theo trục robot; áp vào mặt má giữa ở x = 1.5. Mỗi làn có vòng bi riêng nên hai làn quay độc lập
  sketch v on yz(1.5) { r = polygon([[204, -14], [237, -14], [237, -0.8], [222.8, -0.8], [222.8, -4.6], [204, -4.6]], corner: 1) }
  than = extrude(v, 6.5)
  // Ổ vòng bi mở về phía má, gờ ngoài giữ vòng bi không trôi
  o_bi = hole(than.left, at: [-230, -7], d: 10.1, depth: 5)
  lo_truc = hole(than.right, at: [230, -7], d: 7.5)
  lo_vit = hole(than.right, at: [[209, -9.5], [219.5, -11.5]], d: 3.4, counterbore_d: 6.2, counterbore_depth: 3.2)''')
w("ke_khoang","Ke bắt má khoang",bent("laser then bend")+'''
  // Gốc ở góc má - thanh ngang, z = 0 là mặt đai. Lỗ cánh thanh ngang trúng tâm rãnh 2020
  sketch a on xz { r = rect(22, 27, center: [11, -16.5], corner: 1) }
  canh_ngang = extrude(a, 3, down: true)
  sketch b on yz { r = rect(22, 15.5, center: [11, -22.25], corner: 1) }
  canh_ma = extrude(b, 3)
  lo_ngang = hole(canh_ngang.front, at: [12, -12], d: 5.4)
  lo_ma = hole(canh_ma.right, at: [12, -23], d: 5.4)''')
w("ga_cong_tac","Gá công tắc trên nhôm 2020",PET+'''
  // Cùng hệ trục với công tắc; đầu kia bắt M5 vào rãnh nhôm
  sketch v on xz(3) { r = polygon([[-34, 0], [10, 0], [10, 9], [-34, 9]], corner: 1) }
  than = extrude(v, 3)
  lo_m5 = hole(than.front, at: [-26, 4.5], d: 5.4)
  lo_m2 = hole(than.front, at: [[-4.75, 3], [4.75, 3]], d: 2.4)''')
w("ga_cong_tac_day","Gá công tắc trục đẩy",PET+'''
  // Gốc ở trục quay, z = 0 là mặt trên tấm xe nâng; ôm mép tấm (lắp bản đối xứng ở mép phải)
  sketch v on yz(-47) { r = rect(12, 30, center: [70.5, -11]) }
  than = extrude(v, 3)
  sketch t on xy { r = rect(13, 12, center: [-40.5, 70.5]) }
  tai = extrude(t, 4)
  lo_m4 = hole(tai.top, at: [-38.5, 70.5], d: 4.5)
  lo_m2 = hole(than.left, at: [[-72.5, -20.25], [-72.5, -10.75]], d: 2.4)''')
w("ga_camera","Đế camera",PET+'''
  // Bắt trên kệ đầu xe. Nới hai vít M4 ở má để chỉnh góc nhìn lên xuống
  sketch d on xy(48.5) { r = rect(34, 20, center: [-3, -45]) }
  de = extrude(d, 4)
  sketch m on yz(10) { r = rect(20, 33, center: [-45, 65], corner: 3) + rect(20, 8, center: [-45, 52.5]) }
  ma = extrude(m, 4)
  lo_de = hole(de.top, at: [[-14, -45], [2, -45]], d: 4.5)
  lo_chot = hole(ma.right, at: [-45, 62], d: 4.3)
  sketch r_v on yz(10) { r = slot(from: [-47.5, 74], to: [-42.5, 74], width: 4.4) }
  ranh_goc = cut(r_v)''')
w("kep_camera","Tấm kẹp camera",PET+'''
  // Áp lưng camera, nghiêng xuống 15 độ; tai giữa bắt vào má đế
  sketch v on yz { r = polygon([[-62.51, 58.3], [-68.21, 79.55], [-64.35, 80.58], [-58.65, 59.33]]) }
  tuong = extrude(v, 60, both: true)
  sketch t on yz(6) { r = polygon([[-62.3, 60.2], [-38, 56], [-38, 80], [-66.3, 76.2]], corner: 0) }
  tai = extrude(t, 4)
  lo_chot = hole(tai.left, at: [[45, 62], [45, 74]], d: 4.3)
  frame lung_cam = place(origin: [0, -64, 71.25], z: [0, 0.9659258, 0.2588190], x: [1, 0, 0])
  lo_cam = hole(lung_cam, at: [[-22.5, 0], [22.5, 0]], d: 3.4)''')
w("mam_xoay","Ổ xoay con lăn chéo RU42",bought("Ổ con lăn chéo RU42, 20x70x12 mm",STEEL,"#aeb3b8")+'''
  // Chịu được cả lực đứng lẫn mô-men lật trong bề dày 12 mm. rough: hai vành vẽ liền
  sketch v on xy { c = circle(d: 70) - circle(d: 20) }
  than = extrude(v, 12)
  sketch k on than.top { c = circle(d: 46) - circle(d: 44) }
  khe = cut(k, depth: 0.5)
  lo_ngoai = hole(than.top, at: ring(center: [0, 0], d: 57, count: 6), thread: "M3", depth: 8)
  lo_trong = hole(than.top, at: ring(center: [0, 0], d: 28, count: 6, start: 30 deg), thread: "M3", depth: 8)''')
w("dem_mam","Đệm mâm xoay",alu("machine")+'''
  // Nối vành trong của ổ xoay lên mâm, chui qua lỗ tấm xe ngang
  sketch v on xy { c = circle(d: 38) - circle(d: 16) }
  than = extrude(v, 7)
  lo = hole(than.top, at: ring(center: [0, 0], d: 28, count: 6, start: 30 deg), d: 3.4)''')
w("ma_treo","Má treo dầm ngang",alu("laser then drill",'  or made by waterjet then drill\n  or made by machine')+'''
  // Bắt vào mặt trong thanh dọc đáy, giữ hai dầm thấp sát sàn. y theo robot, z từ sàn
  sketch v on yz { r = polygon([[-207, 20], [-94, 20], [-94, 85], [-207, 85]], corner: 4) - rect(48, 26, center: [-150.5, 45], corner: 6) }
  tam = extrude(v, 5)
  lo_doc = hole(tam.right, at: [[-195, 75], [-150, 75], [-106, 75]], d: 5.4)
  lo_dam = hole(tam.right, at: [[-196.5, 30], [-105, 30]], d: 5.4)''')
w("tam_xe_ngang","Tấm xe trượt ngang",alu("laser then drill",'  or made by waterjet then drill\n  or made by machine')+'''
  param day: length = 6 in 4..8 "Bề dày"
  // Gốc ở trục quay. Ổ xoay và động cơ quay đều treo dưới tấm
  sketch v on xy { r = polygon([[-70, -56], [95, -56], [95, 60], [70, 90], [18, 90], [18, 66], [-70, 66]], corner: 5) - rect(10, 40, center: [95, -41]) - rect(20, 10, center: [92, -55]) }
  tam = extrude(v, day)
  lo_mam = hole(tam.top, at: [0, 0], d: 41)
  lo_o_xoay = hole(tam.top, at: ring(center: [0, 0], d: 57, count: 6), d: 3.4, countersink_d: 6.5)
  // Bốn con trượt MGN12H
  lo_truot = hole(tam.top, at: grid(center: [-45, -41.5], count: [2, 2], step: [20, 20]) + grid(center: [45, -41.5], count: [2, 2], step: [20, 20]) + grid(center: [-45, 50], count: [2, 2], step: [20, 20]) + grid(center: [45, 50], count: [2, 2], step: [20, 20]), d: 3.4)
  lo_dc_giua = hole(tam.top, at: [72.4, 0], d: 22.6)
  // Lỗ dài để căng đai quay
  sketch l on xy { r = repeat(slot(from: [-1.5, 0], to: [1.5, 0], width: 3.4), at: grid(center: [72.4, 0], count: [2, 2], step: [31, 31])) }
  lo_dc = cut(l)
  lo_kep = hole(tam.top, at: [[26, 79], [38, 79]], d: 3.4)
  lo_cong_tac = hole(tam.top, at: [[37.6, 73.25], [37.6, 82.75]], d: 2.4)''')
w("tam_quay","Mâm quay",alu("laser then drill",'  or made by waterjet then drill\n  or made by machine')+'''
  param r_mam: length = 48 "Bán kính vành đai"
  // Đĩa tròn là puly trơn lớn: đai quấn quanh vành và kẹp ở hai cạnh đuôi, đủ cho góc quay 180 độ
  sketch v on xy { r = circle(r: r_mam) + rect(54, 90, center: [0, 45], corner: [0, 0, 8, 8]) }
  tam = extrude(v, 8)
  lo_o_xoay = hole(tam.top, at: ring(center: [0, 0], d: 28, count: 6, start: 30 deg), d: 3.4, countersink_d: 6.5)
  // Trụ bắt từ dưới lên, đầu vít chìm
  lo_tru = hole(tam.bottom, at: [0, -46], d: 5.4, countersink_d: 10.5)
  lo_ke = hole(tam.bottom, at: [[-20, -46], [20, -46]], d: 4.4, countersink_d: 8.6)
  lo_bi = hole(tam.top, at: [0, 78.5], d: 10, counterbore_d: 16, counterbore_depth: 5)
  // Ren M4 bắt cánh gá động cơ nâng
  lo_canh = hole(tam.top, at: [[-36, -10], [-34, 12], [-24, 28]], thread: "M4")''')
w("tam_dau_tru","Tấm đầu trụ nâng",alu("laser then drill",'  or made by waterjet then drill\n  or made by machine')+'''
  // Úp lên đỉnh trụ, vòng bi giữ đầu trên vít me
  sketch v on xy { r = rect(34, 58, center: [0, 64], corner: 5) }
  tam = extrude(v, 6)
  lo_tru = hole(tam.top, at: [0, 46], d: 5.4)
  lo_ke = hole(tam.top, at: [0, 66], d: 4.4)
  lo_bi = hole(tam.top, at: [0, 78.5], d: 10, counterbore_d: 16, counterbore_depth: 5)''')
w("ke_chan_tru","Ke thấp chân trụ",bent("laser then bend")+'''
  // Cao 22 mm để nằm lọt dưới xe nâng ở vị trí thấp nhất
  sketch v on xz(-10) { r = polygon([[0, 0], [17, 0], [17, 3], [3, 3], [3, 22], [0, 22]]) }
  than = extrude(v, 20)
  lo_chan = hole(than.top.near([12, 0, 3]), at: [10, 0], d: 4.4)
  lo_tru = hole(than.right.near([3, 0, 14]), at: [0, 13], d: 5.4)''')
w("kep_dai_x","Kẹp đai trục ngang",PET+'''
  // Gốc ở trục quay, z = 0 là mặt dưới tấm xe
  sketch k on yz(20) { r = polygon([[64, 0], [85, 0], [85, -8], [64, -8]]) }
  than = extrude(k, 24)
  // Khe răng giữ nhánh đai trên
  sketch khe on yz(20) { r = rect(9, 1.4, center: [68, -4.45]) }
  ranh = cut(khe)
  lo = hole(than.top, at: [[26, 79], [38, 79]], d: 4, depth: 6)''')
w("dai_quay","Đai GT2 trục quay, phía động cơ",'''  material "Neoprene" (density: 1200 kg/m3)
  color "#5d6166"
  bought
  designation "Đai GT2 hở, bản 6 mm, cắt khoảng 330 mm"
  // Tâm puly động cơ ở x = 72.4; phần quấn trên vành mâm vẽ riêng vì nó quay theo mâm
  sketch v on xy { d = stroke([36.1854, 33.7346], line([76.1986, 5.3559]), arc([76.1986, -5.3559], through: [78.9662, 0]), line([36.1854, -33.7346]), width: 0.9) }
  than = extrude(v, 6)''')
w("dai_mam","Đai GT2 trục quay, phía mâm",'''  material "Neoprene" (density: 1200 kg/m3)
  color "#5d6166"
  bought
  designation "Cùng sợi với đai trục quay, không mua thêm"
  // Quấn quanh vành mâm, hai đầu dừng ở hai cạnh đuôi mâm
  sketch v on xy { d = stroke([-27.6, 39.8201], arc([27.6, 39.8201], through: [0, -48.45]), width: 0.9) }
  than = extrude(v, 6)''')

w("giang_truoc","Tấm giằng trước",alu("laser then drill",'  or made by waterjet then drill\n  or made by machine')+'''
  // Mép dưới cao 329 để không che camera D435i khi càng nâng cao. Ốp mặt trước hai cột, z từ sàn. Không thay bằng nhôm 2020: đuôi ray càng quét tới y = -258
  sketch v on xz { r = polygon([[-190, 353], [-190, 261], [-170, 261], [-130, 329], [130, 329], [170, 261], [190, 261], [190, 353]], corner: 3) }
  tam = extrude(v, 4)
  lo_cot = hole(tam.front, at: [[-180, 271], [-180, 301], [-180, 327], [180, 271], [180, 301], [180, 327]], d: 5.4)
  lo_mui = hole(tam.front, at: [[-150, 340], [150, 340]], d: 5.4)''')

w("de_cau_chi","Đế cầu chì dẹt ATO",'''  material "ABS"
  color "#5a5d62"
  bought
  designation "Đế cầu chì dẹt ATO có nắp, bắt vít, cầu chì {tri_so} A"
  mass 18 g
  param tri_so: count = 25 "Trị số cầu chì"
  // Kích thước đại diện, đo lại hàng mua trước khi khoan
  sketch v on xy { r = rect(40, 22, corner: 3) }
  de = extrude(v, 12)
  sketch n on de.top { r = rect(20, 16, corner: 2) }
  nap = extrude(n, 7)
  lo = hole(de.top, at: [[-15, 0], [15, 0]], d: 3.4)
  color nap "#f0701e"''')
w("nguon_jetson","Bộ nguồn 12 V cho Jetson",'''  material "6061-T6"
  color "#8d9298"
  bought
  designation "Tăng giảm áp DC-DC 8-36 V ra 12 V 6 A, vỏ nhôm 74x74x32"
  mass 280 g
  sketch v on xy { r = rect(74, 74, corner: 3) }
  vo = extrude(v, 32)
  sketch k on vo.top { r = repeat(rect(70, 3), at: row(from: [0, -28], to: [0, 28], count: 8)) }
  khe = cut(k, depth: 6)''')
w("cong_tac_jetson","Công tắc nguồn Jetson",'''  material "ABS"
  color "#5a5d62"
  bought
  designation "Công tắc bập bênh tròn 20 mm, loại 12-24 V DC, từ 10 A"
  mass 12 g
  // z = 0 là mặt ngoài của tấm; thân thò vào trong
  sketch t on xy { c = circle(d: 19.8) }
  than = extrude(t, 25, down: true)
  sketch v on xy { c = circle(d: 23) }
  vanh = extrude(v, 2)
  sketch n on vanh.top { r = rect(9, 15, corner: 1) }
  can = extrude(n, 2.5)
  color can "#f0701e"''')

w("gio_chan","Gờ chặn cửa khoang",alu("laser then drill",'  or made by waterjet then drill\n  or made by machine')+'''
  param nho: length = 16 in 10..17 "Răng nhô trên mặt đai"
  // Ốp mặt trước thanh ngang; z = 0 là mặt đai. Răng tựa vào ba chân pallet, khe giữa răng cho lá càng đi qua
  // why: răng 16 mm giữ được pallet trong thử phanh, gờ 4,5 mm thì pallet trèo qua. Càng phải nhấc pallet 19 mm
  sketch v on xz { r = polygon([[-109, -20], [109, -20], [109, 4], [-109, 4]], corner: 1.5) + repeat(rect(16, nho + 10, center: [0, nho / 2 - 5], corner: 1.5), at: [[-55, 0], [55, 0]]) + repeat(rect(14, nho + 10, center: [0, nho / 2 - 5], corner: 1.5), at: [[-94, 0], [-16, 0], [16, 0], [94, 0]]) }
  tam = extrude(v, 3)
  lo = hole(tam.front, at: [[-80, -12], [0, -12], [80, -12]], d: 5.4)''')

w("chan_sau","Ke chặn cuối làn",alu("saw then drill")+'''
  // Nhôm góc L 40x20x2; gốc ở mặt trên thanh ngang sau, mép trước của thanh
  sketch v on yz(-45) { r = polygon([[0, 0], [20, 0], [20, 2], [2, 2], [2, 40], [0, 40]]) }
  than = extrude(v, 90)
  lo = hole(than.bottom, at: [[-30, -11], [30, -11]], d: 5.4)''')
# ===== phan them: dong co nang o chan tru, hop dien hai ben
w("canh_dong_co_nang","Cánh gá động cơ nâng",alu("laser then drill",'  or made by waterjet then drill\n  or made by machine')+'''
  // Bắt trên mặt mâm quay, giữ động cơ nâng sát bên trái trụ; bán kính quay nhỏ hơn mép trước robot
  sketch v on xy { r = polygon([[-15, 34], [-20, 20], [-23, 0], [-28, -18], [-45, -18], [-52, 8], [-60, 15], [-91.3, 15], [-91.3, 60.2], [-77.3, 60.2], [-50, 46], [-34, 34]], corner: 3) }
  tam = extrude(v, 5)
  // Động cơ bắt bằng ba vít đầu chìm từ dưới (góc thứ tư chừa cho đai), mặt dưới phẳng để lướt trên đai quay
  lo_cot = hole(tam.bottom, at: [[-84.8, -23], [-53.8, -23], [-84.8, -54]], d: 3.4, countersink_d: 6.5)
  lo_truc = hole(tam.top, at: [-69.3, 38.5], d: 10)
  // Lỗ dài 4 mm theo hướng đai để căng đai
  sketch l on xy { r = repeat(slot(from: [-1.7, -1], to: [1.7, 1], width: 4.5), at: [[-36, -10], [-34, 12], [-24, 28]]) }
  lo_mam = cut(l)''')
w("cot_m3","Cột lục giác M3",'''  material "360 brass"
  color "#c9a24a"
  bought
  designation "Cột đồng lục giác M3 x {dai}, một đầu ren ngoài"
  param dai: length = 16 in 5..60 "Chiều dài"
  sketch v on xy { r = ngon(6, across: 5.5) }
  than = extrude(v, dai)''')
w("ong_dem","Ống đệm trục",alu("machine")+'''
  param d_trong: length = 8 in 3..20 "Đường kính trong"
  param d_ngoai: length = 11 in 5..30 "Đường kính ngoài"
  param dai: length = 5.5 in 1..40 "Chiều dài"
  sketch v on xy { c = circle(d: d_ngoai) - circle(d: d_trong) }
  than = extrude(v, dai)''')
def g4(c,s): return ", ".join(f"[{c[0]+i*s[0]/2:g}, {c[1]+j*s[1]/2:g}]" for i in(-1,1) for j in(-1,1))
PW,F4=(-71,163),(45,163); FU=[(117.5,139.5),(117.5,181)]; MP=[(u,287) for u in(-90,-30,30,90)]
JE,TM,NG=(73,175.5),(31,281),(-26,162)
def khay(n,t,s,lo,extra=""):
    w(n,t,bent("laser then bend")+f'''
  // Gốc giữa hai cột, z = 0 là mặt quay vào khoang, y là cao độ tính từ sàn; hai cánh bẻ ra ngoài, bắt vào cột. Tấm hông là nắp
  // Khoét góc cho ke tầng 2, lỗ tròn cho động cơ GA25 tầng 2 thò qua
  sketch v on xy {{ r = rect(270, 193, center: [0, 214.5]) - rect(24, 33, center: [-123.2, 243]) - rect(24, 33, center: [123.2, 243]) - circle(d: 31, center: [{s*60}, 242]) }}
  tam = extrude(v, 2)
  sketch c1 on yz(-135) {{ r = polygon([[118, 0], [226.5, 0], [226.5, 14], [259.5, 14], [259.5, 0], [311, 0], [311, 67], [118, 67]]) }}
  canh_1 = extrude(c1, 2)
  sketch c2 on yz(133) {{ r = polygon([[118, 0], [226.5, 0], [226.5, 14], [259.5, 14], [259.5, 0], [311, 0], [311, 67], [118, 67]]) }}
  canh_2 = extrude(c2, 2)
  // Khoan suốt cả hai cánh
  lo_cot = hole(canh_1.left, at: [[-140, 58], [-210, 58], [-290, 58]], d: 5.4)
  // Lỗ 3.4 bắt cột đệm đỡ mạch
  lo_mach = hole(tam.top, at: [{lo}], d: 3.4)
  // Nút ở cánh phía đuôi xe
  sketch ln on yz({s*134}) {{ c = circle(d: {19.2 if s>0 else 20.2}, center: [215, 24]) }}
  lo_nut = cut(ln, depth: 4, both: true){extra}''')
khay("khay_mach_phai","Khay mạch phải",1,", ".join([g4(PW,(100,75)),g4(F4,(100,75))]+[g4(m,(48,33)) for m in MP]+[f"[{x}, {y-15}], [{x}, {y+15}]" for x,y in FU]))
khay("khay_mach_trai","Khay mạch trái",-1,", ".join([g4(JE,(90,78)),g4(TM,(92,52))]),'''
  // Bốn khe luồn dây rút giữ bộ nguồn Jetson
  sketch kr on tam.top { r = repeat(slot(from: [0, -5], to: [0, 5], width: 4), at: [[-68, 146], [-68, 178], [16, 146], [16, 178]]) }
  khe_day_rut = cut(kr)''')
def nep(n,t,y0,y1,rib,lap,vit,pad="",extra="",cb=""):
    w(n,t,PET.replace("walls: 4, infill: 40","walls: 6, infill: 100")+f'''
  // Gốc ở tâm cột (x), y theo robot, z = 0 là đỉnh cột. Gân dưới chui xuống giữa hai cột, mép ngoài phủ trên tấm hông nhưng không giữ tấm
  // Mối ghép chồng trên cột giữa (dưới 11, trên 7 mm), vít M5 xuyên cả hai miếng
  sketch v1 on xy {{ r = rect(27, {y1-y0-(30.2 if lap=="tren" else 0):g}, center: [1.5, {(y0+y1-(30.2 if lap=="tren" else 0))/2:g}]){pad} }}
  nua_duoi = extrude(v1, 11)
  sketch v2 on xy(11) {{ r = rect(27, {y1-y0-(30.2 if lap=="duoi" else 0):g}, center: [1.5, {(y0+y1+(30.2 if lap=="duoi" else 0))/2:g}]){pad} }}
  nua_tren = extrude(v2, 7)
  sketch g on xy(-20) {{ r = rect(14, {rib[1]-rib[0]}, center: [0, {(rib[0]+rib[1])/2:g}]) }}
  gan = extrude(g, 20)
  lo_vit = hole(nua_tren.top, at: [{vit}], d: 5.4{cb}){extra}''')
nep("nep_noc_truoc","Nẹp nóc trước",-270,-15,(-249,-46),"tren","[0, -260]","",
"\n  lo_giua = hole(nua_tren.top, at: [0, -30], d: 5.4)")
nep("nep_noc_sau","Nẹp nóc sau trái",-45,270,(-14,246),"duoi","[0, 260]","","\n  lo_giua = hole(nua_duoi.bottom, at: [0, 30], d: 5.4)")
nep("nep_noc_sau_phai","Nẹp nóc sau phải, đế nút dừng",-45,270,(-14,246),"duoi","[0, 260]"," + rect(49, 44, center: [-9.5, 248])","\n  lo_giua = hole(nua_duoi.bottom, at: [0, 30], d: 5.4)\n  // Lỗ ép ren đồng M3 giữ hộp nút dừng\n  lo_nut = hole(nua_tren.top, at: [[-26, 248], [6, 236]], d: 4, depth: 7)",", counterbore_d: 21, counterbore_depth: 5")
for q in("nep_noc_truoc","nep_noc_sau","nep_noc_sau_phai"): pass
w("nut_nguon","Nút nguồn chính, nối dài SW1",'''  material "304 stainless"
  color "#b4bac0"
  bought
  designation "Nút nhấn giữ (có chốt) kim loại 19 mm"
  mass 20 g
  // z = 0 là mặt ngoài của vách; thân thò vào trong
  sketch t on xy { c = circle(d: 18.8) }
  than = extrude(t, 24, down: true)
  sketch v on xy { c = circle(d: 23) }
  vanh = extrude(v, 2)
  sketch n on vanh.top { c = circle(d: 14) }
  nut = extrude(n, 1.5)''')
# ===== phan them: thanh do line 144 x 30 (mach cuoi cung) va gia do
w("cam_bien_line","Thanh dò line 9 mắt",'''  material "FR4" (density: 1850 kg/m3)
  color "#2f6fae"
  bought
  designation "Thanh dò line tự làm 9 mắt, mạch 144 x 30 mm"
  mass 22 g
  // Gốc giữa mép phía mắt dò, z = 0 là mặt dưới mạch quay xuống sàn
  sketch v on xy { r = rect(144, 30, center: [0, 15], corner: 2) }
  bo = extrude(v, 1.6)
  lo = hole(bo.top, at: [[-67, 5], [67, 5], [-67, 25], [67, 25]], d: 3.2)
  // Chín quang trở và chín LED trắng ở mặt dưới
  sketch m on xy { r = repeat(rect(5.1, 4.3), at: row(from: [-60, 6], to: [60, 6], count: 9)) }
  mat_do = extrude(m, 3, down: true)
  sketch l on xy { r = repeat(rect(3.5, 2.8), at: row(from: [-60, 13], to: [60, 13], count: 9)) }
  led = extrude(l, 2, down: true)
  // rough: chân xuyên lỗ và giắc theo kích thước ước lượng
  sketch h on xy { r = rect(7.5, 1.2, center: [-56.25, 20.7]) + rect(7.5, 1.2, center: [56.25, 20.7]) + rect(1.2, 10.2, center: [-11.5, 22.1]) }
  chan_han = extrude(h, 3, down: true)
  sketch g on bo.top { r = rect(12.5, 11.5, center: [-56.25, 24.25]) + rect(12.5, 11.5, center: [56.25, 24.25]) }
  giac = extrude(g, 7)
  sketch n on bo.top { r = rect(2.5, 10.2, center: [-11.5, 22.1]) }
  chan_nap = extrude(n, 9)
  sketch b on bo.top { r = repeat(rect(6, 6), at: [[36, 25.5], [44.9, 25.5]]) }
  nut = extrude(b, 4)
  color mat_do "#5a5d62"
  color led "#f4f4ee"
  color giac "#e4e2d8"''')
FOOT='''  sketch c on xy(15) { r = rect(144, 16, center: [0, 8], corner: 1) + rect(8.5, 30, center: [-67.75, 15], corner: 1) + rect(8.5, 30, center: [67.75, 15], corner: 1) }
  chan = extrude(c, 4)
  // Bốn chân đỡ sát lỗ mạch, chừa chỗ cho giắc và nút hiệu chỉnh
  sketch d on xy(15) { r = repeat(circle(d: 7), at: [[-67, 5], [67, 5], [-67, 25], [67, 25]]) }
  tru = extrude(d, 4.4, down: true)
  lo_mach = hole(chan.top, at: [[-67, 5], [67, 5], [-67, 25], [67, 25]], d: 3.4)
'''
w("ga_line","Gá thanh dò line",PET+'''
  // Bắt vào mặt thanh ngang đáy; z tính từ sàn, y = 0 là mặt thanh ngang
  sketch v on xz { r = polygon([[-30, 15], [30, 15], [30, 84], [18, 84], [10, 60], [-10, 60], [-18, 84], [-30, 84]], corner: 2) - rect(30, 26, center: [0, 38], corner: 5) }
  tam = extrude(v, 4, down: true)
'''+FOOT+'''  lo_khung = hole(tam.front, at: [[-24, 75], [24, 75]], d: 5.4)''')
BED["ga_line_doc"]="chan.top"
w("ga_line_doc","Gá thanh dò line dọc",PET+'''
  // Bắt dưới hai quai treo pin bằng bốn vít M3; z tính từ sàn
'''+FOOT+'''  lo_quai = hole(chan.top, at: [[-48.5, 8], [-32.5, 8], [32.5, 8], [48.5, 8]], d: 3.4)''')

w("goi_o_bi_banh","Gối đỡ ổ bi bánh",alu("machine")+"""
  param d_o: length = 26 "Lỗ lắp ổ 6803, dung sai H7"
  // Gốc ở trục bánh, cùng gốc với tấm gá. Mặt z = 4 tì vào tấm gá. Hai lỗ 26 H7 đồng tâm trong 0.03 mm
  sketch de on xy(4) { r = rect(58, 24, center: [0, 1.5], corner: 4) - circle(d: d_o) }
  mat_bich = extrude(de, 4)
  sketch ong_1 on xy(4) { c = circle(d: 31) - circle(d: d_o) }
  o_trong = extrude(ong_1, 7.8)
  // Gờ giữa 6.1 mm chặn vòng ngoài của hai ổ bi
  sketch ong_2 on xy(11.8) { c = circle(d: 31) - circle(d: 23) }
  go_giua = extrude(ong_2, 6.1)
  sketch ong_3 on xy(17.9) { c = circle(d: 31) - circle(d: d_o) }
  o_ngoai = extrude(ong_3, 5)
  // Lỗ luồn lục giác 2 mm để siết vít hãm M4 trên trục
  sketch lo_4 on yz(17) { c = circle(d: 5, center: [0, 14.85]) }
  lo_luc_giac = cut(lo_4, depth: 7)
  lo_vit = hole(mat_bich.top, at: [[-24, -5.5], [24, -5.5], [-24, 7.5], [24, 7.5]], d: 4.3)""")
w("truc_banh","Trục bánh",'''  material "1045 steel" (density: 7850 kg/m3, modulus: 205 GPa, yield: 310 MPa)
  color "#8b9097"
  made by machine
  param d_truc: length = 17 "Ngõng lắp ổ 6803, dung sai j6"
  // Gốc cùng gốc với tấm gá. Lỗ 6 H7 ôm trục động cơ, phần còn lại quay trên hai ổ 6803
  sketch n1 on xy(4.5) { c = circle(d: d_truc) - circle(d: 13) }
  than_1 = extrude(n1, 1.2)
  // Rãnh phe gài DIN 471 cỡ 17x1
  sketch n2 on xy(5.7) { c = circle(d: 16.2) - circle(d: 6) }
  ranh_1 = extrude(n2, 1.1)
  sketch n4 on xy(6.8) { c = circle(d: d_truc) - circle(d: 6) }
  than_2 = extrude(n4, 14.2)
  sketch n5 on xy(21) { c = circle(d: d_truc) - circle(d: 2.5) }
  than_3 = extrude(n5, 1.9)
  sketch vai on xy(22.9) { c = circle(d: 19) - circle(d: 2.5) }
  vai_truc = extrude(vai, 3.2)
  // Đầu lục giác 12 h9 vừa hốc trong bánh cũ
  sketch dau on xy(26.1) { h = polygon([[6.928, 0], [3.464, 6], [-3.464, 6], [-6.928, 0], [-3.464, -6], [3.464, -6]]) - circle(d: 2.5) }
  dau_luc_giac = extrude(dau, 4.9)
  // Lỗ giữa 2.5 mm taro M3 suốt 10 mm, cho vít M3x25 giữ bánh; M4 hướng tâm cho vít hãm
  sketch b3 on xz(9) { c = circle(d: 3.3, center: [0, 14.85]) }
  lo_ham = cut(b3, depth: 7)
  frame phe = place(origin: [0, 0, 5.8], z: [0, 0, 1], x: [1, 0, 0])
  frame banh = place(origin: [0, 0, 38.5], z: [0, 0, 1], x: [1, 0, 0])''')
w("phe_17","Phe gài trục 17",bought("Phe gài ngoài DIN 471 17x1",STEEL,"#6b7076")+"""
  sketch v on xy { c = circle(d: 23) - circle(d: 16.2) - rect(4, 8, center: [0, 10]) }
  than = extrude(v, 1)""")
w("dem_cao_su","Đệm cao su M3",bought("Vòng đệm silicone 3x7x1.5, độ cứng 60A",'"Silicone rubber" (density: 1200 kg/m3, modulus: 2.5 MPa, yield: 5 MPa)',"#2f3236")+"""
  sketch v on xy { c = circle(d: 7) - circle(d: 3.2) }
  than = extrude(v, 1.5)""")
