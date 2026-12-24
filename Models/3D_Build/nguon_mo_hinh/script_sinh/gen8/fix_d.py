s=open("gen_build.py",encoding="utf8").read()
def r(a,b):
    global s
    assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
r('a("ngang.con_truot","ngang_tinh.ray[0]","-x")','a(["ngang.con_truot[1]","ngang.con_truot[3]"],"ngang_tinh.ray[0]","-x"),a(["ngang.con_truot[0]","ngang.con_truot[2]"],"ngang_tinh.ray[0]","-x")')
r('a("tru.kep_quay","tru.mam","-x",by="screw")','a("tru.kep_quay","tru.mam","+z",by="screw")')
r('Vặn vít me từ trên xuống qua đai ốc đồng. Trước khi cắm vào vòng bi ở đế, xỏ puly 20 răng đã lồng đai kín 160 mm.\\nẤn vòng bi 688 vào gối trên, bắt gối vào rãnh phải của trụ bằng hai vít M5x8 đầu chìm.','Ấn vòng bi 688 vào gối trên, bắt gối vào rãnh phải của trụ bằng hai vít M5x8 đầu chìm.\\nVặn vít me từ trên xuống qua vòng bi trên và đai ốc đồng. Trước khi cắm vào vòng bi ở đế, xỏ puly 20 răng đã lồng đai kín 160 mm.')
r('[a("tru.puly_vit","tru.bi[0]","+z"),a("tru.dai_nang","tru.puly_vit","+z"),a("tru.vit_me","tru.bi[0]","+z"),a("tru.bi[1]","tru.goi_tren","+z",by="press"),a("tru.goi_tren","tru.tru","+x",by="screw")]','[a("tru.bi[1]","tru.goi_tren","+z",by="press"),a("tru.goi_tren","tru.tru","+x",by="screw"),a("tru.puly_vit","tru.bi[0]","+z"),a("tru.dai_nang","tru.puly_vit","+z"),a("tru.vit_me","tru.bi[0]","+z")]')
r('rồi đặt lên bốn cột đồng M3x10,5.','rồi đặt lên bốn cột đồng M3x10,5. Trục động cơ chỉ được nhô 7,5 mm trên tấm, dài hơn thì mài bớt, vì tấm đế trụ quét sát ngay phía trên.')
open("gen_build.py","w",encoding="utf8",newline="\n").write(s)
