import re,math
p="cad2-e50f/gen7/parts6.py"; s=open(p,encoding="utf8").read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:80]); s=s.replace(a,b)
def part(name,new):   # thay ca khoi w("name"...''')
    global s
    i=s.index(f'w("{name}"'); j=s.index("\nw(",i+5); k=s.find("\ndef ",i); k2=s.find("\n# ---",i); k3=s.find("\nBED[",i); k4=s.find("\nVIT4",i)
    j=min(x for x in(j,k,k2,k3,k4) if x>0); s=s[:i]+new.strip("\n")+s[j:]
R('"canh_dong_co_nang"]','"canh_dong_co_nang","tam_dc_quay"]')
part("ma_treo",'''w("ma_treo","Má hông đỡ tay",LAS()+\'\'\'
  // Bắt mặt trong thanh dọc đáy, mang hai dầm ray ngang. Mép trước dừng ngay sau động cơ bánh trước. y theo robot, z từ sàn
  // Cửa nhỏ giữa: bên trái cho đai trục ngang chui ra ngoài; bên phải hai lỗ cạnh cửa giữ gá puly
  sketch v on yz { r = polygon([[-130, 20], [70, 20], [70, 85], [-130, 85]], corner: 4) - rect(20, 22, center: [-59.5, 42], corner: 4) - rect(46, 26, center: [7, 43], corner: 6) }
  tam = extrude(v, 5)
  lo_doc = hole(tam.right, at: [[-120, 75], [-90, 75], [-55, 75], [0, 75], [55, 75]], d: 5.4)
  lo_dam = hole(tam.right, at: [[-115, 30], [54, 30]], d: 5.4)
  lo_puly = hole(tam.right, at: [[-77.5, 42], [-41.5, 42]], d: 5.4)\'\'\')''')
part("ga_dong_co_x",'''w("ga_dong_co_x","Gá động cơ trục ngang",bent("laser then bend then drill")+\'\'\'
  // x, y theo robot, z từ sàn. Nhôm chữ L bắt mặt ngoài thanh dọc đáy bên trái, động cơ nằm ngoài khung, sau bánh trước
  sketch v on xy(20) { r = polygon([[-190, 0], [-190, -49.5], [-192.5, -52], [-245, -52], [-245, -48], [-194, -48], [-194, 0]]) }
  than = extrude(v, 64)
  // Bốn lỗ dài cho động cơ trượt ra ngoài để căng đai
  sketch l on xz(48) { r = slot(from: [-216, 42], to: [-222, 42], width: 22.6) + repeat(slot(from: [2, 0], to: [-4, 0], width: 3.4), at: [[-233.5, 26.5], [-233.5, 57.5], [-202.5, 26.5], [-202.5, 57.5]]) }
  lo_dc = cut(l, depth: 10, both: true)
  sketch g on yz(-194) { r = repeat(circle(d: 5.4), at: [[-34, 75], [-8, 75]]) }
  lo_khung = cut(g, depth: 10, both: true)
  sketch n on xz(48) { r = repeat(circle(d: 2.5), at: [[-238, 69], [-206, 69]]) }
  lo_nap = cut(n, depth: 10, both: true)\'\'\')
w("nap_che_x","Nắp che puly ngang",PET+\'\'\'
  // Che puly và đai ở bên hông xe. x, y theo robot, z từ sàn; hở phía trong cho đai đi vào gầm
  sketch m on xz(72) { r = rect(50, 44, center: [-220, 42], corner: 3) + repeat(circle(d: 9), at: [[-238, 68.5], [-206, 68.5]]) + rect(9, 6, center: [-238, 65]) + rect(9, 6, center: [-206, 65]) }
  khoi = extrude(m, 20, down: true)
  sketch t on xz(70) { r = rect(60, 39, center: [-213, 42], corner: 2) }
  long = cut(t, depth: 18)
  lo = hole(khoi.front, at: [[-238, 69], [-206, 69]], d: 3.4)\'\'\')''')
