import json,sys
S=[]
def st(title,note,moves=None,**k):
    d={"title":title,"note":note}
    if moves: d["moves"]=moves
    d.update(k); S.append(d)
def a(add,on,frm,**k): 
    m={"add":add,"on":on,"from":frm}; m.update(k); return m
K=lambda *i:[f"khung.ke[{n}]" for n in i]
# ---- khung dưới
st("Lắp khung đáy","Thanh 460 là thanh dọc, thanh 340 là thanh ngang. Đáy chỉ có một thanh ngang ở đuôi xe, bằng mép sau thanh dọc; phía trước để trống cho tay trượt.\nVặn hờ vít M5x12 đầu nấm vào hai đầu thanh ngang, luồn đầu vít vào rãnh trong của thanh dọc rồi siết qua lỗ 5 mm.\nKẹp tạm một thanh gỗ 340 mm ở đầu trước cho hai thanh dọc song song tới khi lắp cụm dầm ray.",
 [a("khung.ngang[0]","khung.doc_day[1]","+x"),a("khung.doc_day[0]","khung.ngang[0]","+x"),a("khung.nap_dau","khung.doc_day[0]","-y",by="screw")],show=["khung.doc_day[1]"])
st("Dựng bốn cột 248 mm","Luồn đầu vít ở chân cột vào rãnh trên của thanh dọc.\nCột sau bằng mép thanh dọc; mép trước của cột trước cách đầu trước thanh dọc 150 mm. Phần mũi xe không có cột.\nKiểm tra vuông bằng ê ke rồi siết từ dưới lên.",
 [a([f"khung.cot[{i}]" for i in range(2)],"khung.doc_day[0]","+z"),a([f"khung.cot[{i}]" for i in range(2,4)],"khung.doc_day[1]","+z")])
st("Bắt ke góc ở đáy","Dùng bu lông M5x8 và đai ốc chữ T đi kèm ke.\nHai góc sau bắt thêm bản mã nhôm 4 mm từ dưới lên, mỗi bản bốn vít M5x8 và đai ốc T. Không bắt ke vào góc trong ở đó: đuôi tay sẽ lướt qua chỗ ấy.\nĐo hai đường chéo của đáy, lệch quá 1 mm thì nới ra chỉnh lại.",
 [a(K(4,5),"khung.cot[0]","+z",by="screw",**{"with":"hex_key"}),a(K(10,11),"khung.cot[2]","+z",by="screw",**{"with":"hex_key"}),a("khung.ban_ma","khung.doc_day[0]","-z",by="screw"),a("khung.ban_ma_trai","khung.doc_day[1]","-z",by="screw")])
# ---- gầm
sg=lambda i:"+x" if i<2 else "-x"
op=lambda i:"-x" if i<2 else "+x"
st("Lắp ổ bi và trục vào gối đỡ","Mỗi bánh hai ổ 6803-2RS (17x26x5).\nẤn từng ổ vào gối từ hai phía, tì vào vòng ngoài, tới khi chạm gờ giữa.\nĐỡ vòng trong rồi ép trục từ phía bánh vào, sau đó gài phe 17 mm ở đầu trong.\nQuay tay phải trơn, không rơ thấy rõ. Đeo kính khi gài phe.",
 [x for i in range(4) for x in (a(f"gam.bi_banh[{2*i+1}]",f"gam.goi_bi[{i}]",sg(i),by="press"),a(f"gam.bi_banh[{2*i}]",f"gam.goi_bi[{i}]",op(i),by="press"),a(f"truc_banh[{i}]",f"gam.goi_bi[{i}]",sg(i),by="press"),a(f"phe_banh[{i}]",f"truc_banh[{i}]",op(i)))],show=[f"gam.goi_bi[{i}]" for i in range(4)])
st("Bắt gối ổ bi vào tấm gá","Bốn vít M4x16 mỗi gối, đai ốc tự hãm ở phía động cơ. Siết đều theo đường chéo.\nGối này chịu tải của bánh nên phải áp sát mặt tấm gá, lau sạch bavia trước.",
 [a(f"gam.goi_bi[{i}]",f"gam.ga_banh[{i}]",sg(i),by="screw") for i in range(4)],show=[f"gam.ga_banh[{i}]" for i in range(4)])
st("Treo động cơ bằng đệm cao su","Mỗi động cơ chỉ dùng ba vít M3x12 phía dưới, một đệm cao su ở mỗi mặt tấm gá và long đen dày 1 mm dưới đầu vít.\nLuồn trục động cơ vào lỗ 6 mm của trục bánh trước, siết vít hãm M4x5 vào mặt vát qua lỗ bên hông gối, bôi keo khóa ren.\nSau cùng mới siết ba vít M3: chỉ tới khi cao su hơi ép, thân động cơ vẫn nhúc nhích được một chút. Siết cứng thì hộp số lại phải gánh tải. Bôi keo khóa ren để vít không lỏng.\nVít chỉ được ăn sâu 3 đến 3,5 mm vào mặt động cơ, dài hơn sẽ chạm bánh răng.\nQuay tay hết một vòng: chỗ nào nặng hơn là còn lệch tâm.",
 [x for i in range(4) for x in (a([f"gam.dem_dc[{6*i+k}]" for k in (3,4,5)],f"gam.ga_banh[{i}]",sg(i)),a([f"gam.dem_dc[{6*i+k}]" for k in (0,1,2)],f"gam.ga_banh[{i}]",op(i)),a(f"gam.dc_banh[{i}]",f"truc_banh[{i}]",op(i),by="screw"))])
st("Bắt cụm động cơ vào thanh dọc đáy","Ba vít M5x10 và đai ốc T vào rãnh ngoài của thanh dọc.\nTrục bánh trước cách đầu trước thanh dọc 38 mm, trục bánh sau cách đầu sau 55 mm; hai trục cách nhau 367 mm.\nGiữ bốn trục song song, nếu không robot sẽ tự trôi ngang.",
 [a([f"gam.ga_banh[{i}]" for i in (0,1)],"khung.doc_day[0]","+x",by="screw"),a([f"gam.ga_banh[{i}]" for i in (2,3)],"khung.doc_day[1]","-x",by="screw")])
import wire_steps
# ---- tầng khoang
T="tang_1."
st("Đặt má ngoài và lắp ổ trục","Đặt má ngoài bên phải nằm ngửa, mặt trong hướng lên.\nẤn vòng bi MR128 (8x12x3,5) vào lỗ sau 12 mm.\nBắt ke sau vào mặt trong của má ngay lúc này: khép làn rồi sẽ khó với tới.",
 [a(T+"bi[1]",T+"ngoai_phai","-x",by="press"),a(T+"ke_ma[1]",T+"ngoai_phai","-x",by="screw")],show=[T+"ngoai_phai"])
