import re,glob
for f in glob.glob("cad2-e50f/project/*.part.txt"):
    s=open(f,encoding="utf8",newline="").read()
    t=re.sub(r"density: ([\d.]+) kg/m3",lambda m:"density: %s g/mm3"%("%.6f"%(float(m[1])/1e6)).rstrip("0"),s)
    if t!=s: open(f,"w",encoding="utf8",newline="").write(t)
