import re,json,sys
b={}
for l in open(sys.argv[1],encoding="utf8"):
    m=re.match(r'"([^"]+)".*?x (-?[\d.]+)\.\.(-?[\d.]+), y (-?[\d.]+)\.\.(-?[\d.]+), z (-?[\d.]+)\.\.(-?[\d.]+) mm',l)
    if m: g=[float(x) for x in m.groups()[1:]]; b[m[1]]=((g[0]+g[1])/2,(g[2]+g[3])/2,g[5])
from parts8 import MACH
O={"P":(142,115+MACH["phai"]["mach_nguon"][0],160,1),"F":(142,115+MACH["phai"]["mach_f4"][0],268,1),"D":(-141,68,281,-1),"J":(-144,34.5,175.5,-1)}  # mach dung: x cua mach doc theo y robot
X=[-44,-31.7,-19.3,-7,5.3,17.7,30]
def pt(a):
    if isinstance(a,str): return b[a]
    k=a[0]
    if k in O: o=O[k]; return (o[0],o[1]+o[3]*a[1],o[2]+a[2])
    if k=="M": u,v,q=MACH["phai"]["minipid"][a[1]]; return (142,115+u-a[3],v+a[2]) if q else (142,115+u+a[2],v+a[3])
P=lambda i,s=-1:("P",X[i],34*s); F=lambda i,s=-1:("F",X[i],34*s)
D=lambda i:("D",-36+24*i,-22)
def multi(seg,col):
    n=len(seg); 
    def pick(v):
        s=v[-1]
        for i in range(n-2,-1,-1): s=f"if(u < {(i+.5)/(n-1):.3f}, {v[i]}, {s})"
        return s
    A=[[],[],[]]
    for a,c in seg:
        p,q=pt(a),pt(c); h=min(45,12+.12*sum((p[i]-q[i])**2 for i in range(3))**.5)
        for i in range(3): A[i].append(f"{p[i]:.0f} + {q[i]-p[i]:.0f} * t"+(f" + {h:.0f} * sin(180 * t)" if i==2 else ""))
    return {"path":[pick(v) for v in A],"lines":n,"speed":"120 mm/s","color":col}
rows=[]; SEG={}
def row(n,v,note,parts,col,fls=None,warn=False,look=None):
    d={"name":n,"value":v,"note":note,"parts":parts,"color":col}
    if fls: d["flows"]=[multi([f[:2] for f in fls],col)]; SEG.setdefault(col,[]).extend(f[:2] for f in fls)
    if warn: d["warn"]="1"
    d["zoom"]=True
    rows.append(d)
