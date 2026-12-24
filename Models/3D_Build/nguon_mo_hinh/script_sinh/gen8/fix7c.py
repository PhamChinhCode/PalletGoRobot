p="gen7/gen_build.py"; s=open(p,encoding="utf8").read()
def R(a,b,n=1):
    global s
    assert s.count(a)==n,(s.count(a),a[:90]); s=s.replace(a,b)
def step(title,new):
    global s
    i=s.index(f'st("{title}"'); j=min(x for x in(s.find("\nst(",i),s.find("\n# ----",i),s.find("\nimport",i)) if x>0); s=s[:i]+new.strip("\n")+s[j:]
R("Thanh 540 là thanh dọc","Thanh 460 là thanh dọc")
R("cách đầu trước thanh dọc 230 mm","cách đầu trước thanh dọc 150 mm")
step("Bắt ke góc ở đáy",'''st("Bắt ke góc ở đáy","Dùng bu lông M5x8 và đai ốc chữ T đi kèm ke.\\nHai góc sau bắt thêm bản mã nhôm 4 mm từ dưới lên, mỗi bản bốn vít M5x8 và đai ốc T. Không bắt ke vào góc trong ở đó: đuôi tay sẽ lướt qua chỗ ấy.\\nĐo hai đường chéo của đáy, lệch quá 1 mm thì nới ra chỉnh lại.",
 [a(K(4,5),"khung.cot[0]","+z",by="screw",**{"with":"hex_key"}),a(K(10,11),"khung.cot[2]","+z",by="screw",**{"with":"hex_key"}),a("khung.ban_ma","khung.doc_day[0]","-z",by="screw"),a("khung.ban_ma_trai","khung.doc_day[1]","-z",by="screw")])''')
R("Trục bánh trước cách đầu trước thanh dọc 42 mm","Trục bánh trước cách đầu trước thanh dọc 38 mm"); R("trục bánh sau cách đầu sau 55 mm.","trục bánh sau cách đầu sau 55 mm; hai trục cách nhau 367 mm.")
R("a(K(0,1,7,8),","a(K(0,1,6,7),"); R("a(K(2,3,9,10),","a(K(2,3,8,9),")
R("hai ray MGN12 dài 270","hai ray MGN12 dài 300")
step("Lắp động cơ và puly trục ngang",'''st("Lắp puly căng và công tắc trục ngang","Puly trơn 16 răng có vòng bi, chốt 5 mm được đỡ cả hai đầu. Bắt gá vào má hông phải bằng hai vít M5x20 và đai ốc tự hãm.\\nĐặt sẵn đai kín 760 mm quanh puly, luồn đầu kia qua cửa nhỏ của má hông trái. Động cơ lắp sau, khi cụm đã treo vào khung.\\nCông tắc gốc bắt vào mặt sau dầm trước.",
 [a("ngang_tinh.puly_cang","ngang_tinh.ga_puly","-x"),a("ngang_tinh.chot","ngang_tinh.ga_puly","-y",by="press"),a("ngang_tinh.ga_puly","ngang_tinh.ma_treo[0]","-x",by="screw"),
  a("ngang_tinh.cong_tac","ngang_tinh.ga_cong_tac","+z",by="screw"),a("ngang_tinh.ga_cong_tac","ngang_tinh.dam[0]","+y",by="screw")])''')
R("Đặt tấm lên bốn con trượt, 16 vít M3x8 đầu chìm.","Kẹp đai giữ nhánh trên của đai 760 mm; để hờ, chỉnh cho tấm vuông rồi mới siết.\\nĐặt tấm lên bốn con trượt, 16 vít M3x8 đầu chìm.")
step("Lắp ổ xoay và động cơ xoay lên mũi tay",'''st("Lắp ổ xoay và puly vành lên mũi tay","Ổ con lăn chéo RU42 đặt giữa hai nhôm, sáu vít M3x10 đầu chìm từ dưới lên vào vành ngoài.\\nBắt moay ơ vào vành trong bằng sáu vít M3x12 đầu trụ, vấu nhỏ hướng sang phải.\\nChụp puly vành lên, hốc mặt dưới ôm lấy vấu, sáu vít M3x12 vào vành ngoài. Quay moay ơ bằng tay: phải đi đúng 180 độ rồi chạm cữ ở hai đầu.\\nBắt trụ công tắc gốc bằng hai vít M3x12 từ dưới lên.",
 [a("tay.o_xoay","tay.mui","+z",by="screw"),a("tru.moay_o","tay.o_xoay","+z",by="screw"),a("tay.mam","tay.o_xoay","+z",by="screw"),
  a("tay.cong_tac","tay.ga_cong_tac","+z",by="screw"),a("tay.ga_cong_tac","tay.mui","+z",by="screw")])''')
