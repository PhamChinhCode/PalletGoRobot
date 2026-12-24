import re,sys
B=[]
for l in open("bodies.txt",encoding="utf8"):
    m=re.match(r'"([^"]+)".*?x (-?[\d.]+)\.\.(-?[\d.]+), y (-?[\d.]+)\.\.(-?[\d.]+), z (-?[\d.]+)\.\.(-?[\d.]+) mm.*?([\d.]+) (k?g)$',l.strip())
    if m:
        v=[float(x) for x in m.groups()[1:7]]; B.append((m[1],float(m[8])*(1000 if m[9]=="kg" else 1),[(v[0]+v[1])/2,(v[2]+v[3])/2,(v[4]+v[5])/2]))
def grp(f): 
    L=[b for b in B if f(b[0])]; M=sum(b[1] for b in L); return M,[sum(b[1]*b[2][i] for b in L)/M for i in range(3)]
if __name__=="__main__":
    print(len(B))
    for g in("ngang.","tay.","tru.","nang."): print(g,grp(lambda n:n.startswith(g)))
    print("static",grp(lambda n:not n.startswith(("ngang.","tay.","tru.","nang.")))); print("all",grp(lambda n:True))
