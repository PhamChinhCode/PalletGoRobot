"""Dat linh kien + di day PCB thanh do line. Chay bang python cua KiCad 10:
  python line_pcb.py place, finish, stitch, islands, silk (lan luot)"""
import os, sys, subprocess, tempfile, json
import xml.etree.ElementTree as ET
import pcbnew as pn, line_route
D = os.path.normpath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'LineSensor'))
B = os.path.join(D, 'LineSensor.kicad_pcb'); KB = r'C:/Program Files/KiCad/10.0/'
OX, OY, W, HH, PITCH = 50, 50, 144, 30, 15
mm = pn.FromMM
def V(x, y): return pn.VECTOR2I(mm(OX + x), mm(OY + y))
XC = [12 + PITCH*i for i in range(9)]

def place():
    net = os.path.join(tempfile.gettempdir(), 'line_net.xml')
    subprocess.run([KB+'bin/kicad-cli.exe', 'sch', 'export', 'netlist', '--format', 'kicadxml', '-o', net, D+'/LineSensor.kicad_sch'], check=True, capture_output=True)
    root = ET.parse(net).getroot()
    pos = {'J1': (12, 20.7, 0), 'J2': (124.5, 20.7, 0), 'C1': (25, 21, 90), 'U1': (31, 21, 0), 'C2': (37.3, 21, 90), 'C3': (40, 21, 90),
           'FB1': (84.5, 16.5, 0), 'C4': (80, 17, 90), 'C5': (77, 14.6, 0), 'U2': (72, 22, 180), 'C6': (65.2, 16, 90), 'C7': (65, 27, 90), 'C8': (78.6, 27, 90),
           'Y1': (93, 26, 180), 'C9': (87, 21.2, 0), 'C10': (99, 21.2, 0), 'R1': (90, 17, 0), 'C11': (95, 17, 0), 'R2': (72, 28.6, 0),
           'R3': (102, 17, 0), 'D1': (107, 17, 0), 'J3': (60.5, 17, 0), 'JP1': (46, 20, 0), 'JP2': (46, 24.5, 0), 'SW1': (108, 25.5, 0), 'SW2': (116.9, 25.5, 0)}
    bot = {}
    for i, x in enumerate(XC):
        k = 4 + 3*i
        pos[f'R{k}'] = (x + 4.6, 10, 180); pos[f'R{k+1}'] = (x - 4.6, 10, 0); pos[f'C{12+i}'] = (x, 10, 0)
        bot[f'D{2+i}'] = (x, 13, 180); bot[f'R{k+2}'] = (x, 6, 0)
    b = pn.NewBoard(B)
    ds = b.GetDesignSettings(); ds.m_TrackMinWidth = mm(0.2); ds.m_MinClearance = mm(0.2); ds.m_ViasMinSize = mm(0.6); ds.m_CopperEdgeClearance = mm(0.4)
    nc = ds.m_NetSettings.GetDefaultNetclass(); nc.SetClearance(mm(0.2)); nc.SetTrackWidth(mm(0.25)); nc.SetViaDiameter(mm(0.7)); nc.SetViaDrill(mm(0.35))
    p = pn.NETCLASS('Power'); p.SetClearance(mm(0.2)); p.SetTrackWidth(mm(0.5)); p.SetViaDiameter(mm(0.8)); p.SetViaDrill(mm(0.4))
    ds.m_NetSettings.SetNetclass('Power', p); ds.m_NetSettings.SetNetclassPatternAssignment('+5V', 'Power')
    nets, pin = {}, {}
    for e in root.iter('net'):
        ni = pn.NETINFO_ITEM(b, e.get('name')); b.Add(ni); nets[e.get('name')] = ni
        for q in e.iter('node'): pin[q.get('ref'), q.get('pin')] = ni
    for c in root.find('components'):
        ref = c.get('ref'); lib, fpn = c.findtext('footprint').split(':')
        f = pn.FootprintLoad(KB+f'share/kicad/footprints/{lib}.pretty', fpn)
        f.SetFPID(pn.LIB_ID(lib, fpn)); f.SetReference(ref); f.SetValue(c.findtext('value')); f.SetPath(pn.KIID_PATH('/' + c.findtext('tstamps')))
        b.Add(f)
        for q in f.Pads():
            if (ref, q.GetNumber()) in pin: q.SetNet(pin[ref, q.GetNumber()])
        x, y, r = pos.get(ref) or bot[ref]
        f.SetPosition(V(x, y)); f.SetOrientationDegrees(r)
        if ref in bot:
            f.Flip(V(x, y), pn.FLIP_DIRECTION_LEFT_RIGHT)
            cx = sum(q.GetPosition().x for q in f.Pads()) / 2
            f.Move(pn.VECTOR2I(int(V(x, y).x - cx), 0))
        t = f.Reference(); t.SetTextSize(pn.VECTOR2I(mm(.8), mm(.8))); t.SetTextThickness(mm(.13))
    for i, (x, y) in enumerate([(5, 5), (139, 5), (5, 25), (139, 25)]):
        f = pn.FootprintLoad(KB+'share/kicad/footprints/MountingHole.pretty', 'MountingHole_3.2mm_M3')
        f.SetReference(f'H{i+1}'); f.SetPosition(V(x, y)); f.Reference().SetVisible(False); f.SetAttributes(pn.FP_EXCLUDE_FROM_BOM | pn.FP_EXCLUDE_FROM_POS_FILES | pn.FP_BOARD_ONLY); b.Add(f)
    r = pn.PCB_SHAPE(b, pn.SHAPE_T_RECT); r.SetStart(V(0, 0)); r.SetEnd(V(W, HH)); r.SetLayer(pn.Edge_Cuts); r.SetWidth(mm(.1)); b.Add(r)
    b.BuildConnectivity(); b.Save(B)

