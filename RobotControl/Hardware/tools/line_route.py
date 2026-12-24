"""Di day 2 lop (luoi 0.25 mm, Dijkstra, go va di lai) cho thanh do line. DRC cua KiCad moi la ket luan cuoi."""
import heapq, math, random, time
import numpy as np
import pcbnew as pn
GR, CL = 0.25, 0.2
VD, VH = 0.7, 0.35

def route(b, OX, OY, W, H, widths, seed=1, tmax=230):
    nx, ny = int(W/GR)+1, int(H/GR)+1
    X, Y = np.meshgrid(np.arange(nx)*GR, np.arange(ny)*GR, indexing='ij')
    m = pn.ToMM; fixed = []; pads = {}
    for p in b.GetPads():
        bb = p.GetBoundingBox(); r = (m(bb.GetLeft())-OX, m(bb.GetTop())-OY, m(bb.GetRight())-OX, m(bb.GetBottom())-OY)
        ly = [i for i, l in enumerate((pn.F_Cu, pn.B_Cu)) if p.IsOnLayer(l)]; tht = p.GetDrillSize().x > 0
        if p.GetAttribute() == pn.PAD_ATTRIB_NPTH: ly = [0, 1]; r = (r[0]-.1, r[1]-.1, r[2]+.1, r[3]+.1)
        fixed.append((ly, p.GetNetname(), r, tht))
        if p.GetNetname() and not p.GetNetname().startswith('unconnected'):
            c = p.GetPosition(); i, j = round((m(c.x)-OX)/GR), round((m(c.y)-OY)/GR)
            pads.setdefault(p.GetNetname(), []).append(((i, j), ly, tht, (m(c.x)-OX, m(c.y)-OY)))
    def drect(r):
        dx = np.maximum(np.maximum(r[0]-X, X-r[2]), 0); dy = np.maximum(np.maximum(r[1]-Y, Y-r[3]), 0); return np.hypot(dx, dy)
    D = [(ly, n, drect(r), t) for ly, n, r, t in fixed]
    edge = np.minimum(np.minimum(X, W-X), np.minimum(Y, H-Y))
    hard = {}
    def gethard(net, w):
        if net not in hard:
            tr = np.repeat((edge < .45+w/2)[None], 2, 0); via = edge < .45+VD/2
            for ly, n, d, t in D:
                if n != net:
                    for l in ly: tr[l] |= d < CL+w/2+.005
                    via |= d < CL+VD/2+.005
                else: via |= d < (.26+VD/2 if not t else .5+VD/2)   # khong dat via trong pad
            hard[net] = tr, via
        return hard[net]
    def segd(s):
        x1, y1, x2, y2 = s; dx, dy = x2-x1, y2-y1; L = dx*dx+dy*dy
        t = np.clip(((X-x1)*dx+(Y-y1)*dy)/L, 0, 1) if L else 0
        return np.hypot(X-x1-t*dx, Y-y1-t*dy)
    done = {}      # net -> (segs[(l,x1,y1,x2,y2)], vias[(x,y)], dist track[2], dist via)
    hist = np.zeros((2, nx, ny))
    rnd = random.Random(seed); state = {'n': 0}
    def one(net):
        w = widths.get(net, .25); tr, via = gethard(net, w)
        pf = 3 + .25*state['n']; soft = np.zeros((2, nx, ny)); vs = np.zeros((nx, ny))
        for n, (s, v, dt, dv, w2) in done.items():
            for l in (0, 1): soft[l] += (np.minimum(dt[l]-w2/2, dv-VD/2) < CL+w/2+.005)*pf
            vs += (np.minimum(np.minimum(dt[0], dt[1])-w2/2, dv-VD/2-.05) < CL+VD/2+.005)*2*pf
        cost = (1+soft+hist).ravel().tolist(); blk = tr.ravel().tolist(); vb = via.ravel().tolist(); vc = vs.ravel().tolist(); N = nx*ny
        gnd = net == 'GND'; segs, vias = [], []
        P = pads[net]; todo = list(range(len(P)))
        def cells(k): (i, j), ly, t, _ = P[k]; return [l*N+i*ny+j for l in ly]
        if gnd: jobs = [([c for c in cells(k)], None, k) for k in todo if not P[k][2]]
        else: tree = set(cells(0)); todo.remove(0); jobs = None
        def search(src, goal):
            dist = {s: 0 for s in src}; prev = {}
            if goal:
                gi = [(g % N)//ny for g in goal]; gj = [(g % N) % ny for g in goal]; T = list(set(zip(gi, gj)))
                hm = np.full((nx, ny), 1e9); I, J = np.ogrid[:nx, :ny]
                for a, e in T: di, dj = abs(I-a), abs(J-e); hm = np.minimum(hm, np.maximum(di, dj)+.41*np.minimum(di, dj))
                hv = hm.ravel().tolist()
            else: hv = [0]*N
            q = [(hv[s % N], s) for s in src]; heapq.heapify(q); shut = set()
            while q:
                d, u = heapq.heappop(q)
                if u in shut: continue
                shut.add(u); d = dist[u]
                if (goal is None and u in prev and prev[u] % N == u % N) or (goal is not None and u in goal):
                    path = [u]
                    while u in prev: u = prev[u]; path.append(u)
                    return path[::-1]
                l, r = divmod(u, N); i, j = divmod(r, ny)
                for di, dj, c in ((1,0,1),(-1,0,1),(0,1,1),(0,-1,1),(1,1,1.42),(1,-1,1.42),(-1,1,1.42),(-1,-1,1.42)):
                    a, e = i+di, j+dj
                    if 0 <= a < nx and 0 <= e < ny:
                        v = l*N+a*ny+e
                        if blk[v] and not (goal and v in goal): continue
                        nd = d+c*cost[v]
                        if nd < dist.get(v, 1e18): dist[v] = nd; prev[v] = u; heapq.heappush(q, (nd+hv[v % N], v))
                if not vb[r]:
                    v = (1-l)*N+r
                    if not blk[v]:
                        nd = d+8+vc[r]
                        if nd < dist.get(v, 1e18): dist[v] = nd; prev[v] = u; heapq.heappush(q, (nd+hv[v % N], v))
            return None
        def emit(path):
            q = [((u % N)//ny*GR, (u % N) % ny*GR, u//N) for u in path]; k = 0
            while k < len(q)-1:
                a, c = q[k], q[k+1]
                if a[2] != c[2]: vias.append((a[0], a[1])); k += 1; continue
                e = k+1
                while e+1 < len(q) and q[e+1][2] == a[2] and abs(q[e+1][0]-q[e][0]-(c[0]-a[0])) < 1e-6 and abs(q[e+1][1]-q[e][1]-(c[1]-a[1])) < 1e-6: e += 1
                segs.append((a[2], a[0], a[1], q[e][0], q[e][1])); k = e
        def stub(k, l):
            (i, j), _, _, (px, py) = P[k]
            if abs(px-i*GR)+abs(py-j*GR) > 1e-3: segs.append((l, px, py, i*GR, j*GR))
        if gnd:
            for src, _, k in jobs:
                pth = search(src, None)
                if pth is None: return None
                emit(pth); stub(k, pth[0]//N)
        else:
            first = True
            while todo:
                goal = {c: k for k in todo for c in cells(k)}; pth = search(tree, goal)
                if pth is None: print('  bi', net); return None
                k = goal[pth[-1]]; emit(pth); stub(k, pth[-1]//N); tree |= set(pth) | set(cells(k)); todo.remove(k)
                if first:
                    for l in {pth[0]//N}: stub(0, l)
                    first = False
        INF = np.full((nx, ny), 99.); dt = [INF.copy(), INF.copy()]; dv = INF.copy()
        for l, *s in segs: dt[l] = np.minimum(dt[l], segd(s))
        for x, y in vias: dv = np.minimum(dv, np.hypot(X-x, Y-y))
        return segs, vias, dt, dv, w
    def clash(a, c):
        A, C_ = done[a], done[c]; bad = False
        for l in (0, 1):
            for s in A[0]:
                if s[0] == l:
                    n = max(1, int(math.hypot(s[3]-s[1], s[4]-s[2])/GR+.5))
                    for t in range(n+1):
                        i, j = round((s[1]+(s[3]-s[1])*t/n)/GR), round((s[2]+(s[4]-s[2])*t/n)/GR)
                        if min(C_[2][l][i, j]-C_[4]/2, C_[3][i, j]-VD/2) < CL+A[4]/2-.001: hist[l, i, j] += 1.5; bad = True
        for x, y in A[1]:
            i, j = round(x/GR), round(y/GR)
            if min(C_[2][0][i, j]-C_[4]/2, C_[2][1][i, j]-C_[4]/2, C_[3][i, j]-VD/2-.05) < CL+VD/2-.001: hist[:, i, j] += 1.5; bad = True
        return bad
    def span(n): xs = [p[0][0] for p in pads[n]]; return max(xs)-min(xs)
    order = sorted((n for n in pads if len(pads[n]) > 1), key=lambda n: (n == 'GND', span(n)*rnd.uniform(.7, 1.3)))
    q = list(order); t0 = time.time(); cnt = 0
    while q and time.time()-t0 < tmax:
        n = q.pop(0); state['n'] = cnt; r = one(n); cnt += 1
        if r is None: print('KHONG DI DUOC', n); continue
        done[n] = r
        for o in [o for o in done if o != n and (clash(n, o) or clash(o, n))]: del done[o]; q.append(o)
    print(f'{len(done)}/{len(order)} net, {cnt} luot, {time.time()-t0:.0f}s, con lai {q}')
    for n, (segs, vias, _, _, w) in done.items():
        ni = b.FindNet(n)
        for l, x1, y1, x2, y2 in segs:
            t = pn.PCB_TRACK(b); t.SetStart(pn.VECTOR2I(pn.FromMM(OX+x1), pn.FromMM(OY+y1))); t.SetEnd(pn.VECTOR2I(pn.FromMM(OX+x2), pn.FromMM(OY+y2)))
            t.SetWidth(pn.FromMM(w)); t.SetLayer((pn.F_Cu, pn.B_Cu)[l]); t.SetNet(ni); b.Add(t)
        for x, y in vias:
            v = pn.PCB_VIA(b); v.SetPosition(pn.VECTOR2I(pn.FromMM(OX+x), pn.FromMM(OY+y))); v.SetWidth(pn.FromMM(VD)); v.SetDrill(pn.FromMM(VH)); v.SetNet(ni); b.Add(v)
    return not q and len(done) == len(order)