st("Lắp máng và hai đai của làn phải","Ấn vòng bi MR105 vào gối in 3D rồi áp gối cạnh máng.\nLồng hai đai 10 mm quanh máng, mặt răng vào trong, rồi đặt bốn puly vào lòng đai. Hai puly đầu trước là loại có vòng bi, quay trơn trên trục.\nMáng bắt vào má bằng ba vít M3x10.\nDán băng PTFE lên hai đường trượt trước khi lồng đai.",
 [a(T+"mang_phai",T+"ngoai_phai","-x",by="screw"),a([T+"dai[0]",T+"dai[1]"],T+"mang_phai","-x"),a([T+"puly[2]",T+"puly[3]"],T+"dai[1]","-x"),a([T+"puly[0]",T+"puly[1]"],T+"dai[0]","-x")])
st("Úp má giữa và xỏ trục sau","Dán khớp thép vào trục sau 102 mm trước, làm trên bàn: lau sạch bằng cồn, bôi keo Loctite 638, đẩy trục vào lỗ 5 mm hết cỡ và để đủ giờ ghi trên chai. Đừng để keo tràn sang lỗ 4 mm.\nGối trục sau có vòng bi MR105 áp vào mặt trong của má giữa, mỗi làn một gối.\nÚp má giữa, bắt vào máng rồi xỏ trục từ phía ngoài qua ổ MR128, qua hai puly vào vòng bi của gối.\nMỗi làn có trục và vòng bi riêng nên hai làn chạy độc lập. Quay tay phải nhẹ.",
 [a(T+"bi_giua",T+"goi_giua","-x",by="press"),a(T+"goi_giua",T+"mang_phai","-x"),a(T+"giua",T+"mang_phai","-x",by="screw"),a(T+"khop[0]",T+"truc_sau[0]","+x",by="glue"),a(T+"truc_sau[0]",T+"bi_giua","+x")])
st("Lắp làn trái và khép má ngoài","Làm giống làn phải: máng, hai đai, bốn puly.\nẤn vòng bi và bắt ke sau vào mặt trong má ngoài trái, úp vào, rồi xỏ trục sau và trục trước dài 223 mm.\nHai vít M3 xuyên qua má giữa bắt chung hai gối trục sau.\nSiết vít hãm puly khi đai đã thẳng.",
 [a(T+"bi_giua_trai",T+"goi_giua_trai","+x",by="press"),a(T+"goi_giua_trai",T+"giua","-x",by="screw"),a(T+"mang_trai",T+"giua","-x",by="screw"),a([T+"dai[2]",T+"dai[3]"],T+"mang_trai","-x"),a([T+"puly[4]",T+"puly[5]"],T+"dai[2]","-x"),a([T+"puly[6]",T+"puly[7]"],T+"dai[3]","-x"),
  a(T+"bi[0]",T+"ngoai_trai","+x",by="press"),a(T+"ke_ma_doi[1]",T+"ngoai_trai","+x",by="screw"),a(T+"khop[1]",T+"truc_sau[1]","-x",by="glue"),a(T+"ngoai_trai",T+"mang_trai","-x",by="screw"),
  a([T+"truc_sau[1]",T+"truc_truoc"],T+"ngoai_trai","-x")])
st("Gắn động cơ khoang, cảm biến và ke","Động cơ GA25 nằm thẳng hàng với trục sau, sát đuôi xe, không còn đai kéo riêng.\nBắt tấm treo vào mặt động cơ bằng hai vít M3x6 đầu chìm. Đặt hai ống đệm 3 mm và hai vòng silicone lên má khoang.\nĐút trục động cơ vào lỗ 4 mm của khớp, xoay cho mặt vát quay lên, siết vít hãm M3x3 từ phía trên, giữa puly và má khoang.\nSau cùng mới siết hai vít M3x12 có đệm silicone và long đen: thân động cơ phải nhúc nhích được một chút. Siết cứng thì hộp số phải gánh lệch tâm.\nTháo động cơ: nới vít hãm, gỡ hai vít M3x12, rút thẳng ra ngoài.\nCảm biến ở cửa và cuối làn dùng để dừng pallet đúng chỗ.",
 [x for f,d,g,D,k in((T+"ngoai_phai",T+"dc[0]",T+"ga_dc","+x",0),(T+"ngoai_trai",T+"dc[1]",T+"ga_dc_trai","-x",1)) for x in(
   a(g,d,"-x" if D=="+x" else "+x",by="screw"),a([T+f"cot_dc[{2*k}]",T+f"cot_dc[{2*k+1}]"],f,D),a([T+f"dem_dc[{4*k}]",T+f"dem_dc[{4*k+2}]"],T+f"cot_dc[{2*k}]",D),a(d,f,D,by="screw"),a([T+f"dem_dc[{4*k+1}]",T+f"dem_dc[{4*k+3}]"],g,D))]+[
  a([T+"mat[0]",T+"mat[1]"],T+"ngoai_phai","+x"),a([T+"mat[2]",T+"mat[3]"],T+"ngoai_trai","-x"),
  a(T+"ke_ma[0]",T+"ngoai_phai","+x",by="screw"),a(T+"ke_ma_doi[2]",T+"giua","+y",by="screw"),a(T+"ke_ma_doi[0]",T+"ngoai_trai","-x",by="screw")])
# ---- đặt khoang
st("Luồn hai thanh ngang tầng một","Thả thanh ngang từ trên xuống, đầu vít chạy trong rãnh cột.\nMặt trên thanh cách mặt trên thanh dọc đáy 71 mm. Đo cả bốn góc rồi mới siết.",
 [a(["khung.ngang[1]","khung.ngang[2]"],"khung.cot[0]","+z"),a(K(0,1,6,7),"khung.ngang[1]","+z",by="screw")])
st("Đặt tầng khoang thứ nhất","Thả tầng khoang xuống hai thanh ngang và bắt các ke.\nPhải lắp tầng này trước khi lắp hai thanh ngang bên trên.\nQuay tay từng làn: đai phải chạy nhẹ và đều.",
 [a("tang_1","khung.ngang[1]","+z",by="screw")])
st("Lắp thanh ngang và tầng khoang thứ hai","Lắp hai thanh ngang, cao hơn tầng một 140 mm.\nLàm tầng khoang thứ hai giống hệt tầng một rồi thả xuống.",
 [a(["khung.ngang[3]","khung.ngang[4]"],"khung.cot[0]","+z"),a(K(2,3,8,9),"khung.ngang[3]","+z",by="screw"),a("tang_2","khung.ngang[3]","+z",by="screw")])
st("Bắt ke chặn sau","Ở cuối mỗi làn bắt một ke nhôm góc lên thanh ngang sau, giữ pallet khi robot phanh lúc lùi.\nThử tay: đẩy pallet ra sau, chân pallet phải tựa vào ke.",
 [a(["khung.chan_sau[0]","khung.chan_sau[1]"],"khung.ngang[2]","+y",by="screw"),a(["khung.chan_sau[2]","khung.chan_sau[3]"],"khung.ngang[4]","+y",by="screw")])
