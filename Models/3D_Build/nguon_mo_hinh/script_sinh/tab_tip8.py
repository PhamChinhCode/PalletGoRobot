import json,copy
d=json.load(open("parked/simulate_tipping.tab.txt",encoding="utf8"))
FX=['tay.dai','ngang.dai_omega','tru.dai_quay']; D=d["design"]
D["hollow"]=["nang.la[0]","nang.la[1]"]; D["flexible"]=FX
D["standIns"]={**{k:[] for k in FX},**{k:v for k,v in D["standIns"].items() if k.startswith(("tang","banh")) and "_keo" not in k},**{f"tang_{t}.{k}":[] for t in(1,2) for k in("khop","dem_dc","cot_dc","ga_dc","ga_dc_trai")},
 # mat mang do dai: thieu no thi chan pallet lot xuong canh dai trong mo phong
 **{f"tang_{t}.mang_{k}":[{"box":[104,216,3],"at":[0,110,-2.4]}] for t in(1,2) for k in("phai","trai")}}
L=d["let"]; tay="(tay.grams + tru.grams + nang.grams)"
L["lat_tien"]="9.81 * (152 + doc) / cao"; L["cao_nang"]="cao + nang.grams * 188 / m_tong"
L["doc_tho"]=f"(all.grams * all.y - 192 * {tay} - 419 * kien) / (all.grams + kien)"
L["cao_tho"]="(all.grams * all.z + 46 * nang.grams + 177 * kien) / (all.grams + kien)"
L["lat_tho"]="9.81 * (152 + doc_tho) / cao_tho"
tr=dict(d["props"]["kien_a1"]); tr["at"]=["design",0,-419,137.3]; S=d["scenes"]
none={k:None for k in d["props"]}
ro=copy.deepcopy(S[0]["readouts"]); ro[0]["text"]="{lat_tho:1} m/s²"
J={"truc_day":{"friction":"60 N","start":192},"truc_nang":{"friction":"60 N","start":156.5}}
cam={"from":[62,12],"at":[0,-350,200],"span":1700}
st=[{"t":.3,"for":"300 mm / (0.3 * v)","carry":"design","to":[0,-150,1],"lift":0,"hand":False,"throw":True,"button":"Chạy chậm rồi phanh","restarts":True}]
S.append({"title":"Tay thò hết, phanh","joints":J,"seconds":5,"expect":["design stays upright","kien_tay on nang"],"readouts":ro,"camera":cam,"props":{**none,"kien_tay":tr},"steps":st})
st2=copy.deepcopy(st); st2[0]["button"]="Chạy chậm rồi vấp"
S.append({"title":"Tay thò hết, vấp gờ","joints":J,"seconds":5,"expect":["design stays upright"],"readouts":ro,"camera":cam,"props":{**none,"kien_tay":tr,"go":{"material":"Steel","fixed":True,"at":[0,-322,0],"shapes":[{"box":[900,20,15],"round":2,"at":[0,0,7.5],"color":"#f07a1a"}]}},"steps":st2})
json.dump(d,open("project/simulate_tipping.tab.txt","w",encoding="utf8"),ensure_ascii=False)