R('BED["ga_dong_co_x"]="mat_ga.back"','BED["nap_che_x"]="khoi.front"')
part("tam_xe_ngang",'''w("tam_xe_ngang","Tấm xe ngang",LAS()+\'\'\'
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
  sketch kd on tam.top { r = repeat(rect(2, 5), at: [[-82, 62], [-75, 62], [82, 62], [75, 62]]) }
  khe_day = cut(kd)
  lo_cong_tac = hole(tam.top, at: [[-31.75, 9.5], [-22.25, 9.5]], d: 2.4)\'\'\')''')
part("ke_ray",'''w("ke_ray","Ke L đỡ con trượt tay",alu("machine")+\'\'\'
  // Nhôm góc 30x30x5, hạ còn 22 x 28. x, y theo robot (bên phải), z = 0 là mặt trên tấm xe ngang
  sketch v on xz(130) { r = polygon([[66, 0], [88, 0], [88, 5], [71, 5], [71, 28], [66, 28]]) }
  than = extrude(v, 173, down: true)
  lo_truot = hole(than.right.near([71, 0, 20]), at: [[-126, 10.5], [-110, 10.5], [-126, 25.5], [-110, 25.5], [14, 10.5], [30, 10.5], [14, 25.5], [30, 25.5]], d: 3.4)
  lo_de = hole(than.top.near([80, 0, 5]), at: [[80, -123], [80, -72], [80, -16], [80, 32]], d: 5.4)
  // Khuyết cho công tắc gốc trục ngang
  sketch n on xy { r = rect(20, 14, center: [84, -99], corner: 2) }
  khuyet = cut(n, depth: 12, both: true)\'\'\')''')
part("kep_dai_x",'''w("kep_dai_x","Kẹp đai trục ngang",PET+\'\'\'
  // z = 0 là mặt dưới tấm xe ngang, x và y theo robot
  sketch k on xy(-8) { r = rect(24, 20, center: [0, -66.3], corner: 1) }
  than = extrude(k, 8)
  // Khe răng giữ nhánh đai trên
  sketch khe on yz { r = rect(8.4, 1.4, center: [-59.5, -5.71]) }
  ranh = cut(khe, depth: 40, both: true)
  lo = hole(than.top, at: [[-8, -71.8], [8, -71.8]], d: 4, depth: 6.5)\'\'\')''')
part("tam_mui_tay",'''w("tam_mui_tay","Tấm mũi tay",LAS()+\'\'\'
  param day: length = 6 in 5..8 "Bề dày"
  // Gốc ở trục quay, y dương về đuôi xe. Bắt dưới hai nhôm 2020, đỡ ổ xoay RU42. Không còn gì treo dưới tấm này
  sketch v on xy { r = rect(107, 142, center: [0, 24], corner: 4) - rect(48, 18, center: [0, 73], corner: 4) }
  tam = extrude(v, day)
  lo_giua = hole(tam.top, at: [0, 0], d: 22)
  lo_nhom = hole(tam.bottom, at: [[-46, 34], [-46, 10], [-46, -14], [-46, -40], [-46, -64], [-46, -86], [46, 34], [46, 10], [46, -14], [46, -40], [46, -64], [46, -86]], d: 5.4, countersink_d: 10.4)
  lo_o_xoay = hole(tam.bottom, at: ring(center: [0, 0], d: 57, count: 6), d: 3.4, countersink_d: 6.5)
  lo_cong_tac = hole(tam.bottom, at: [[-15, -42], [-15, -54]], d: 3.4, countersink_d: 6.5)
  lo_kep = hole(tam.bottom, at: [[-21, -89.5], [-3, -89.5]], d: 3.4, countersink_d: 6.5)\'\'\')''')