st("Bắt hai gờ chặn ở cửa khoang","Mỗi gờ bắt ba vít M5x10 và đai ốc T vào rãnh trước của thanh ngang, dưới cửa mỗi tầng.\nChỉnh đỉnh răng cao hơn mặt đai 16 mm rồi siết; lá càng đi lọt giữa các răng.\nThử tay: đẩy pallet ra trước, chân pallet phải tựa vào răng.",
 [a("khung.gio_chan[0]","khung.ngang[1]","-y",by="screw"),a("khung.gio_chan[1]","khung.ngang[3]","-y",by="screw")])
# ---- nóc
st("Lắp nẹp nóc","Nóc không dùng nhôm: mỗi bên một nẹp in PETG-CF dài 311 mm, bắt hai vít M5x35 có long đen rộng 20 mm vào lỗ taro ở đỉnh cột. Vít sau bên phải là M5x30 đầu nấm, chìm dưới hộp nút dừng.\nHai nẹp này che mép tấm hông và mang nút dừng, không phải tay nắm. Khi nhấc robot hãy nắm hai thanh dọc đáy, cần hai người.",
 [a("khung.nep_sau","khung.cot[0]","+z",by="screw"),a("khung.nep_sau_trai","khung.cot[2]","+z",by="screw")])
# ---- trục ngang, tay chữ L
st("Lắp cụm dầm ray trên bàn","Hai dầm 330 mm nối hai má hông: vít M5x12 xuyên má vào lỗ taro ở đầu dầm. Bắt hai ray MGN12 dài 300 lên dầm bằng vít M3x8 và đai ốc T M3.\nLùa hai con trượt vào mỗi ray trước khi bắt má trái, giữ thanh nhựa đi kèm sát đầu ray để bi không rơi ra.\nTim hai ray cách nhau 169 mm và phải song song, lệch không quá 0,1 mm.",
 [a("ngang_tinh.ma_treo[0]","ngang_tinh.dam[0]","+x",by="screw"),a("ngang_tinh.dam[1]","ngang_tinh.ma_treo[0]","-x",by="screw"),a("ngang_tinh.ray","ngang_tinh.dam[0]","+z",by="screw"),a(["ngang.con_truot[1]","ngang.con_truot[3]"],"ngang_tinh.ray[0]","-x"),a(["ngang.con_truot[0]","ngang.con_truot[2]"],"ngang_tinh.ray[0]","-x"),
  a("ngang_tinh.ma_treo[1]","ngang_tinh.dam[0]","-x",by="screw")],show=["ngang_tinh.dam[0]"])
st("Lắp puly căng và công tắc trục ngang","Puly trơn 16 răng có vòng bi, chốt 5 mm được đỡ cả hai đầu. Bắt gá vào má hông phải bằng hai vít M5x20 và đai ốc tự hãm.\nĐặt sẵn đai kín 760 mm quanh puly, luồn đầu kia qua cửa nhỏ của má hông trái. Động cơ lắp sau, khi cụm đã treo vào khung.\nCông tắc gốc bắt vào mặt sau dầm trước.",
 [a("ngang_tinh.puly_cang","ngang_tinh.ga_puly","-x"),a("ngang_tinh.chot","ngang_tinh.ga_puly","-y",by="press"),a("ngang_tinh.ga_puly","ngang_tinh.ma_treo[0]","-x",by="screw"),
  a("ngang_tinh.cong_tac","ngang_tinh.ga_cong_tac","+z",by="screw"),a("ngang_tinh.ga_cong_tac","ngang_tinh.dam[0]","+z",by="screw")])
st("Lắp tấm xe ngang","Bắt động cơ kéo tay (thân 34 mm, lấy lại từ trục đẩy cũ) dưới tấm, đặt puly 20 răng.\nHai trục nhỏ M3 mang ống đệm 7,8 mm và hai vòng bi 3x10x4 chồng nhau, làm con lăn dẫn đai.\nBắt ụ chặn, dán đệm cao su 1 mm hai mặt; bắt công tắc gốc và kẹp đai ngang.\nKẹp đai giữ nhánh trên của đai 760 mm; để hờ, chỉnh cho tấm vuông rồi mới siết.\nĐặt tấm lên bốn con trượt, 16 vít M3x8 đầu chìm. Đầu vít không được nhô vì tay lướt ngay phía trên.",
 [a("ngang.dc_tay","ngang.tam","-z",by="screw"),a("ngang.puly_tay","ngang.dc_tay","+z"),a("ngang.dem_lan","ngang.tam","+z"),a("ngang.con_lan","ngang.dem_lan[0]","+z",by="screw"),a("ngang.u_chan","ngang.tam","+z",by="screw"),
  a("ngang.kep","ngang.tam","-z",by="screw"),a("ngang.cong_tac","ngang.tam","+z",by="screw"),a("ngang.tam","ngang.con_truot","+z",by="screw")])
st("Ráp tay chữ L","Đặt hai nhôm 380 mm song song, tim cách nhau 92 mm. Bắt tấm mũi 6 mm vào mặt dưới bằng 12 vít M5x10 đầu chìm và đai ốc T.\nBắt hai ray MGN9 dài 375 vào hai mặt ngoài bằng vít M3x8 và đai ốc T M3. Hai ray phải song song trong 0,05 mm: đo bằng thước cặp ở ba chỗ.\nLùa hai con trượt MGN9H vào mỗi ray từ phía đuôi, rồi mới bắt tấm nối đuôi (hai vít M5x12 vào lỗ taro) để chặn chúng.",
 [a("tay.nhom","tay.mui","+z",by="screw"),a("tay.ray[0]","tay.nhom[0]","+x",by="screw"),a("tay.ray[1]","tay.nhom[1]","-x",by="screw"),a("ngang.truot_tay","tay.ray[0]","+y"),a("tay.duoi","tay.nhom[0]","+y",by="screw"),
  a(["tay.ga_day","tay.ga_day_trai"],"tay.duoi","-y",by="screw"),a("tay.kep_sau","tay.duoi","-y",by="screw"),a("tay.kep_truoc","tay.mui","+z",by="screw")],show=["tay.mui"])
st("Lắp ổ xoay và puly vành lên mũi tay","Ổ con lăn chéo RU42 đặt giữa hai nhôm, sáu vít M3x10 đầu chìm từ dưới lên vào vành ngoài.\nBắt moay ơ vào vành trong bằng sáu vít M3x12 đầu trụ, vấu nhỏ hướng sang phải.\nChụp puly vành lên, hốc mặt dưới ôm lấy vấu, sáu vít M3x12 vào vành ngoài. Quay moay ơ bằng tay: phải đi đúng 180 độ rồi chạm cữ ở hai đầu.\nBắt trụ công tắc gốc bằng hai vít M3x12 từ dưới lên.",
 [a("tay.o_xoay","tay.mui","+z",by="screw"),a("tru.moay_o","tay.o_xoay","+z",by="screw"),a("tay.mam","tay.o_xoay","+z",by="screw"),
  a("tay.cong_tac","tay.ga_cong_tac","+z",by="screw"),a("tay.ga_cong_tac","tay.mui","+z",by="screw")])