C=dict(red="#d23b35",ora="#f0701e",yel="#e0a800",gre="#2f9e54",blu="#2f6fd0",pur="#8a4fd0",gra="#6b7280")
row("Pin phải: động lực","4S2P, cầu chì 25 A","Pin bên phải nuôi bo nguồn, bo F4, động cơ DC và trục bước. Dây dương qua cầu chì tổng 25 A ngay trên hộc pin, rồi mới tới XT60 của bo nguồn (nhận 2S đến 6S). 25 A là trị số khởi đầu, đo dòng thật rồi chọn lại. Dây 12 AWG. Không nối song song hai pin.",["hop_phai.pin","hop_phai.xt60","hop_phai.cau_chi_tong","hop_phai.mach_nguon"],C["red"],[("hop_phai.xt60","hop_phai.cau_chi_tong"),("hop_phai.cau_chi_tong",("P",46,0))])
row("Nút dừng khẩn","NC, cắt VM","Hai dây vào đầu XH-2P của bo nguồn. Nhấn nút hoặc đứt dây đều cắt VM bằng phần cứng; Jetson và bo F4 vẫn có điện.",["gam.dung_khan"],C["yel"],[("gam.dung_khan",P(0,1))])
row("MiniPID","cần 4, có 2","Tám động cơ DC cần 4 mạch, tài liệu mặc định có 2. Bo nguồn chỉ có 2 cổng VM, mỗi cổng 10 A, nên hai mạch chung một cổng. Coi chừng ngược cực: bo nguồn 1 là dương, 2 là GND; J1 của MiniPID 1 là GND, 2 là VIN.",["hop_phai.minipid"],C["red"],[(P(4,1),("M",0,-21,8)),(P(4,1),("M",1,-21,8)),(P(5,1),("M",2,-21,8)),(P(5,1),("M",3,-21,8))],True)
row("Động cơ bánh","2 MiniPID","J2, J3: 1 OUT1, 2 GND, 3 ENC_A, 4 ENC_B, 5 +3V3, 6 OUT2. Encoder được cấp 3,3 V, hãy kiểm tra encoder cũ có chạy ở mức này không.",["gam.dc_banh"],C["blu"],[(("M",n,22,s*8),f"gam.dc_banh[{k}]") for n,s,k in((0,-1,0),(0,1,1),(2,-1,2),(2,1,3))])
row("Động cơ băng tải","2 MiniPID nữa","Mỗi tầng khoang một MiniPID, hai động cơ GA25. Cùng thứ tự chân J2, J3 như động cơ bánh.",["tang_1.dc","tang_2.dc"],C["pur"],[(("M",n,22,s*8),f"tang_{t}.dc[{k}]") for n,s,t,k in((1,-1,1,0),(1,1,1,1),(3,-1,2,0),(3,1,2,1))])
row("Bus F4, MiniPID","UART hoặc I2C","UART: PC6 TX, PC7 RX tới J5. I2C1: PB6 SCL, PB7 SDA tới J6. Mỗi loại có 2 giắc nên cần cáp chia và ID riêng. Không lắp R11, R12 trên MiniPID.",["hop_phai.mach_f4"],C["gre"],[(F(4+n//2),("M",n,-21,-8)) for n in range(4)])
row("Bo nguồn, bo F4","cáp 2x4","Chân 1, 2: VIN_F4. 3, 4, 8: GND. 5: I2C1_SDA. 6: I2C1_SCL. 7: PMU_INT. F4 phải ghi HEARTBEAT mỗi 200 ms, quá hạn thì VM bị cắt.",["hop_phai.mach_nguon","hop_phai.mach_f4"],C["gra"],[(P(1,1),F(6),C["gra"],8)])
row("Pin trái: Jetson","4S2P, cầu chì 5 A","Pin bên trái chỉ nuôi Jetson: qua cầu chì 5 A, công tắc riêng và bộ nguồn 12 V, vào jack DC (tài liệu NVIDIA ghi 9 đến 20 V). Nút dừng khẩn và SW1 không cắt nhánh này: tắt công tắc riêng và rút pin khi cất xe.",["hop_trai.pin","hop_trai.xt60","hop_trai.cau_chi_jetson","hop_trai.nut","hop_trai.nguon_jetson","hop_trai.jetson"],C["ora"],[("hop_trai.xt60","hop_trai.cau_chi_jetson"),("hop_trai.cau_chi_jetson","hop_trai.nut"),("hop_trai.nut","hop_trai.nguon_jetson"),("hop_trai.nguon_jetson",("J",40,-34))])
row("GND chung","một dây 16 AWG","Nối cực âm của bộ nguồn 12 V bên trái với GND của bo nguồn bên phải, để dòng về không chạy qua cáp USB. Chỉ nối GND, không nối hai cực dương.",["hop_phai.mach_nguon","hop_trai.nguon_jetson"],C["gra"],[(("P",46,-3),"hop_trai.nguon_jetson")])
row("USB của Jetson","F4 và D435i","Bo F4 nối USB-C dữ liệu (CDC). Camera D435i dùng cáp USB 3, đi dọc trụ rồi theo tay chữ L, chừa dây cho góc quay 180 độ và 192 mm hành trình tay.",["nang.camera","hop_trai.jetson"],C["gra"],[(F(0),("J",8,-35)),("nang.camera",("J",-34,-36))])
row("STEP và DIR","4 cổng","ENC1 PE9/PE11, ENC2 PA0/PA1, STEP3 PA2/PA3 (cắt JP6, JP7), STEP4 PB0/PB1 (cắt JP8, JP9). Chân 1 GND, 2 VCC, 3 STEP, 4 DIR. EN chung vào PD4. Thứ tự đề xuất: ngang, quay, nâng, kéo tay.",["hop_trai.driver_buoc"],C["yel"],[(F(i,1),D(i)) for i in range(4)]+[(F(4,1),("D",46,-22),C["gra"],1)])
row("Nguồn TMC2209","VM, cầu chì 5 A","VMOT rẽ từ cổng VM thứ hai qua cầu chì riêng 5 A, nên nút dừng khẩn cắt luôn bốn trục. Tụ 470 µF 35 V sát VMOT. Cả cổng phải dưới 10 A, đo trước khi chạy đủ tải.",["hop_phai.cau_chi_buoc","ngang_tinh.dc","tru.dc_quay","tru.dc_nang","ngang.dc_tay"],C["ora"],[(P(5,1),"hop_phai.cau_chi_buoc"),("hop_phai.cau_chi_buoc",("D",-46,-22))]+[(D(i),n) for i,n in enumerate(("ngang_tinh.dc","tru.dc_quay","tru.dc_nang","ngang.dc_tay"))])
row("Công tắc gốc","LIM1 đến LIM4","Nối giữa chân 3 và chân 1 (GND). Đề xuất: LIM1 PE2 ngang, LIM2 PE7 quay, LIM3 PD11 nâng, LIM4 PE13 kéo tay.",["ngang_tinh.cong_tac","tay.cong_tac","tru.cong_tac","ngang.cong_tac"],C["ora"],[(F(i),n) for i,n in((1,"ngang_tinh.cong_tac"),(2,"tay.cong_tac"),(3,"tru.cong_tac"),(6,"ngang.cong_tac"))])
row("Cảm biến pallet","8, còn 4 ngõ","Sau công tắc gốc, bốn cổng LIM chỉ còn 4 ngõ vào cho 8 cảm biến. Đề xuất mạch mở rộng MCP23017 trên I2C2. Dây chưa vẽ vì chưa chốt.",["tang_1.mat","tang_2.mat"],C["red"],None,True)
row("Dò line","I2C, 9 mắt","Ba thanh tự làm, mỗi thanh một STM32F103, 9 mắt, slave I2C 400 kHz trên I2C2 của F4 (PB10, PB11, 3,3 V). Đặt chân PB15, PB14 cho địa chỉ 0x10, 0x11, 0x12. Không lắp điện trở kéo lên trên thanh. Chỉ có một cổng nên cần cáp chia ba.",["gam.line","gam.line_doc"],C["gre"],[(F(5,1),n) for n in("gam.line[0]","gam.line[1]","gam.line_doc")])
tab={"title":"Show wiring","about":"Dây nối giữa các bo và chỗ còn thiếu","show":"model","format":"2.126","headline":"2 chỗ cần xử lý trước",
"note":"Bấm từng dòng để xem dây và chân cắm. Đường dây và vị trí giắc chỉ để minh họa.",
"look":[-0.7,-0.6,1.1],"hide":["vo","banh_a","banh_b"],"faint":"rest","rows":rows,"flows":[multi(v,c) for c,v in SEG.items()]}
json.dump(tab,open(sys.argv[2],"w",encoding="utf8"),ensure_ascii=False,indent=1)