def text(b, s, x, y, h=1.0, layer=pn.F_SilkS, rot=0):
    t = pn.PCB_TEXT(b); t.SetText(s); t.SetPosition(V(x, y)); t.SetLayer(layer); t.SetTextSize(pn.VECTOR2I(mm(h), mm(h))); t.SetTextThickness(mm(h*.15))
    t.SetTextAngleDegrees(rot); t.SetMirrored(layer == pn.B_SilkS); b.Add(t)

def finish():
    b = pn.LoadBoard(B); ok = (line_route.route(b, OX, OY, W, HH, {'+5V': .5}, seed=int(os.environ.get('SEED', 4)))); print('di day', ok)
    if not ok: sys.exit(1)
    out = os.environ.get('OUTB', B)
    for ly in (pn.F_Cu, pn.B_Cu):
        z = pn.ZONE(b); z.SetLayer(ly); z.SetNet(b.FindNet('GND')); o = z.Outline(); o.NewOutline()
        for x, y in ((.5, .5), (W-.5, .5), (W-.5, HH-.5), (.5, HH-.5)): o.Append(V(x, y))
        z.SetLocalClearance(mm(.25)); z.SetMinThickness(mm(.25)); z.SetThermalReliefGap(mm(.3)); z.SetThermalReliefSpokeWidth(mm(.4))
        z.SetIslandRemovalMode(pn.ISLAND_REMOVAL_MODE_ALWAYS); b.Add(z)
    for i, x in enumerate(XC):
        text(b, f'CH{i}', x, 1.8); text(b, str(i), x, 1.8, 1.2, pn.B_SilkS)
    text(b, 'LINE 9CH V1.0', 31, 27.8, 1.0)
    for j, x in ((1, 12), (2, 124.5)):
        for k, s in enumerate(('GND', '5V', 'SDA', 'SCL')): text(b, s, x + 2.5*k, 17, .8)
    for k, s in enumerate(('3V3', 'DIO', 'CLK', 'RST', 'GND')): text(b, s, 57.2, 17 + 2.54*k, .8)
    text(b, 'A0+A1=0x10', 46, 27, .8); text(b, 'A1=0x11 A0=0x12', 46, 28.6, .8)
    text(b, 'SANG', 108, 21.6, .9); text(b, 'TOI', 116.9, 21.6, .9)
    for q in b.FindFootprintByReference('U2').Pads():
        if q.GetNetname() == 'GND': q.SetLocalZoneConnection(pn.ZONE_CONNECTION_FULL)
    pn.ZONE_FILLER(b).Fill(b.Zones()); b.Save(out)
def stitch():
    """Via GND noi hai mat dong o moi cho trong, luoi 1 mm, cach nhau it nhat 4 mm (2 mm quanh U2)."""
    f_ = os.environ.get('OUTB', B); b = pn.LoadBoard(f_); g = b.FindNet('GND'); put = []; R = .35
    pads = [q for q in b.GetPads()]; tr = list(b.GetTracks()); dr = [d for f in b.GetFootprints() for d in f.GraphicalItems() if d.IsOnLayer(pn.F_SilkS)]
    for t in tr:
        if t.Type() == pn.PCB_VIA_T and t.GetNetname() == 'GND': put.append(((pn.ToMM(t.GetPosition().x)-OX), (pn.ToMM(t.GetPosition().y)-OY)))
    n = 0
    for i in range(2, 2*W-2):
        for j in range(2, 2*HH-2):
            x, y = i*.5, j*.5; c = V(x, y); gap = 2 if 55 < x < 90 else 4
            if any((x-a)**2+(y-e)**2 < gap**2 for a, e in put): continue
            if any(q.HitTest(c, mm(R+.3)) for q in pads) or any(t.HitTest(c, mm(R+(.22 if t.GetNetname() != 'GND' else .1))) for t in tr): continue
            v = pn.PCB_VIA(b); v.SetPosition(c); v.SetWidth(mm(2*R)); v.SetDrill(mm(.35)); v.SetNet(g); b.Add(v); put.append((x, y)); n += 1
    print('them', n, 'via GND')
    k = pn.ZONE(b); k.SetIsRuleArea(True); k.SetLayer(pn.B_Cu); k.SetDoNotAllowZoneFills(True)   # manh dong vun giua J2.1 va J2.2
    k.SetDoNotAllowTracks(False); k.SetDoNotAllowVias(False); k.SetDoNotAllowPads(False); k.SetDoNotAllowFootprints(False)
    o = k.Outline(); o.NewOutline(); [o.Append(V(*c)) for c in ((125.4, 19.8), (126.4, 19.8), (126.4, 22.1), (125.4, 22.1))]; b.Add(k)
    for r in ('JP1', 'JP2'): f = b.FindFootprintByReference(r); f.SetAttributes(f.GetAttributes() & ~pn.FP_EXCLUDE_FROM_BOM)
    pn.ZONE_FILLER(b).Fill(b.Zones()); b.Save(f_)