st("Đặt tay lên xe ngang","Bắt mỗi ke L vào hai con trượt MGN9H bằng tám vít M3x10, rồi hạ cả tay xuống tấm xe ngang, tám vít M5x10 vào lỗ taro của tấm.\nĐẩy tay hết hành trình 192 mm trước khi siết: chỗ nào nặng thì nới ke bên đó cho tự lựa rồi siết lại.\nLuồn đai GT2 hở: kẹp trước, con lăn, vòng qua puly, con lăn, kẹp sau.\nThử hai đầu: tấm mũi phải chạm ụ khi thụt hết, tấm đuôi chạm ụ khi thò hết.",
 [a("ngang.ke_ray","ngang.truot_tay[0]","+x",by="screw"),a("ngang.ke_ray_trai","ngang.truot_tay[2]","-x",by="screw"),a("ngang.ke_ray","ngang.tam","+z",by="screw"),a(["ngang.dai_omega"],"ngang.puly_tay","+z"),a("tay.dai","tay.kep_truoc","+z")])
st("Treo cả cụm vào khung đáy","Đưa cụm từ dưới lên, cần hai người vì nặng khoảng 6 kg. Tay ở vị trí thụt hết, đuôi tay quay về phía sau.\nMỗi má năm vít M5x10 và đai ốc T vào rãnh trong của thanh dọc đáy. Tấm má này cũng làm cứng mũi xe, phải bắt đủ vít.\nMặt dưới dầm phải cách sàn 20 mm. Đo cả bốn góc rồi mới siết.",
 [a("ngang_tinh.ma_treo[0]","khung.doc_day[0]","-z",by="screw")])
st("Lắp động cơ trục ngang bên hông trái","Bắt động cơ NEMA17 thân 34 mm vào gá nhôm chữ L, đặt puly 16 răng, vít để hờ. Gá bắt vào rãnh ngoài thanh dọc đáy bên trái bằng hai vít M5x10, ngay sau bánh trước.\nLồng đai qua puly, kéo động cơ ra ngoài trong lỗ dài cho đai căng rồi siết bốn vít M3x8.\nĐậy nắp che puly bằng hai vít M3x25. Đẩy tấm xe ngang bằng tay hết 75 mm mỗi bên: phải nhẹ đều.",
 [a("ngang_tinh.dc","ngang_tinh.ga_dc","+y",by="screw"),a("ngang_tinh.puly","ngang_tinh.dc","-y"),a("ngang_tinh.ga_dc","khung.doc_day[1]","-x",by="screw"),a("ngang_tinh.dai","ngang_tinh.puly","-y"),a("ngang_tinh.nap_che","ngang_tinh.ga_dc","-x",by="screw")])
st("Bắt hai tay đỡ dò line dọc","Pin không còn nằm dưới bụng. Hai tay nhôm bẻ chữ Z này chỉ mang thanh dò line dọc.\nMỗi tay một vít M5x10 và đai ốc T vào mặt dưới thanh dọc bên phải, cách nhau 81 mm. Giữ vuông góc với thanh dọc khi siết.",
 [a("gam.tay_line","khung.doc_day[0]","-z",by="screw")])
st("Gắn ba thanh dò line","Thanh trước bắt vào rãnh dưới của dầm ray trước, thanh sau bắt vào thanh ngang đáy, thanh dọc bắt dưới hai tay đỡ. Mỗi thanh có gá in 3D riêng.\nMỗi mạch bốn vít M3x12 và đai ốc. Mắt dò quay xuống, cách sàn khoảng 6 mm; chỉnh khi robot đã đứng trên bánh.\nGiắc quay vào giữa xe. Thanh sau xoay ngược thanh trước, nên thứ tự mắt trái phải bị đảo: sửa trong phần mềm.",
 [a("gam.line[0]","gam.ga_line_truoc","-z",by="screw"),a("gam.line[1]","gam.ga_line_sau","-z",by="screw"),a("gam.ga_line_truoc","ngang_tinh.dam[0]","-z",by="screw"),a("gam.ga_line_sau","khung.ngang[0]","-z",by="screw"),a("gam.line_doc","gam.ga_line_doc","-z",by="screw"),a("gam.ga_line_doc","gam.tay_line[1]","-z",by="screw")])
# ---- trụ
st("Ráp trụ lên tấm đế","Kéo tay ra hết cỡ trước để có chỗ làm.\nTrụ 330 mm: vít M5x16 đầu chìm từ dưới tấm đế vào lỗ taro giữa trụ, thêm hai ke thấp ở bên trái và phía sau.\nẤn một vòng bi 688 vào hốc trên tấm đế. Bắt ray MGN12 dài 333 lên mặt trước trụ.\nKiểm tra vuông bằng ê ke: sai ở đây sẽ nhân lên ở mũi càng.",
 [a("tru.tru","tru.de","+z",by="screw"),a("tru.ke[0]","tru.de","-x",by="screw"),a("tru.ke[1]","tru.de","+y",by="screw"),a("tru.bi[0]","tru.de","+z",by="press"),a("tru.ray","tru.tru","-y",by="screw"),
  a("tru.cong_tac","tru.ga_cong_tac","-x",by="screw"),a("tru.ga_cong_tac","tru.de","+z",by="screw")],show=["tru.de"])
st("Lắp động cơ nâng ở chân trụ","Bắt ba cột đồng M3x15 vào mặt động cơ, bỏ trống góc nằm trên đường đai, đặt puly 20 răng lên trục rồi siết vít hãm.\nĐặt cột lên tấm đế, ba vít M3 đầu nấm có long đen từ dưới lên qua ba lỗ dài, trục quay xuống. Chưa siết chặt.",
 [a("tru.cot_nang","tru.dc_nang","-z",by="screw"),a("tru.puly_nang","tru.dc_nang","-z"),a("tru.dc_nang","tru.de","+z",by="screw")])
st("Lắp động cơ quay cạnh động cơ nâng","Động cơ quay cũng đứng trên tấm đế trụ, trục xuống dưới, nên quay cùng trụ và không còn gì treo dưới tay.\nBắt bốn cột đồng M3x10 vào mặt động cơ thân 28 mm, trục dài 24 mm. Đặt lên tấm đế, bốn vít M3x10 đầu nấm từ dưới lên qua lỗ dài, chưa siết.\nTừ dưới, lồng puly 20 răng không vai (cao 7,4 mm) vào trục, hở mặt dưới tấm đế 0,6 mm rồi siết vít hãm.\nVặn cột M3x6 làm chốt bấm công tắc gốc vào mặt dưới tấm đế.",
 [a("tru.cot_quay","tru.dc_quay","-z",by="screw"),a("tru.dc_quay","tru.de","+z",by="screw"),a("tru.puly_nho","tru.dc_quay","-z"),a("tru.chot_goc","tru.de","-z",by="screw")])