i=s.index('w("tam_dc_quay"'); j=s.index("\ndef kep_tay",i); s=s[:i]+s[j+1:]
R("rect(168, 15, center: [0, 12.5], corner: 3)","rect(158, 15, center: [0, 12.5], corner: 3)")
R("at: [[-78.5, 14], [78.5, 14]], d: 3.4","at: [[-73.5, 14], [73.5, 14]], d: 3.4")
R("sketch v on yz(73) { r = polygon([[308","sketch v on yz(68) { r = polygon([[308"); R("near([78, 334, 14]), at: [-78.5, 14]","near([73, 334, 14]), at: [-73.5, 14]"); R("at: [[75.2, 314], [81.8, 314]]","at: [[70.2, 314], [76.8, 314]]")
part("ga_cong_tac_quay",'''w("ga_cong_tac_quay","Gá công tắc trục quay",PET+\'\'\'
  // Gốc ở trục quay, z = 0 là mặt trên tấm mũi. Trụ đứng giữa hai nhôm, công tắc nằm trên đỉnh, thấp hơn tấm đế trụ
  sketch v on xy { r = rect(14, 23, center: [-15, 48], corner: 1) }
  de = extrude(v, 22)
  lo = hole(de.bottom, at: [[-15, -42], [-15, -54]], d: 4, depth: 7)
  lo_m2 = hole(de.top, at: [[-13, 43.25], [-13, 52.75]], d: 1.8, depth: 8)\'\'\')''')