def islands():
    """Noi GND cua C14, roi kiem moi chan GND thuoc mot nhom duy nhat (theo hinh dong that); bo via GND thua."""
    f_ = os.environ.get('OUTB', B); b = pn.LoadBoard(f_); g = b.FindNet('GND'); L2 = (pn.F_Cu, pn.B_Cu)
    pts = [(44.25, 10.5), (44.6, 10.166), (45.65, 11.216), (45.65, 13)]
    for u, v in zip(pts, pts[1:]):
        t = pn.PCB_TRACK(b); t.SetStart(V(*u)); t.SetEnd(V(*v)); t.SetWidth(mm(.2)); t.SetLayer(pn.B_Cu); t.SetNet(g); b.Add(t)
    pn.ZONE_FILLER(b).Fill(b.Zones()); N = []
    for z in b.Zones():
        if z.GetIsRuleArea(): continue
        s = z.GetFilledPolysList(z.GetLayer())
        for i in range(s.OutlineCount()): q = pn.SHAPE_POLY_SET(); q.AddOutline(s.Outline(i)); N.append((None, {z.GetLayer(): q}))
    nz = len(N)
    for q in list(b.GetPads()) + list(b.GetTracks()):
        if q.GetNetname() != 'GND': continue
        d = {}
        for l in L2:
            if q.IsOnLayer(l): d[l] = pn.SHAPE_POLY_SET(); q.TransformShapeToPolygon(d[l], l, 0, mm(.005), pn.ERROR_INSIDE)
        N.append((q, d))
    par = list(range(len(N)))
    def f(i):
        while par[i] != i: i = par[i]
        return i
    box = [{l: q.BBox() for l, q in d.items()} for _, d in N]
    for i in range(len(N)):
        for j in range(max(i+1, nz), len(N)):
            if f(i) != f(j) and any(l in N[j][1] and box[i][l].Intersects(box[j][l]) and inter(N[i][1][l], N[j][1][l]) for l in N[i][1]): par[f(j)] = f(i)
    grp = {}
    for i in range(len(N)): grp.setdefault(f(i), []).append(N[i][0])
    for v in sorted(grp.values(), key=len)[:-1]:
        if any(q is not None and q.GetClass() == 'PAD' for q in v): sys.exit('co chan GND chua noi')
        for q in v:
            if q is not None: print('bo via thua', q.GetPosition()); b.Delete(q)
    pn.ZONE_FILLER(b).Fill(b.Zones()); b.Save(f_); print('moi chan GND da noi')
def inter(a, c):
    p = pn.SHAPE_POLY_SET(a); p.BooleanIntersection(c); return p.Area() > 1e6

def silk():
    """Dat lai chu vi tri linh kien cho khoi de len pad va chu khac."""
    f_ = os.environ.get('OUTB', B); b = pn.LoadBoard(f_); g = mm(.12)
    def box(o): x = o.GetBoundingBox(); x.Inflate(g); return x
    for ly, cu in ((pn.F_SilkS, pn.F_Cu), (pn.B_SilkS, pn.B_Cu)):
        obs = [box(q) for q in b.GetPads() if q.IsOnLayer(cu) or q.GetDrillSize().x]
        obs += [box(d) for d in b.GetDrawings() if d.GetLayer() == ly]
        for f in b.GetFootprints(): obs += [box(d) for d in f.GraphicalItems() if d.GetLayer() == ly and d.GetClass() != 'PCB_TEXT']
        for f in sorted(b.GetFootprints(), key=lambda f: f.GetReference()):
            t = f.Reference()
            if t.GetLayer() != ly or not t.IsVisible(): continue
            c = f.GetPosition(); best = None
            if f.GetPadCount() == 2: c = pn.VECTOR2I(sum(q.GetPosition().x for q in f.Pads())//2, sum(q.GetPosition().y for q in f.Pads())//2)
            for r in [i*.25 for i in range(0, 34)]:
                for k in range(16):
                    import math
                    t.SetPosition(pn.VECTOR2I(c.x+mm(r*math.cos(k*math.pi/8)), c.y+mm(r*math.sin(k*math.pi/8))))
                    x = box(t)
                    if x.GetLeft() < mm(OX+.3) or x.GetRight() > mm(OX+W-.3) or x.GetTop() < mm(OY+.3) or x.GetBottom() > mm(OY+HH-.3): continue
                    if not any(x.Intersects(o) for o in obs): best = x; break
                if best: break
            if best: obs.append(best)
            else: print('khong co cho cho', f.GetReference())
    b.Save(f_)
globals()[sys.argv[1]]()