st("Đặt trụ lên ổ xoay","Lồng đai kín 260 mm quanh puly vành trên tay. Puly này đứng yên: ép đai vào hốc của nó bằng miếng kẹp và một vít M3 đầu chìm xuyên đai.\nHạ tấm đế cùng trụ xuống moay ơ, cho puly động cơ lọt vào vòng đai, rồi siết bốn vít M4x12 đầu chìm từ trên.\nKéo động cơ quay ra ngoài để căng đai rồi siết bốn vít.\nThử xoay tay từ 0 tới 180 độ: puly nhỏ và đai phải lướt trên nhôm tay, hở khoảng 1 mm, không chỗ nào quệt.",
 [a("tay.kep_quay","tay.mam","+z",by="screw"),a("tru.dai_quay","tay.mam","+z"),a("tru.de","tru.moay_o","+z",by="screw")])
# ---- càng
st("Lắp hai lá càng vào tấm xe nâng","Bốn vít M4x10 đầu chìm bắt từ sau tấm 6 mm vào lỗ ren của lá càng. Không còn ray đẩy riêng: tay chữ L làm việc đó.\nBắt cữ chặn pallet in 3D bằng ba vít M4x12 đầu chìm từ phía sau.\nĐặt hai lá lên mặt phẳng: mũi phải bằng nhau và tim cách nhau 39 mm. Thử lọt vào cửa pallet.",
 [a("nang.la","nang.tam","-y",by="screw"),a("nang.cu_chan","nang.tam","-y",by="screw"),a("nang.dai_oc","nang.ke_dai_oc","+z",by="screw")],show=["nang.tam"])
st("Lùa xe nâng xuống trụ","Bắt con trượt MGN12H vào mặt sau tấm bằng bốn vít M3x10 đầu chìm, giữ nguyên thanh nhựa trong con trượt để bi không rơi. Bắt ke đai ốc và ke bấm công tắc cùng lúc, vì con trượt che đường tới vít.\nÁp thanh nhựa vào đỉnh ray, lùa cả xe nâng xuống trụ.",
 [a("nang.truot_z","nang.tam","+y",by="screw"),a(["nang.ke_dai_oc","nang.ke_bam"],"nang.tam","+y",by="screw"),a("nang.tam","tru.ray","+z")])
st("Vặn vít me và lắp gối trên","Cắt vít me còn 336 mm, dũa vát đầu ren.\nẤn vòng bi 688 vào gối trên, bắt gối vào rãnh phải của trụ bằng hai vít M5x8 đầu chìm.\nVặn vít me từ trên xuống qua vòng bi trên và đai ốc đồng. Trước khi cắm vào vòng bi ở đế, xỏ puly 20 răng đã lồng đai kín 160 mm.\nLồng đai qua puly động cơ, kéo động cơ cho căng rồi siết ba vít.\nVít me phải là loại T8 bước 2, một đầu mối. Loại bước 8 thường gặp sẽ để xe tụt khi mất điện.",
 [a("tru.bi[1]","tru.goi_tren","+z",by="press"),a("tru.goi_tren","tru.tru","+x",by="screw"),a("tru.puly_vit","tru.bi[0]","+z"),a("tru.dai_nang","tru.puly_vit","+z"),a("tru.vit_me","tru.bi[0]","+z")])
st("Lắp camera phía trên càng","Đế camera bắt vào mặt trước tấm xe nâng bằng hai vít M4x10 đầu chìm từ phía sau.\nCamera bắt hai vít M3 ở mặt sau vào tấm kẹp, rồi đặt tấm kẹp vào giữa hai tai. Nới hai vít M3 ở tai để chỉnh góc nhìn, ban đầu cúi 15 độ.\nCamera quay cùng trụ nên luôn nhìn theo càng.",
 [a("nang.ga_camera","nang.tam","-y",by="screw"),a("nang.camera","nang.kep_camera","-y",by="screw"),a("nang.kep_camera","nang.ga_camera","-y",by="screw")])
st("Đi dây cho cụm di động","Dây chưa vẽ trên mô hình; chỗ dành sẵn là hai khe rộng 20 mm ở hai bên tay, cao 72 đến 86 mm so với sàn.\nBên trái: dây dẹt silicone 12 lõi 26 AWG dựng cạnh, uốn thành chữ U bán kính 9 mm, cho động cơ xoay, động cơ nâng và hai công tắc. Bên phải: cáp USB loại dẹt hoặc đường kính tối đa 3 mm, uốn được ở bán kính 8 mm. Hai vòng không được rộng quá 93 mm tính từ tâm xe, nếu không sẽ quệt thanh dọc đáy khi xe ngang chạy hết 75 mm.\nĐầu tĩnh buộc vào hai khe ở mép sau tấm xe ngang, đầu động buộc vào gá ở đuôi tay. Mỗi vòng dài khoảng 190 mm, đủ cho 192 mm hành trình.\nTừ đuôi, dây chạy trong rãnh nhôm ra mũi, rồi chừa một vòng lỏng quanh chân trụ cho 180 độ, chung cho động cơ nâng, động cơ quay và công tắc trục nâng. Kéo tay và xoay bằng tay hết hành trình, dây không được căng hay kẹt.",show=["tay.ga_day","tay.ga_day_trai","tay.duoi","ngang.tam"])
# ---- vỏ, bánh
st("Bắt vòm bánh trước","Mũi xe không còn cột và tấm hông, nên mỗi vòm bắt vào một giá nhôm bẻ góc bằng hai vít M5x12 và đai ốc, giá bắt lên mặt trên thanh dọc đáy bằng hai vít M5x8 và đai ốc T.\nMép giá phải bo tròn, không để cạnh sắc.",
 [a("vo.vom[0]","vo.gia_vom","+x",by="screw"),a("vo.gia_vom","khung.doc_day[0]","+z",by="screw"),a("vo.vom[2]","vo.gia_vom_trai","-x",by="screw"),a("vo.gia_vom_trai","khung.doc_day[1]","+z",by="screw")])
st("Bắt hộc pin và mạch vào khay phải","Làm trên bàn. Hộc pin in bằng PETG thường, không dùng PETG-CF vì sợi carbon không đáng tin làm chất cách điện. Bắt trước bằng bốn vít M4x12 đầu chìm từ trong hộc, đai ốc tự hãm ở mặt sau khay. Vuốt tay trong hộc: không được có đầu vít hay cạnh sắc nào nhô lên.\nBắt cột đệm nhựa M3 vào khay từ mặt sau, đầu vít thấp dưới 3 mm, rồi bắt mạch lên cột.\nBo nguồn nằm sau hộc pin, bo F4 phía trên hộc, bốn MiniPID phía sau. Cầu chì tổng 25 A và cầu chì 5 A của trục bước nằm ngay trên hộc pin. Chưa cho pin vào.",
 [a("hop_phai.hoc","hop_phai.de","+x",by="screw"),a(["hop_phai.mach_nguon","hop_phai.mach_f4"]+[f"hop_phai.minipid[{i}]" for i in range(4)],"hop_phai.de","+x",by="screw"),a(["hop_phai.cau_chi_tong","hop_phai.cau_chi_buoc"],"hop_phai.de","+x",by="screw")],show=["hop_phai.de"])