R("Mỗi má sáu vít M5x10","Mỗi má năm vít M5x10"); R("tám vít M5x10.\\nĐẩy tay","tám vít M5x10 vào lỗ taro của tấm.\\nĐẩy tay")
i=s.index('st("Treo khay pin')
s=s[:i]+'''st("Lắp động cơ trục ngang bên hông trái","Bắt động cơ NEMA17 thân 34 mm vào gá nhôm chữ L, đặt puly 16 răng, vít để hờ. Gá bắt vào rãnh ngoài thanh dọc đáy bên trái bằng hai vít M5x10, ngay sau bánh trước.\\nLồng đai qua puly, kéo động cơ ra ngoài trong lỗ dài cho đai căng rồi siết bốn vít M3x8.\\nĐậy nắp che puly bằng hai vít M3x25. Đẩy tấm xe ngang bằng tay hết 75 mm mỗi bên: phải nhẹ đều.",
 [a("ngang_tinh.dc","ngang_tinh.ga_dc","+y",by="screw"),a("ngang_tinh.puly","ngang_tinh.dc","-y"),a("ngang_tinh.ga_dc","khung.doc_day[1]","-x",by="screw"),a("ngang_tinh.dai","ngang_tinh.puly","-y"),a("ngang_tinh.nap_che","ngang_tinh.ga_dc","-y",by="screw")])
'''+s[i:]
R("Trụ 335 mm:","Trụ 330 mm:"); 
i=s.index('st("Đặt trụ lên ổ xoay"')
s=s[:i]+'''st("Lắp động cơ quay cạnh động cơ nâng","Động cơ quay cũng đứng trên tấm đế trụ, trục xuống dưới, nên quay cùng trụ và không còn gì treo dưới tay.\\nBắt bốn cột đồng M3x10 vào mặt động cơ thân 28 mm, trục dài 24 mm. Đặt lên tấm đế, bốn vít M3x10 đầu nấm từ dưới lên qua lỗ dài, chưa siết.\\nTừ dưới, lồng puly 20 răng không vai (cao 7,4 mm) vào trục, hở mặt dưới tấm đế 0,6 mm rồi siết vít hãm.\\nVặn cột M3x6 làm chốt bấm công tắc gốc vào mặt dưới tấm đế.",
 [a("tru.cot_quay","tru.dc_quay","-z",by="screw"),a("tru.dc_quay","tru.de","+z",by="screw"),a("tru.puly_nho","tru.dc_quay","-z"),a("tru.chot_goc","tru.de","-z",by="screw")])
'''+s[i:]
step("Đặt trụ lên ổ xoay",'''st("Đặt trụ lên ổ xoay","Lồng đai kín 260 mm quanh puly vành trên tay. Puly này đứng yên: ép đai vào hốc của nó bằng miếng kẹp và một vít M3 đầu chìm xuyên đai.\\nHạ tấm đế cùng trụ xuống moay ơ, cho puly động cơ lọt vào vòng đai, rồi siết bốn vít M4x12 đầu chìm từ trên.\\nKéo động cơ quay ra ngoài để căng đai rồi siết bốn vít.\\nThử xoay tay từ 0 tới 180 độ: puly nhỏ và đai phải lướt trên nhôm tay, hở khoảng 1 mm, không chỗ nào quệt.",
 [a("tay.kep_quay","tay.mam","+z",by="screw"),a("tru.dai_quay","tay.mam","+z"),a("tru.de","tru.moay_o","+z",by="screw")])''')
R("Cắt vít me còn 338 mm","Cắt vít me còn 332 mm")
R("rồi chừa một vòng lỏng quanh chân trụ cho 180 độ.","rồi chừa một vòng lỏng quanh chân trụ cho 180 độ, chung cho động cơ nâng, động cơ quay và công tắc trục nâng.")
R('"tay.dai_quay"','"tru.dai_quay"')
R("tay 380 và trụ 335 cả hai đầu","tay 380 và trụ 330 cả hai đầu")
R('"Hai tấm nhôm phay CNC theo file STEP","note":"Tấm đế trụ dày 8 mm','"Hai tấm nhôm phay CNC theo file STEP","note":"Tấm đế trụ dày 6 mm')
R("Phôi cho hai ke đỡ tay 182 mm; phay hạ cánh còn 24 x 28 mm","Phôi cho hai ke đỡ tay 173 mm; phay hạ cánh còn 22 x 28 mm")
R(' {"name":"Vít M5x40 đầu chìm kèm đai ốc","note":"Chốt chặn xoay","count":1},\n',' {"name":"Vít M5x20 và đai ốc M5 tự hãm","note":"Gá puly căng trục ngang vào má hông","count":2},\n')
R('{"name":"Vít M5x10 và M5x16 đầu chìm"','{"name":"Vít M3x25 đầu trụ cho nắp che","note":"Nắp che puly ngang","count":2},\n {"name":"Vít M5x10 và M5x16 đầu chìm"')
open(p,"w",encoding="utf8",newline="\n").write(s)
