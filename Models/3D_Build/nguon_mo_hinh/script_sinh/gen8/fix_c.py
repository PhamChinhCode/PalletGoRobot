s=open("gen_build.py",encoding="utf8").read()
def r(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
def step(title):  # tra ve (i,j) cua st("title...
    i=s.index('st("'+title); j=s.find('\nst("',i+5); k=s.find('\n# ----',i+5); e=s.find('\nimport wire',i+5); f=s.find('\nS+=',i+5); g=s.find('\nflex=',i+5); z=min(x for x in(j,k,e,f,g,len(s)) if x>0); return i,z
def cut(title):
    global s
    i,j=step(title); t=s[i:j]; s=s[:i]+s[j+1:]; return t
def put(title,new):
    global s
    i,j=step(title); s=s[:i]+new.strip("\n")+s[j:]
put("Lắp hai thanh ngang vào thanh dọc đáy",'''st("Lắp khung đáy","Thanh 540 là thanh dọc, thanh 340 là thanh ngang. Đáy chỉ có một thanh ngang ở đuôi xe, bằng mép sau thanh dọc; phía trước để trống cho tay trượt.\\nVặn hờ vít M5x12 đầu nấm vào hai đầu thanh ngang, luồn đầu vít vào rãnh trong của thanh dọc rồi siết qua lỗ 5 mm.\\nKẹp tạm một thanh gỗ 340 mm ở đầu trước cho hai thanh dọc song song tới khi lắp cụm dầm ray.",
 [a("khung.ngang[0]","khung.doc_day[1]","+x"),a("khung.doc_day[0]","khung.ngang[0]","+x"),a("khung.nap_dau","khung.doc_day[0]","-y",by="screw")],show=["khung.doc_day[1]"])''')
put("Dựng sáu cột 248 mm",'''st("Dựng bốn cột 248 mm","Luồn đầu vít ở chân cột vào rãnh trên của thanh dọc.\\nCột sau bằng mép thanh dọc; mép trước của cột trước cách đầu trước thanh dọc 230 mm. Phần mũi xe không có cột.\\nKiểm tra vuông bằng ê ke rồi siết từ dưới lên.",
 [a([f"khung.cot[{i}]" for i in range(2)],"khung.doc_day[0]","+z"),a([f"khung.cot[{i}]" for i in range(2,4)],"khung.doc_day[1]","+z")])''')
r('a(K(4,5,6,7,8),"khung.cot[1]"','a(K(4,5,6),"khung.cot[0]"'); r('a(K(13,14,15,16,17),"khung.cot[4]"','a(K(11,12,13),"khung.cot[2]"')
# thanh ngang tang
r('[a(["khung.ngang[2]","khung.ngang[3]"],"khung.cot[1]","+z"),a(K(0,1,9,10),"khung.ngang[2]"','[a(["khung.ngang[1]","khung.ngang[2]"],"khung.cot[0]","+z"),a(K(0,1,7,8),"khung.ngang[1]"')
r('[a("tang_1","khung.ngang[2]"','[a("tang_1","khung.ngang[1]"')
r('[a(["khung.ngang[4]","khung.ngang[5]"],"khung.cot[1]","+z"),a(K(2,3,11,12),"khung.ngang[4]","+z",by="screw"),a("tang_2","khung.ngang[4]"','[a(["khung.ngang[3]","khung.ngang[4]"],"khung.cot[0]","+z"),a(K(2,3,9,10),"khung.ngang[3]","+z",by="screw"),a("tang_2","khung.ngang[3]"')
r('"khung.chan_sau[1]"],"khung.ngang[3]"','"khung.chan_sau[1]"],"khung.ngang[2]"'); r('"khung.chan_sau[3]"],"khung.ngang[5]"','"khung.chan_sau[3]"],"khung.ngang[4]"')
put("Lắp giằng trước và nẹp nóc",'''st("Lắp nẹp nóc","Nóc không dùng nhôm: mỗi bên một nẹp in PETG-CF dài 311 mm, bắt hai vít M5x35 có long đen rộng 20 mm vào lỗ taro ở đỉnh cột. Vít sau bên phải là M5x30 đầu nấm, chìm dưới hộp nút dừng.\\nHai nẹp này che mép tấm hông và mang nút dừng, không phải tay nắm. Khi nhấc robot hãy nắm hai thanh dọc đáy, cần hai người.",
 [a("khung.nep_sau","khung.cot[0]","+z",by="screw"),a("khung.nep_sau_trai","khung.cot[2]","+z",by="screw")])''')
gio=cut("Bắt hai gờ chặn ở cửa khoang")
gio=gio.replace('Quay trụ sang ngang cho dễ với tới. Mỗi gờ','Mỗi gờ').replace('\\nLắp sau trụ để lúc hạ mâm không vướng.','').replace('khung.ngang[2]','khung.ngang[1]').replace('khung.ngang[4]','khung.ngang[3]').replace('"+x",by','"-y",by')
i=s.index('# ---- nóc'); s=s[:i]+gio.strip()+"\n"+s[i:]
pin=cut("Treo khay pin dưới bụng robot"); line=cut("Gắn ba thanh dò line")
line='''st("Gắn ba thanh dò line","Thanh trước bắt vào rãnh dưới của dầm ray trước, thanh sau bắt vào thanh ngang đáy, thanh dọc bắt dưới hai quai pin. Mỗi thanh có gá in 3D riêng.\\nMỗi mạch bốn vít M3x12 và đai ốc. Mắt dò quay xuống, cách sàn khoảng 6 mm; chỉnh khi robot đã đứng trên bánh.\\nGiắc quay vào giữa xe. Thanh sau xoay ngược thanh trước, nên thứ tự mắt trái phải bị đảo: sửa trong phần mềm.",
 [a("gam.line[0]","gam.ga_line_truoc","-z",by="screw"),a("gam.line[1]","gam.ga_line_sau","-z",by="screw"),a("gam.ga_line_truoc","ngang_tinh.dam[0]","-z",by="screw"),a("gam.ga_line_sau","khung.ngang[0]","-z",by="screw"),a("gam.line_doc","gam.ga_line_doc","-z",by="screw"),a("gam.ga_line_doc","gam.quai[1]","-z",by="screw")])'''
pin=pin.replace('Chưa nối giắc pin.','Chưa nối giắc pin. Lắp sau cụm tay trượt, vì tay đi sát phía trên pin (khe khoảng 3 mm): dây đai velcro phải phẳng, không để dây điện nằm trên pin.')
# doan truc ngang -> camera
i=s.index('# ---- trục ngang'); j=s.index('# ---- vỏ, bánh')
s=s[:i]+'''# ---- trục ngang, tay chữ L
st("Lắp cụm dầm ray trên bàn","Hai dầm 330 mm nối hai má hông: vít M5x12 xuyên má vào lỗ taro ở đầu dầm. Bắt hai ray MGN12 dài 270 lên dầm bằng vít M3x8 và đai ốc T M3.\\nLùa hai con trượt vào mỗi ray trước khi bắt má trái, giữ thanh nhựa đi kèm sát đầu ray để bi không rơi ra.\\nTim hai ray cách nhau 169 mm và phải song song, lệch không quá 0,1 mm.",
 [a("ngang_tinh.ma_treo[0]","ngang_tinh.dam[0]","+x",by="screw"),a("ngang_tinh.dam[1]","ngang_tinh.ma_treo[0]","-x",by="screw"),a("ngang_tinh.ray","ngang_tinh.dam[0]","+z",by="screw"),a("ngang.con_truot","ngang_tinh.ray[0]","-x"),
  a("ngang_tinh.ma_treo[1]","ngang_tinh.dam[0]","-x",by="screw")],show=["ngang_tinh.dam[0]"])
st("Lắp động cơ và puly trục ngang","Tất cả nằm ở mặt trước dầm trước. Bắt động cơ vào gá, đặt puly 16 răng, rồi bắt gá vào rãnh dầm bằng hai vít M5x10.\\nPuly căng có vòng bi, chốt 5 mm được đỡ cả hai đầu. Lồng đai kín 600 mm qua hai puly, kéo gá trong lỗ dài cho căng.\\nCông tắc gốc bắt vào mặt sau dầm trước.",
 [a("ngang_tinh.dc","ngang_tinh.ga_dc","-y",by="screw"),a("ngang_tinh.puly","ngang_tinh.dc","+y"),a("ngang_tinh.ga_dc","ngang_tinh.dam[0]","-y",by="screw"),
  a("ngang_tinh.puly_cang","ngang_tinh.ga_puly","+z"),a("ngang_tinh.chot","ngang_tinh.ga_puly","-y"),a("ngang_tinh.ga_puly","ngang_tinh.dam[0]","-y",by="screw"),a("ngang_tinh.dai","ngang_tinh.puly","+z"),
  a("ngang_tinh.cong_tac","ngang_tinh.ga_cong_tac","+z",by="screw"),a("ngang_tinh.ga_cong_tac","ngang_tinh.dam[0]","+y",by="screw")])
st("Lắp tấm xe ngang","Bắt động cơ kéo tay (thân 34 mm, lấy lại từ trục đẩy cũ) dưới tấm, đặt puly 20 răng.\\nHai trục nhỏ M3 mang ống đệm 7,8 mm và hai vòng bi 3x10x4 chồng nhau, làm con lăn dẫn đai.\\nBắt ụ chặn, dán đệm cao su 1 mm hai mặt; bắt công tắc gốc và kẹp đai ngang.\\nĐặt tấm lên bốn con trượt, 16 vít M3x8 đầu chìm. Đầu vít không được nhô vì tay lướt ngay phía trên.",
 [a("ngang.dc_tay","ngang.tam","-z",by="screw"),a("ngang.puly_tay","ngang.dc_tay","+z"),a("ngang.dem_lan","ngang.tam","+z"),a("ngang.con_lan","ngang.dem_lan[0]","+z",by="screw"),a("ngang.u_chan","ngang.tam","+z",by="screw"),
  a("ngang.kep","ngang.tam","-z",by="screw"),a("ngang.cong_tac","ngang.tam","+z",by="screw"),a("ngang.tam","ngang.con_truot","+z",by="screw")])
st("Ráp tay chữ L","Đặt hai nhôm 380 mm song song, tim cách nhau 92 mm. Bắt tấm mũi 6 mm vào mặt dưới bằng 12 vít M5x10 đầu chìm và đai ốc T.\\nBắt hai ray MGN9 dài 375 vào hai mặt ngoài bằng vít M3x8 và đai ốc T M3. Hai ray phải song song trong 0,05 mm: đo bằng thước cặp ở ba chỗ.\\nLùa hai con trượt MGN9H vào mỗi ray từ phía đuôi, rồi mới bắt tấm nối đuôi (hai vít M5x12 vào lỗ taro) để chặn chúng.",
 [a("tay.nhom","tay.mui","+z",by="screw"),a("tay.ray[0]","tay.nhom[0]","+x",by="screw"),a("tay.ray[1]","tay.nhom[1]","-x",by="screw"),a("ngang.truot_tay","tay.ray[0]","+y"),a("tay.duoi","tay.nhom[0]","+y",by="screw"),
  a(["tay.ga_day","tay.ga_day_trai"],"tay.duoi","-y",by="screw"),a("tay.kep_sau","tay.duoi","-y",by="screw"),a("tay.kep_truoc","tay.mui","+z",by="screw")],show=["tay.mui"])
st("Lắp ổ xoay và động cơ xoay lên mũi tay","Ổ con lăn chéo RU42 đặt giữa hai nhôm, sáu vít M3x12 đầu chìm từ dưới lên.\\nChốt chặn xoay: vít M5x40 từ dưới lên, ống thép 5x8 dài 29 mm và đai ốc.\\nĐộng cơ xoay phải là loại thân 28 mm: thân dày hơn sẽ chạm ray ngang. Bắt động cơ dưới tấm 3 mm, đặt puly 20 răng không vai (cao tối đa 7,4 mm, vít hãm khoan giữa rãnh răng), rồi đặt lên bốn cột đồng M3x10,5.\\nVít trong lỗ dài để hờ, căng đai sau.",
 [a("tay.o_xoay","tay.mui","+z",by="screw"),a("tay.chot_chan","tay.mui","+z",by="screw"),a("tay.cot_quay","tay.mui","+z",by="screw"),a("tay.dc_quay","tay.tam_dc","-z",by="screw"),a("tay.puly_nho","tay.dc_quay","+z"),a("tay.tam_dc","tay.cot_quay[0]","+z",by="screw"),
  a("tay.cong_tac","tay.ga_cong_tac","+z",by="screw"),a("tay.ga_cong_tac","tay.nhom[0]","+z",by="screw")])
st("Đặt tay lên xe ngang","Bắt mỗi ke L vào hai con trượt MGN9H bằng tám vít M3x10, rồi hạ cả tay xuống tấm xe ngang, tám vít M5x10.\\nĐẩy tay hết hành trình 192 mm trước khi siết: chỗ nào nặng thì nới ke bên đó cho tự lựa rồi siết lại.\\nLuồn đai GT2 hở: kẹp trước, con lăn, vòng qua puly, con lăn, kẹp sau.\\nThử hai đầu: tấm mũi phải chạm ụ khi thụt hết, tấm đuôi chạm ụ khi thò hết.",
 [a("ngang.ke_ray","ngang.truot_tay[0]","+x",by="screw"),a("ngang.ke_ray_trai","ngang.truot_tay[2]","-x",by="screw"),a("ngang.ke_ray","ngang.tam","+z",by="screw"),a(["ngang.dai_omega"],"ngang.puly_tay","+z"),a("tay.dai","tay.kep_truoc","+z")])
st("Treo cả cụm vào khung đáy","Đưa cụm từ dưới lên, cần hai người vì nặng khoảng 6 kg. Tay ở vị trí thụt hết, đuôi tay quay về phía sau.\\nMỗi má sáu vít M5x10 và đai ốc T vào rãnh trong của thanh dọc đáy. Tấm má này cũng làm cứng mũi xe, phải bắt đủ vít.\\nMặt dưới dầm phải cách sàn 20 mm. Đo cả bốn góc rồi mới siết.",
 [a("ngang_tinh.ma_treo[0]","khung.doc_day[0]","-z",by="screw")])
'''+pin.strip()+"\n"+line.strip()+'''
# ---- trụ
st("Ráp trụ lên tấm đế","Kéo tay ra hết cỡ trước để có chỗ làm.\\nTrụ 335 mm: vít M5x16 đầu chìm từ dưới tấm đế vào lỗ taro giữa trụ, thêm hai ke thấp ở bên trái và phía sau.\\nẤn một vòng bi 688 vào hốc trên tấm đế. Bắt ray MGN12 dài 333 lên mặt trước trụ.\\nKiểm tra vuông bằng ê ke: sai ở đây sẽ nhân lên ở mũi càng.",
 [a("tru.tru","tru.de","+z",by="screw"),a("tru.ke[0]","tru.de","-x",by="screw"),a("tru.ke[1]","tru.de","+y",by="screw"),a("tru.bi[0]","tru.de","+z",by="press"),a("tru.ray","tru.tru","-y",by="screw"),
  a("tru.cong_tac","tru.ga_cong_tac","-x",by="screw"),a("tru.ga_cong_tac","tru.de","+z",by="screw")],show=["tru.de"])
st("Lắp động cơ nâng ở chân trụ","Bắt ba cột đồng M3x15 vào mặt động cơ, bỏ trống góc nằm trên đường đai, đặt puly 20 răng lên trục rồi siết vít hãm.\\nĐặt cột lên tấm đế, ba vít M3 đầu nấm có long đen từ dưới lên qua ba lỗ dài, trục quay xuống. Chưa siết chặt.",
 [a("tru.cot_nang","tru.dc_nang","-z",by="screw"),a("tru.puly_nang","tru.dc_nang","-z"),a("tru.dc_nang","tru.de","+z",by="screw")])
st("Đặt trụ lên ổ xoay","Bắt puly mâm vào vành trong của ổ xoay bằng sáu vít M3x16 chìm. Quay tay phải nhẹ và không rơ.\\nLồng đai kín 260 mm quanh puly mâm và puly động cơ. Ở 0 độ, hốc kẹp nằm bên trái: ép đai vào hốc bằng miếng kẹp và một vít M3 đầu chìm xuyên đai.\\nHạ tấm đế cùng trụ xuống puly mâm, bốn vít M4x12 đầu chìm từ trên. Kéo động cơ xoay để căng đai rồi siết.\\nThử xoay từ 0 tới 180 độ: cánh tấm đế phải chạm chốt ở hai đầu, không chỗ nào quệt nhôm tay.",
 [a("tru.mam","tay.o_xoay","+z",by="screw"),a("tay.dai_quay","tay.puly_nho","+z"),a("tru.kep_quay","tru.mam","-x",by="screw"),a("tru.de","tru.mam","+z",by="screw")])
# ---- càng
st("Lắp hai lá càng vào tấm xe nâng","Bốn vít M4x10 đầu chìm bắt từ sau tấm 6 mm vào lỗ ren của lá càng. Không còn ray đẩy riêng: tay chữ L làm việc đó.\\nBắt cữ chặn pallet in 3D bằng ba vít M4x12 đầu chìm từ phía sau.\\nĐặt hai lá lên mặt phẳng: mũi phải bằng nhau và tim cách nhau 39 mm. Thử lọt vào cửa pallet.",
 [a("nang.la","nang.tam","-y",by="screw"),a("nang.cu_chan","nang.tam","-y",by="screw"),a("nang.dai_oc","nang.ke_dai_oc","+z",by="screw")],show=["nang.tam"])
st("Lùa xe nâng xuống trụ","Bắt con trượt MGN12H vào mặt sau tấm bằng bốn vít M3x10 đầu chìm, giữ nguyên thanh nhựa trong con trượt để bi không rơi. Bắt ke đai ốc và ke bấm công tắc cùng lúc, vì con trượt che đường tới vít.\\nÁp thanh nhựa vào đỉnh ray, lùa cả xe nâng xuống trụ.",
 [a("nang.truot_z","nang.tam","+y",by="screw"),a(["nang.ke_dai_oc","nang.ke_bam"],"nang.tam","+y",by="screw"),a("nang.tam","tru.ray","+z")])
st("Vặn vít me và lắp gối trên","Cắt vít me còn 338 mm, dũa vát đầu ren.\\nVặn vít me từ trên xuống qua đai ốc đồng. Trước khi cắm vào vòng bi ở đế, xỏ puly 20 răng đã lồng đai kín 160 mm.\\nẤn vòng bi 688 vào gối trên, bắt gối vào rãnh phải của trụ bằng hai vít M5x8 đầu chìm.\\nLồng đai qua puly động cơ, kéo động cơ cho căng rồi siết ba vít.\\nVít me phải là loại T8 bước 2, một đầu mối. Loại bước 8 thường gặp sẽ để xe tụt khi mất điện.",
 [a("tru.puly_vit","tru.bi[0]","+z"),a("tru.dai_nang","tru.puly_vit","+z"),a("tru.vit_me","tru.bi[0]","+z"),a("tru.bi[1]","tru.goi_tren","+z",by="press"),a("tru.goi_tren","tru.tru","+x",by="screw")])
st("Lắp camera phía trên càng","Đế camera bắt vào mặt trước tấm xe nâng bằng hai vít M4x10 đầu chìm từ phía sau.\\nCamera bắt hai vít M3 ở mặt sau vào tấm kẹp, rồi đặt tấm kẹp vào giữa hai tai. Nới hai vít M3 ở tai để chỉnh góc nhìn, ban đầu cúi 15 độ.\\nCamera quay cùng trụ nên luôn nhìn theo càng.",
 [a("nang.ga_camera","nang.tam","-y",by="screw"),a("nang.camera","nang.kep_camera","-y",by="screw"),a("nang.kep_camera","nang.ga_camera","-y",by="screw")])
st("Đi dây cho cụm di động","Dây chưa vẽ trên mô hình; chỗ dành sẵn là hai khe rộng 25 mm ở hai bên tay, cao 72 đến 86 mm so với sàn.\\nBên trái: dây dẹt silicone 12 lõi 26 AWG dựng cạnh, uốn thành chữ U bán kính 10 mm, cho động cơ xoay, động cơ nâng và hai công tắc. Bên phải: cáp USB mảnh, đường kính tối đa 3,5 mm.\\nĐầu tĩnh buộc vào hai khe ở mép sau tấm xe ngang, đầu động buộc vào gá ở đuôi tay. Mỗi vòng dài khoảng 190 mm, đủ cho 192 mm hành trình.\\nTừ đuôi, dây chạy trong rãnh nhôm ra mũi, rồi chừa một vòng lỏng quanh chân trụ cho 180 độ. Kéo tay và xoay bằng tay hết hành trình, dây không được căng hay kẹt.",show=["tay.ga_day","tay.ga_day_trai","tay.duoi","ngang.tam"])
'''+s[j:]
put("Bắt hai tấm hông trước và vòm bánh trước",'''st("Bắt vòm bánh trước","Mũi xe không còn cột và tấm hông, nên mỗi vòm bắt vào một giá nhôm bẻ góc bằng hai vít M5x12 và đai ốc, giá bắt lên mặt trên thanh dọc đáy bằng hai vít M5x8 và đai ốc T.\\nMép giá phải bo tròn, không để cạnh sắc.",
 [a("vo.vom[0]","vo.gia_vom","+x",by="screw"),a("vo.gia_vom","khung.doc_day[0]","+z",by="screw"),a("vo.vom[2]","vo.gia_vom_trai","-x",by="screw"),a("vo.gia_vom_trai","khung.doc_day[1]","+z",by="screw")])''')
r('a("hop_phai.de","khung.cot[1]"','a("hop_phai.de","khung.cot[0]"'); r('a("hop_trai.de","khung.cot[4]"','a("hop_trai.de","khung.cot[2]"')
put("Lắp nẹp mũi và nút dừng",'''st("Lắp nút dừng khẩn","Nút dừng khẩn nằm trên nẹp nóc bên phải, ngay trên cột sau: hai vít M3 vào ren đồng ép sẵn. Dùng tiếp điểm thường đóng.",
 [a("gam.dung_khan","khung.nep_sau","+z",by="screw")])''')
r('a("vo.hong_sau","khung.cot[1]"','a("vo.hong_sau","khung.cot[0]"'); r('a("vo.hong_sau_trai","khung.cot[4]"','a("vo.hong_sau_trai","khung.cot[2]"')
put("Đặt khóa an toàn trong phần mềm",'''st("Đặt khóa an toàn trong phần mềm","Càng: độ cao tính từ sàn tới giữa bề dày lá càng. Tay: 0 mm là thụt hết, 192 mm là thò hết.\\nXoay: chỉ khi tay thò từ 132 mm (không tải: 122 mm) và càng cao từ 156,5 mm. Xoay ở x = 0.\\nHạ càng dưới 65 mm: chỉ khi càng quay ra trước và tay thò từ 94 mm.\\nKhi càng quay vào khoang: cấm càng thấp dưới 131 mm. Chạy ngang chỉ khi tay thò từ 122 mm (có pallet: 132 mm).\\nCất vào khoang: x = 55 hoặc -55, càng ở 156,5 mm (tầng 1) hoặc 296,5 mm (tầng 2), thụt tay về 27 mm, hạ 25 mm đặt pallet xuống đai, thò tay ra 140 mm. Hai độ cao này chỉ được sai khoảng 1,5 mm.\\nKhi robot chạy nhanh: tay thụt hết, càng quay ra trước. Tay đang thò thì chạy chậm, dưới 0,3 m/s, và không leo gờ.\\nChạy thử không tải, giữ tay ngoài vùng càng.",show=["nang.la","tay.nhom"])''')
r('"ngang_tinh.dai","ngang.dai_quay","tru.dai_mam","tru.dai_nang","cang.dai","nang.dai_omega"]','"ngang_tinh.dai","tay.dai_quay","tru.dai_nang","tay.dai","ngang.dai_omega"]')
r('cột 248, thanh 330 và trụ 353 cả hai đầu','cột 248, dầm 330, tay 380 và trụ 335 cả hai đầu')
r('"size":["165 mm","15 mm"]','"size":["190 mm","15 mm"]')
r('tấm hông, khay mạch, cánh gá động cơ nâng.','tấm hông, má hông, khay mạch, tấm mũi tay, tấm đế trụ.')
r(''' {"name":"Nhựa PETG-CF, cuộn 1 kg"''',''' {"name":"Nhôm góc L 30 x 30 x 5 mm, thanh 500 mm","size":["500 mm","30 mm","30 mm"],"color":"#c9ccd1","pieces":["ke_ray.part"],"step":{"title":"Cắt nhôm góc cho hai ke đỡ tay","note":"Hai đoạn 182 mm. Hạ một cánh còn 24 mm, cánh kia còn 28 mm, phay hoặc dũa phẳng mặt bắt con trượt.","with":"hand"}},
 {"name":"Nhựa PETG-CF, cuộn 1 kg"''')
r('{"name":"Xích nhựa đi dây 10 x 10 mm, 1 m","count":2}','{"name":"Dây dẹt silicone 12 lõi 26 AWG, 2 m","note":"Cho hai động cơ và hai công tắc trên tay trượt","count":1},\n {"name":"Cáp USB-A sang USB-C loại mảnh, 1,5 m","note":"Đường kính tối đa 3,5 mm, chịu uốn. Thử truyền ảnh D435i trước khi lắp","count":1}')
r('"Vít M5x12 kèm đai ốc M5","note":"Vòm bánh vào tấm hông"','"Vít M5x12 kèm đai ốc M5","note":"Vòm bánh vào tấm hông và giá vòm"')
r('Nẹp nóc vào đỉnh cột","count":5','Nẹp nóc vào đỉnh cột","count":3')
r(''' {"name":"Ốc cấy nhiệt''',''' {"name":"Vít M5x10 và M5x16 đầu chìm","note":"Tấm mũi tay, chân trụ, gối trên vít me","count":18},
 {"name":"Vít M5x40 đầu chìm kèm đai ốc","note":"Chốt chặn xoay","count":1},
 {"name":"Tấm cao su dày 1 mm, 50 x 50 mm","note":"Dán hai mặt ụ chặn tay","count":1},
 {"name":"Ốc cấy nhiệt''')
r('"title":"Tháo','"title":"Tháo',0) if False else None
open("gen_build.py","w",encoding="utf8",newline="\n").write(s)
w=open("wire_steps.py",encoding="utf8").read()
def q(a,b):
    global w
    assert w.count(a)>=1,a[:80]; w=w.replace(a,b)
q('Cáp camera đi trong xích nhựa dọc trụ, chừa đủ dài cho góc quay 180 độ và hành trình nâng.','Cáp camera đi dọc trụ, vòng lỏng quanh chân trụ cho 180 độ, rồi theo tay chữ L về khe dây bên phải.')
q('"via":[[-140,-60,92],[-145,0,100],[-150,60,112]]','"via":[[0,-100,92],[85,60,80],[-150,150,112]]')
q('4 đẩy','4 kéo tay'); q('"ngang.dc_quay"','"tay.dc_quay"'); q('"nang.dc_e"','"ngang.dc_tay"')
q('Dây động cơ nâng quay theo mâm: chừa một vòng dây đủ cho góc quay 180 độ.','Dây động cơ xoay và động cơ nâng đi qua khe dây bên trái của tay trượt. Dây động cơ nâng còn quay theo trụ: chừa một vòng lỏng đủ cho 180 độ.')
q('LIM4 PE13: đẩy','LIM4 PE13: kéo tay')
q('(2,"ngang.cong_tac"),(3,"tru.cong_tac"),(6,"nang.cong_tac")','(2,"tay.cong_tac"),(3,"tru.cong_tac"),(6,"ngang.cong_tac")'); q('["ngang_tinh.cong_tac","ngang.cong_tac","tru.cong_tac","nang.cong_tac"]','["ngang_tinh.cong_tac","ngang.cong_tac","tru.cong_tac","tay.cong_tac"]')
open("wire_steps.py","w",encoding="utf8",newline="\n").write(w)
w=open("gen_tab.py",encoding="utf8").read()
q('đi trong xích nhựa dọc trụ, chừa dây cho góc quay 180 độ','đi dọc trụ rồi theo tay chữ L, chừa dây cho góc quay 180 độ và 192 mm hành trình tay')
q('nâng, đẩy','nâng, kéo tay'); q('LIM4 PE13 đẩy','LIM4 PE13 kéo tay')
q('"ngang.dc_quay","tru.dc_nang","nang.dc_e"','"tay.dc_quay","tru.dc_nang","ngang.dc_tay"')
q('"ngang.cong_tac","tru.cong_tac","nang.cong_tac"]','"tay.cong_tac","tru.cong_tac","ngang.cong_tac"]'); q('(2,"ngang.cong_tac"),(3,"tru.cong_tac"),(6,"nang.cong_tac")','(2,"tay.cong_tac"),(3,"tru.cong_tac"),(6,"ngang.cong_tac")')
q('"hide":["vo","cang","banh_a","banh_b"]','"hide":["vo","banh_a","banh_b"]')
open("gen_tab.py","w",encoding="utf8",newline="\n").write(w)