st("Bắt hộc pin và mạch vào khay trái","Hộc pin bắt trước, giống bên phải. Jetson ở phía trước, cổng cắm quay xuống, quạt quay ra ngoài. Bốn driver TMC2209 ở hàng trên, cầu chì 5 A của Jetson ngay trên hộc pin.\nBộ nguồn 12 V giữ bằng hai dây rút luồn qua bốn khe, vỏ áp vào khay nhôm để tản nhiệt.",
 [a("hop_trai.hoc","hop_trai.de","-x",by="screw"),a(["hop_trai.jetson","hop_trai.driver_buoc"],"hop_trai.de","-x",by="screw"),a("hop_trai.cau_chi_jetson","hop_trai.de","-x",by="screw"),a("hop_trai.nguon_jetson","hop_trai.de","-x")],show=["hop_trai.de"])
st("Đưa hai khay mạch vào bên hông","Đẩy khay từ ngoài vào giữa hai cột; động cơ băng tải hai tầng lọt qua hai góc khoét phía đuôi.\nMỗi khay sáu vít M5x8 và đai ốc T vào rãnh cột. Khay không được chạm má khoang. Sau đó mới lắp nút nguồn 19 mm (phải) và công tắc Jetson (trái) vào cánh sau, đút từ phía đuôi xe.\nLuồn dây động cơ, cảm biến dưới mép khay. Chưa đậy tấm hông sau.",
 [a("hop_phai.de","khung.cot[0]","+x",by="screw"),a("hop_trai.de","khung.cot[2]","-x",by="screw"),a("hop_phai.nut","hop_phai.de","+y"),a("hop_trai.nut","hop_trai.de","+y")])
st("Lắp nút dừng khẩn","Nút dừng khẩn nằm trên nẹp nóc bên phải, ngay trên cột sau: hai vít M3 vào ren đồng ép sẵn. Dùng tiếp điểm thường đóng.",
 [a("gam.dung_khan","khung.nep_sau","+z",by="screw")])
st("Lắp bốn bánh mecanum","Nhìn từ trên xuống, các con lăn phía trên phải tạo thành hình chữ X.\nBánh trước trái và sau phải cùng một loại; hai bánh còn lại là loại kia.\nĐẩy hốc lục giác của bánh vào đầu trục, rồi siết vít M3x25 từ phía ngoài, bôi keo khóa ren.\nMuốn tháo bánh chỉ cần gỡ vít này, không đụng tới ổ bi và động cơ.",
 [a(["banh_a[0]"],"truc_banh[1]","+x"),a(["banh_b[0]"],"truc_banh[0]","+x"),a(["banh_a[1]"],"truc_banh[2]","-x"),a(["banh_b[1]"],"truc_banh[3]","-x")])
# ---- điện
S+=wire_steps.WIRE
st("Đậy hai tấm hông sau","Bắt vòm bánh sau vào tấm hông, rồi bắt cả tấm vào cột bằng tám vít M5x8. Mép dưới khoét theo bánh nên không phải tháo bánh.\nMuốn sửa mạch chỉ cần tháo tấm này, nhớ rút pin trước. Lúc tháo tấm, đừng đẩy hay nhấc robot vì khung mềm đi theo chiều dọc.\nKiểm tra không dây nào chạm quạt Jetson, đai hay động cơ. Đừng dán che khe gió.",
 [a("vo.vom[1]","vo.hong_sau","+x",by="screw"),a("vo.hong_sau","khung.cot[0]","+x",by="screw"),a("vo.vom[3]","vo.hong_sau_trai","-x",by="screw"),a("vo.hong_sau_trai","khung.cot[2]","-x",by="screw")])
st("Đóng hai pin 4S2P","Hai pin giống hệt nhau, mỗi pin 8 cell BAK INR21700-45D, khối bao không quá 94 x 52 x 78 mm kể cả mạch BMS.\nNếu chưa từng đóng pin, hãy đưa kích thước này cho cửa hàng đóng pin làm. Đây là việc dễ gây cháy.\nDùng 8 cell cùng lô, cùng tuổi, đo điện áp từng cell bằng nhau rồi mới ghép.\nHàn điểm bằng băng niken. Không hàn thiếc trực tiếp lên cell.\nDán giấy cách điện lên mọi đầu dương, dùng giá cell để các cell không chạm nhau.\nMạch BMS 4S loại Li-ion, có cân bằng, dòng liên tục từ 30 A cho pin bên phải.\nĐầu XT60 cái ở phía pin, nằm sát mặt ngoài. Dây cân bằng để ra cùng phía. Dán một dải vải để kéo pin ra.\nSạc ngoài robot bằng bộ sạc cân bằng 4S Li-ion tới 16,8 V, luôn có người trông.",
 None,show=["hop_phai.hoc","hop_trai.hoc"])
st("Cho pin vào và đậy nắp cửa","Tắt nút nguồn bên phải và công tắc Jetson bên trái. Kiểm tra pin không móp, không phồng, màng co không rách.\nĐẩy pin vào hộc qua cửa ở tấm hông, đầu XT60 quay ra ngoài. Pin phải trượt nhẹ, không cọ mép nhôm.\nCắm XT60, gập dây lên phía trên, không để dây kẹt giữa nắp và pin.\nDán xốp 3 mm vào gân nắp. Áp nắp vào cửa rồi vặn tay hai vít tai M4 vào đai ốc tán.\nRút pin làm ngược lại, không cần dụng cụ và không phải rút dây mạch nào.\nRút cả hai pin khi cất xe hoặc sạc.",
 [x for h,v,D in(("hop_phai","phai","+x"),("hop_trai","trai","-x")) for x in(a(h+".pin",h+".hoc",D),a(h+".xt60",h+".pin",D),a("vo.xop_"+v,"vo.nap_pin_"+v,"-x" if D=="+x" else "+x",by="glue"),a("vo.nap_pin_"+v,"vo.hong_sau"+("" if v=="phai" else "_trai"),D),a("vo.vit_tai_"+v,"vo.nap_pin_"+v,D,by="screw"))])