# --- truc quay kieu hanh tinh
i=s.index("VIT4="); j=s.index('w("kep_dai_quay"',i)
s=s[:i]+'''RMX,RMY=-53.5,26.5; GQ=math.degrees(math.atan2(RMY,RMX)); GK=78.0   # tam dong co quay tren de tru; huong kep dai tren vanh
pt=lambda r,a:f"[{r*math.cos(math.radians(a)):.3f}, {r*math.sin(math.radians(a)):.3f}]"
def pr(x,y,a): a=math.radians(a); return f"[{x*math.cos(a)-y*math.sin(a):.3f}, {x*math.sin(a)+y*math.cos(a):.3f}]"
w("puly_mam","Puly vành cố định",alu("machine")+f\'\'\'
  // Đứng yên trên vành ngoài ổ xoay, đai kín ôm quanh; động cơ trên đế trụ chạy vòng quanh vành này
  sketch g on xy {{ c = circle(r: 35) - circle(r: 22.5) }}
  go = extrude(g, 9.7)
  sketch v on xy(9.7) {{ c = circle(r: 34) - circle(r: 22.5) - polygon([{pr(31,-5.5,GK)}, {pr(37,-5.5,GK)}, {pr(37,5.5,GK)}, {pr(31,5.5,GK)}]) }}
  than = extrude(v, 6.3)
  // Hốc mặt dưới cho vấu của moay ơ chạy 180 độ, hai đầu hốc là cữ chặn cứng
  sketch h on xy {{ c = circle(r: 25.8) - path([0, 0], line({pt(40,191.8)}), arc({pt(40,348.2)}, through: {pt(40,270)}), line([0, 0])) }}
  hoc = cut(h, depth: 10.4, both: true)
  lo_o_xoay = hole(than.top, at: ring(center: [0, 0], d: 57, count: 6), d: 3.4, counterbore_d: 6.2, counterbore_depth: 9)
  frame huong = place(origin: [{34*math.cos(math.radians(GK)):.4f}, {34*math.sin(math.radians(GK)):.4f}, 13], z: [{math.cos(math.radians(GK)):.6f}, {math.sin(math.radians(GK)):.6f}, 0], x: [0, 0, 1])
  lo_kep = hole(huong, at: [0, 0], d: 2.5, depth: 10)\'\'\')
M4H=[(15*math.cos(math.radians(a)),15*math.sin(math.radians(a))) for a in(0,60,120,180)]
m4h="["+", ".join(f"[{x:.3f}, {y:.3f}]" for x,y in M4H)+"]"
w("moay_o","Moay ơ trụ quay",alu("machine")+f\'\'\'
  // Bắt vào vành trong ổ xoay, đội tấm đế trụ lên trên puly vành. Vấu nhỏ ở chân chạy trong hốc của puly vành
  sketch v on xy {{ c = circle(r: 21.5) - circle(d: 16) }}
  than = extrude(v, 17)
  sketch u on xy(0.6) {{ r = rect(10, 8, center: [20.2, 0]) }}
  vau = extrude(u, 4)
  lo_o_xoay = hole(than.top, at: ring(center: [0, 0], d: 28, count: 6, start: 30 deg), d: 3.4, counterbore_d: 6.2, counterbore_depth: 12)
  lo_de = hole(than.top, at: {m4h}, thread: "M4", depth: 9)\'\'\')
'''+s[j:]
R("_C=34.0,20/math.pi-.25,60.0","_C=34.0,20/math.pi-.25,math.hypot(RMX,RMY)")
i=s.index("pt=lambda r,a",s.index('w("dai_quay"')); j=s.index('w("goi_vit_tren"',i)
ux,uy=-0.8961,0.4439
s=s[:i]+'''w("tam_de_tru","Tấm đế trụ",alu("machine")+f\'\'\'
  param day: length = 6 in 5..10 "Bề dày"
  // Gốc ở trục quay. Mang trụ, vít me, động cơ nâng (phải) và động cơ quay (trái). Khuyết trước cho đầu dưới ray trụ
  sketch v on xy {{ r = circle(r: 37.5) + circle(r: 12.5, center: [26, -28]) + polygon([[0, 0], [38, -24], [72, 9], [50, 27]]) + rect(44, 44, center: [50, 27], corner: 4) + rect(44, 44, center: [{RMX}, {RMY}], corner: 4) + polygon([[0, 0], [-32, -18], [-75.5, 8.5], [-36, 48.5], [0, 37]]) + circle(d: 11, center: [-26, 42]) - rect(13, 14, center: [0, -43.1]) }}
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
  lo_cong_tac = hole(tam.top, at: [-23.5, -8], thread: "M3")\'\'\')
'''+s[j:]
# xe nang: ke dai oc va ke bam nang 5 mm
R("[[33, 109], [33, 124], [-33.2, 109], [-33.2, 120]]","[[33, 114], [33, 128], [-33.2, 114], [-33.2, 125]]")
R("polygon([[-49, 100], [-16, 100], [-16, 104], [-45, 104], [-45, 130], [-49, 130]])","polygon([[-49, 105], [-16, 105], [-16, 109], [-45, 109], [-45, 133], [-49, 133]])")
R("near([26, -28, 104])","near([26, -28, 109])"); R("near([26, -20, 104])","near([26, -20, 109])"); R("at: [[33, 109], [33, 124]]","at: [[33, 114], [33, 128]]")
R("polygon([[-49, 100], [-18, 100], [-18, 103], [-46, 103], [-46, 126], [-49, 126]])","polygon([[-49, 105], [-18, 105], [-18, 108], [-46, 108], [-46, 131], [-49, 131]])"); R("at: [[-33.2, 109], [-33.2, 120]]","at: [[-33.2, 114], [-33.2, 125]]")
part("ga_puly_x",'''w("ga_puly_x","Gá puly căng trục ngang",SOLID+\'\'\'
  // x, y theo robot, z từ sàn. Bắt mặt trong má hông phải bằng hai M5, hai tai đỡ chốt puly ở hai đầu. In úp mặt dưới nên lực kéo đai nằm trong lớp in
  sketch v on xy(32) { r = rect(8, 50, center: [161, -59.5], corner: 1) + rect(22, 7, center: [149, -50.8], corner: 1) + rect(22, 7, center: [149, -68.2], corner: 1) }
  than = extrude(v, 19)
  lo_ma = hole(than.left.near([157, -40, 42]), at: [[77.5, 42], [41.5, 42]], d: 5.4)
  lo_truc = hole(than.front.near([146, -71.7, 42]), at: [146, 42], d: 5)\'\'\')
w("ban_ma_day","Bản mã góc đáy",LAS()+\'\'\'
  // Bắt dưới góc thanh dọc đáy và thanh ngang sau (bên phải), để góc trong trống cho đuôi tay lướt ngang. x, y theo robot
  sketch v on xy { r = rect(60, 20, center: [160, 260], corner: 2) + rect(20, 34, center: [180, 253], corner: 2) }
  tam = extrude(v, 4)
  lo = hole(tam.top, at: [[180, 243], [180, 260], [159, 260], [138, 260]], d: 5.4)\'\'\')''')
R('ga_cong_tac_quay="de.bottom"','ga_cong_tac_quay="de.bottom",ga_puly_x="than.bottom"')
open(p,"w",encoding="utf8",newline="\n").write(s)
