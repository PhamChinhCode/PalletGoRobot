s=open("parts6.py",encoding="utf8").read()
def r(a,b,n=1):
    global s
    assert s.count(a)>=1,a[:70]
    s=s.replace(a,b)
r('"dai_mam","dai_quay",','"dai_mam",')
i=s.index('w("puly_mam"'); j=s.index('pt=lambda r,a')
s=s[:i]+'''VIT4=[(26*math.cos(math.radians(a)),26*math.sin(math.radians(a))) for a in(0,60,120,170)]
v4=lambda k:"["+", ".join(f"[{x:.3f}, {k*y:.3f}]" for x,y in VIT4)+"]"
w("puly_mam","Puly mâm quay",alu("machine")+f\'\'\'
  // Tiện liền: gờ dưới tì vành trong ổ xoay, vành ngoài là puly trơn. Đai kín quấn quanh và kẹp cứng một điểm trong hốc, đủ cho góc quay 180 độ
  sketch g on xy {{ c = circle(d: 38) - circle(d: 16) }}
  go = extrude(g, 1)
  sketch v on xy(1) {{ c = circle(r: 34) - circle(d: 16) - rect(6, 11, center: [-34, 0]) }}
  than = extrude(v, 9)
  lo_o_xoay = hole(than.top, at: ring(center: [0, 0], d: 28, count: 6, start: 30 deg), d: 3.4, counterbore_d: 6.2, counterbore_depth: 5)
  lo_de = hole(than.top, at: {v4(1)}, thread: "M4", depth: 8)
  sketch k on yz(-24) {{ c = circle(d: 2.5, center: [0, 6]) }}
  lo_kep = cut(k, depth: 9, down: true)\'\'\')
w("kep_dai_quay","Kẹp đai quay",alu("saw then drill")+\'\'\'
  // Ép đai vào hốc của puly mâm bằng một vít M3 đầu chìm xuyên đai. Nằm lọt trong vành nên không quệt nhôm tay
  sketch v on yz(-33.2) { r = rect(9.6, 8, center: [0, 5.5], corner: 1) }
  than = extrude(v, 1.7)
  lo = hole(than.left, at: [0, 6], d: 3.4, countersink_d: 6)\'\'\')
_a,_b,_C=34.0,20/math.pi-.25,60.0; _s=(_b-_a)/_C; _c=math.sqrt(1-_s*_s)
def _bao(t):
    A=_a+t;B=_b+t
    # truc doc: tam puly mam (0,0) -> dong co (0,60)
    return f"path([{A*_c:.3f}, {-A*_s:.3f}], line([{B*_c:.3f}, {_C-B*_s:.3f}]), arc([{-B*_c:.3f}, {_C-B*_s:.3f}], through: [0, {_C+B:.3f}]), line([{-A*_c:.3f}, {-A*_s:.3f}]), arc([{A*_c:.3f}, {-A*_s:.3f}], through: [0, {-A:.3f}]))"
w("dai_quay","Đai GT2 trục quay",f\'\'\'  material "Neoprene" (density: 1200 kg/m3)
  color "#5d6166"
  bought
  designation "Đai GT2 vòng kín 260 mm, bản 6"
  // rough: vẽ tròn liền ở chỗ hốc kẹp
  sketch v on xy {{ vong = {_bao(.9)} - {_bao(0)} }}
  than = extrude(v, 6)\'\'\')
'''+s[j:]
r('lo_puly = hole(tam.top, at: ring(center: [0, 0], d: 52, count: 4, start: 45 deg), d: 4.4','lo_puly = hole(tam.top, at: {v4(1)}, d: 4.4')
# cong tac quay
r('polygon([[37, -31], [56, -31], [72, -20], [72, 2.5], [52, 2.5], [52, -14], [37, -17]], corner: 1.5)','polygon([[37, -31], [56, -31], [72, -20], [72, 2.5], [52, 2.5], [52, -14], [45, -17]], corner: 1)')
r('polygon([[37, -31], [55.5, -31], [55.5, -17], [37, -17]], corner: 1)','polygon([[37, -31], [55.5, -31], [55.5, -17], [45, -17]], corner: 1)')
# ga dong co x
r('rect(80, 7, center: [-22, -18.5])','rect(80, 5.5, center: [-22, -19.25])'); r('rect(5, 20, center: [-24, -12])','rect(5, 11, center: [-24, -16.5])')
# camera
r('lo_chot = hole(tai_phai.right, at: [-61, 152], d: 4.3)','lo_chot = hole(tai_phai.right, at: [-61, 152], d: 3.4)'); r('lo_chot_2 = hole(tai_trai.left, at: [61, 152], d: 4.3)','')
r('Nới hai vít M4 ở tai','Nới hai vít M3 ở tai')
i=s.index('w("kep_camera"')
s=s[:i]+'''w("kep_camera","Tấm kẹp camera",PET+\'\'\'
  // Áp lưng camera, nghiêng xuống 15 độ. Khoét giữa cho ray trụ, hai má bên ép ren đồng M3 làm trục chỉnh góc
  frame lung = place(origin: [0, -48.926, 155.235], z: [0, 0.9659258, 0.2588190], x: [1, 0, 0])
  sketch v on lung { r = rect(100, 24, corner: 1) - rect(30, 20, center: [0, 8.5]) }
  tuong = extrude(v, 3.4)
  sketch m on yz(46) { r = polygon([[-67, 146], [-55, 146], [-48, 148], [-48, 160], [-55, 158], [-67, 158]], corner: 1) }
  ma_phai = extrude(m, 4)
  ma_trai = mirror(ma_phai, across: yz)
  lo_cam = hole(lung, at: [[-22.5, 0], [22.5, 0]], d: 3.4)
  // Lỗ ép ren đồng M3
  lo_chot = hole(ma_phai.right, at: [-61, 152], d: 4)\'\'\')
w("ga_puly_x","Gá puly căng trục ngang",PET+\'\'\'
  // Gốc ở trục puly; y = 0 áp vào mặt trước dầm ray trước, sàn chạy dưới nhánh đai dưới. Lỗ dài 8 mm để căng đai
  sketch t on xz { r = rect(34, 18, center: [29, -12], corner: 2) }
  tai = extrude(t, 5, down: true)
  sketch g on xz { r = rect(53, 4.3, center: [19.5, -18.85]) }
  san = extrude(g, 16.5, down: true)
  sketch m on xz(-12.5) { r = rect(16, 21, center: [0, -10.5]) + circle(d: 16) }
  ma = extrude(m, 4, down: true)
  sketch l on xz { r = slot(from: [24, -12], to: [32, -12], width: 5.4) }
  lo_dai = cut(l, depth: 6, down: true)
  lo_truc = hole(ma.back, at: [0, 0], d: 5)\'\'\')
HS=(14,86,158,230)
w("tam_hong_sau","Tấm hông khoang hàng",\'\'\'  material "5052-H32" (density: 2680 kg/m3)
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
  lo_vit = hole(tam.top, at: [\'\'\'+", ".join(f"[{x}, {h}]" for x in(-1,289) for h in HS)+\'\'\'], d: 5.4)
  lo_vom = hole(tam.top, at: [[228, 27.5], [260, 27.5]], d: 5.4)\'\'\')
'''
open("parts6.py","w",encoding="utf8",newline="\n").write(s)