st("Đặt dòng và tìm chiều quay","Kê robot cho bốn bánh hở khỏi sàn, tay cầm nút dừng khẩn.\nĐặt dòng TMC2209 bắt đầu từ khoảng một nửa dòng định mức của động cơ.\nChạy từng trục một ở tốc độ thấp. Trục nào quay ngược thì đổi chiều trong phần mềm.\nVít me bước 2 được chọn để xe nâng không tự tụt khi mất điện. Thử với pallet đầy, tay để ngoài vùng càng.\nThử nút dừng: phải cắt nguồn mọi động cơ.",show=["gam.dung_khan"])
st("Đặt khóa an toàn trong phần mềm","Càng: độ cao tính từ sàn tới giữa bề dày lá càng. Tay: 0 mm là thụt hết, 192 mm là thò hết.\nXoay: chỉ khi tay thò từ 132 mm (không tải: 122 mm) và càng cao từ 156,5 mm. Xoay ở x = 0.\nHạ càng dưới 45 mm: chỉ khi càng quay thẳng ra trước, khi đó tay thò bao nhiêu và xe ngang ở đâu cũng được.\nKhi càng quay vào khoang: cấm càng thấp dưới 131 mm. Chạy ngang chỉ khi tay thò từ 126 mm (có pallet: 132 mm).\nTrục ngang: giới hạn mềm 75 mm mỗi bên. Trục nâng: không vượt 297 mm.\nCất vào khoang: x = 55 hoặc -55, càng ở 156,5 mm (tầng 1) hoặc 296,5 mm (tầng 2), thụt tay về 27 mm, hạ 25 mm đặt pallet xuống đai, thò tay ra 140 mm. Hai độ cao này chỉ được sai khoảng 1,5 mm.\nKhi robot chạy nhanh: tay thụt hết, xe ngang ở giữa, càng quay ra trước và cao trên 45 mm. Lúc đó mũi càng vẫn nhô khoảng 62 mm trước vòm bánh, tính vào khoảng cách tránh vật cản.\nMecanum: hai trục bánh cách nhau 367 mm, tim bánh trái phải cách nhau 457 mm. Sửa hai số này trong mã điều khiển. Tay đang thò thì chạy chậm, dưới 0,3 m/s, và không leo gờ.\nChạy thử không tải, giữ tay ngoài vùng càng.",show=["nang.la","tay.nhom"])
flex=[]
for s in S:
    if s.pop("flex",0): pass
flexible=["tang_1.dai","tang_2.dai","ngang_tinh.dai","tru.dai_quay","tru.dai_nang","tay.dai","ngang.dai_omega"]
P="PETG-CF"
making=[
 {"parts":["la_cang.part"],"steps":[
  {"title":"Bẻ thép thành chữ L","note":"Kẹp chặt trong ê tô, kê thanh gỗ cứng và gõ từ từ. Đeo kính và găng tay.\nBẻ hai thanh cùng một dưỡng để hai càng bằng nhau. Kiểm tra bằng ê ke.","by":"bend","with":"vise"},
  {"title":"Khoan hai lỗ cho ren M4","note":"Mũi khoan 3,3 mm. Dũa vát mũi càng và mài hết cạnh sắc.","by":"drill","with":"machine"},{"title":"Taro ren M4","note":"Nhỏ dầu, quay tới một vòng thì lùi nửa vòng để bẻ phoi.","by":"thread"}]},
]
buy=[
 {"name":"Nhôm định hình 2020 rãnh 6, cây 2 m","size":["2000 mm","20 mm","20 mm"],"color":"#c9ccd1","pieces":["nhom_2020.part"],
  "step":{"mark":{"title":"Đánh dấu nhôm 2020","note":"Ghi chiều dài lên từng đoạn bằng bút lông.\nNhiều cửa hàng nhận cắt sẵn; nếu đặt cắt thì yêu cầu sai số không quá 0,2 mm."},"title":"Cắt nhôm 2020","note":"Các thanh cùng loại phải dài bằng nhau: kẹp chung và cắt theo cữ chặn.\nDũa bavia. Taro M5 lỗ giữa ở hai đầu mọi thanh 340, cột 248, dầm 330, tay 380 và trụ 330 cả hai đầu.\nKhoan lỗ 5 mm xuyên thanh đối diện ở mỗi mối nối ngầm để luồn lục giác.","with":"circular"}},
 {"name":"Nhôm tấm cắt laser theo file","note":"Tấm gá, má khoang, tấm xe, tấm hông, má hông, khay mạch, tấm mũi tay. Tải file ở mục Parts. Tấm có hốc hoặc bẻ góc thì gửi file STEP.","count":1},
 {"name":"Hai tấm nhôm phay CNC theo file STEP","note":"Tấm đế trụ dày 6 mm và tấm xe nâng dày 6 mm: có hốc vòng bi và lỗ chìm cả hai mặt. Góc lõm để dao bo 3 mm cũng được","count":1},
 {"name":"Thép dẹt đen 15 x 5 mm, thanh 500 mm","size":["500 mm","15 mm","5 mm"],"color":"#8b8f94","pieces":[{"part":"la_cang.part","size":["190 mm","15 mm"],"count":2}],"step":{"title":"Cắt thép dẹt cho hai lá càng","note":"Cắt dư 5 mm mỗi thanh, rồi mài đúng chiều dài sau khi bẻ. Đeo kính.","with":"hand"}},
 {"name":"Nhôm góc L 40 x 20 x 2 mm, thanh 500 mm","size":["500 mm","40 mm","20 mm"],"color":"#c9ccd1","pieces":["chan_sau.part"],"step":{"title":"Cắt nhôm góc cho ke chặn sau","note":"Bốn đoạn 90 mm. Dũa bavia, khoan hai lỗ 5,4 mm.","with":"hand"}},
 {"name":"Nhôm góc L 30 x 30 x 5 mm, dài 400 mm","note":"Phôi cho hai ke đỡ tay 173 mm; phay hạ cánh còn 22 x 28 mm, mặt bắt con trượt phải phẳng","count":1},
 {"name":"Nhựa PETG-CF, cuộn 1 kg","count":2},
 {"name":"Đầu phun thép cứng 0,4 mm","note":"PETG-CF mài mòn đầu đồng. Bỏ qua nếu máy đã có.","count":1},
 {"name":"Vít M5x12 đầu nấm lục giác","note":"Cho các mối nối ngầm","count":40},
 {"name":"Vít M5x8 và M5x10 đầu nấm","note":"Tấm hông, tấm gá, gá in 3D","count":80},
 {"name":"Đai ốc chữ T thả rãnh 6, M5","count":90},
 {"name":"Đai ốc chữ T thả rãnh 6, M3","note":"Cho ray MGN12","count":50},
 {"name":"Bộ vít M3 dài 8, 10, 12 mm","note":"Mỗi loại khoảng 60 con, thép 12.9","count":1},
 {"name":"Vít M5x35 kèm long đen rộng 5x20x1,2","note":"Nẹp nóc vào đỉnh cột","count":3},
 {"name":"Vít M5x30 đầu nấm kèm long đen 5x20x1,2","note":"Nẹp nóc sau bên phải, dưới hộp nút dừng","count":1},
 {"name":"Vít M5x12 kèm đai ốc M5","note":"Vòm bánh vào tấm hông và giá vòm","count":8},
 {"name":"Bộ vít M4 dài 10, 12, 16 mm","note":"Mỗi loại khoảng 20 con","count":1},
 {"name":"Vít M3x25 đầu trụ cho nắp che","note":"Nắp che puly ngang","count":2},
 {"name":"Vít M5x10 và M5x16 đầu chìm","note":"Tấm mũi tay, chân trụ, gối trên vít me","count":18},
 {"name":"Vít M5x20 và đai ốc M5 tự hãm","note":"Gá puly căng trục ngang vào má hông","count":2},
 {"name":"Tấm cao su dày 1 mm, 50 x 50 mm","note":"Dán hai mặt ụ chặn tay","count":1},
 {"name":"Ốc cấy nhiệt M3 và M4 cho nhựa","note":"Mỗi loại khoảng 30 con","count":1},
 {"name":"Cột đệm nhựa M3","note":"Cho các mạch trong hai khay","count":40},
 {"name":"Gioăng cao su chữ U cho mép nhôm 2 mm, 1 m","note":"Bọc mép dưới và các góc khoét của hai khay mạch","count":1},
 {"name":"Vít M4x16 và đai ốc M4 tự hãm","note":"Bắt gối ổ bi bánh","count":16},
 {"name":"Vít M3x12 kèm long đen dày 1 mm","note":"Treo động cơ bánh và động cơ băng tải","count":20},
 {"name":"Vít M3x25 đầu trụ","note":"Giữ bánh vào trục, thay cho M3x30 cũ","count":4},
 {"name":"Vít hãm M4x5 đầu bằng","note":"Khóa trục động cơ vào trục bánh","count":4},
 {"name":"Keo khóa ren loại vừa","count":1},
 {"name":"Băng PTFE dày 0,1 mm","note":"Dán lên đường trượt đai của khoang","count":1},
 {"name":"Dây dẹt silicone 12 lõi 26 AWG, 2 m","note":"Cho hai động cơ và hai công tắc trên tay trượt","count":1},
 {"name":"Cáp USB-A sang USB-C loại mảnh, 1,5 m","note":"Loại dẹt hoặc đường kính tối đa 3 mm, chịu uốn bán kính 8 mm. Thử truyền ảnh D435i trước khi lắp","count":1},
 {"name":"Dây điện silicone 12, 16 và 20 AWG","note":"Đỏ và đen. 12 AWG cho đoạn pin, cầu chì tổng, bo nguồn","count":1},
 {"name":"Đầu nối XT60","note":"Hai đầu cái cho hai pin, một đầu cho bo nguồn. Hai đầu phía robot đã tính riêng","count":3},
 {"name":"Cầu chì dẹt ATO 25 A và 5 A","note":"Một cái 25 A, hai cái 5 A, thêm dự phòng","count":6},
 {"name":"Tụ hóa 470 µF 35 V","note":"Gắn sát chân VMOT","count":1},
 {"name":"Cáp PicoBlade 1.25 mm 4 chân, loại chia hai","note":"Nối bo F4 với bốn MiniPID","count":2},
 {"name":"Giắc JST XH 4 chân và XH 2 chân, kèm dây","note":"STEP/DIR, công tắc, dò line, nút dừng","count":14},
 {"name":"Giắc JST PH 6 chân kèm dây","note":"Từ MiniPID tới động cơ","count":8},
 {"name":"Dây kèm giắc DC cho Jetson, chân giữa 2,5 mm","note":"Đo jack trên Dev Kit trước khi mua","count":1},
 {"name":"Mạch mở rộng chân MCP23017, I2C, 3,3 V","note":"Cho tám cảm biến pallet","count":1},
 {"name":"Cell BAK INR21700-45D, 4500 mAh","note":"Chỉ mua khi tự đóng pin: 8 cell mỗi pin, cùng lô. Mua nơi uy tín, hỏi tài liệu của hãng về dòng xả","count":16},
 {"name":"Mạch BMS 4S Li-ion 30 A có cân bằng","note":"Đo trước: phải nằm lọt trong khối pin 94 x 52 x 78 mm","count":2},
 {"name":"Giá cell 21700, băng niken, giấy cách điện, màng co","note":"Đủ cho hai pin. Tiết diện niken tính theo dòng 25 A","count":1},
 {"name":"Bộ sạc cân bằng 4S Li-ion, 16,8 V","count":1},
 {"name":"Túi chống cháy để sạc pin Li-ion","count":2},
 {"name":"Đai ốc tán rút M4, thân 6 mm","note":"Vào tấm hông, cho vít tai của nắp pin","count":4},
 {"name":"Vít M4x12 đầu chìm và đai ốc M4 tự hãm","note":"Bắt hai hộc pin vào khay","count":8},
 {"name":"Nhựa PETG thường, không sợi carbon","note":"Khoảng 0,3 kg cho hai hộc pin","count":1},
 {"name":"Vít M3x6 đầu chìm","note":"Tấm treo vào mặt động cơ GA25","count":8},
 {"name":"Vít hãm M3x3","note":"Khóa trục động cơ GA25 vào khớp 8 mm","count":4},
 {"name":"Keo dán trục Loctite 638, 10 ml","count":1},
 {"name":"Mỡ cho ray trượt và vít me","count":1}]
tools=["Bộ lục giác 2, 2,5, 3 và 4 mm","Khoan và mũi 3,3, 4,2, 5 mm","Taro M4 và M5","Ê tô, dũa, ê ke","Thước cặp","Mỏ hàn, kìm tuốt và kìm bấm cos","Kìm mở phe ngoài","Đồng hồ vạn năng","Máy in Bambu Lab H2S"]
before=[
 {"title":"Đo bánh cũ trước khi đặt tiện trục","note":"Trục bánh và gối ổ bi vẽ theo file CAD cũ, chưa đo trên bánh thật.\nTháo một bánh và đo: hốc lục giác (12 mm, sâu khoảng 5 mm), hốc tròn quanh nó ở phía động cơ (đường kính ít nhất 42 mm, sâu ít nhất 10 mm), trục động cơ 6 mm dài 21,5 mm.\nLệch thì sửa mô hình rồi mới đặt gia công. Nên tiện thử một bộ, lắp vừa rồi mới làm ba bộ còn lại."},
 {"title":"Đo lại pallet và động cơ cũ","note":"Cửa pallet phải rộng ít nhất 17 mm và cao ít nhất 8 mm để lá càng lọt vào.\nĐo khoảng cách lỗ vít ở mặt JGB37-520 và GA25-370, so với bản vẽ tấm gá trước khi gửi cắt."},
 {"title":"Sấy nhựa PETG-CF","note":"Sấy ở nhiệt độ ghi trên cuộn nhựa, thường khoảng 65 °C trong 8 giờ.\nIn thử một gá nhỏ và ướm vít trước khi in hết."}]
tab={"title":"Build it","about":"Mua, cắt, in và lắp robot theo thứ tự","show":"build","format":"2.126","buy":buy,"tools":tools,"before":before,"making":making,"steps":S,"flexible":flexible}
json.dump(tab,open(sys.argv[1],"w",encoding="utf-8"),ensure_ascii=False,indent=1)
