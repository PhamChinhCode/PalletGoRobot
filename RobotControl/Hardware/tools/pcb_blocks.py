"""Generate separated, intra-block optimized 2-layer PCBs for MainBoard_F4 and PowerBoard.

Run with KiCad 10 Python:
    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" Hardware\\tools\\pcb_blocks.py
"""
import json
import math
import os
import xml.etree.ElementTree as ET
import pcbnew

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
KICAD_FP = r"C:\Program Files\KiCad\10.0\share\kicad\footprints"
TEMPLATE_PCB = os.path.join(ROOT, "backup_truoc_sua_pcb", "MainBoard_F4", "MainBoard_F4.kicad_pcb")
if not os.path.exists(TEMPLATE_PCB):
    TEMPLATE_PCB = os.path.join(ROOT, "MainBoard_F4", "MainBoard_F4.kicad_pcb")


def mm(v):
    return int(round(v * 1_000_000))


LOCAL_CY = {}


def load_fp(fp_id, proj_dir):
    lib, fp_name = fp_id.split(":", 1)
    fp = None
    local_dir = os.path.join(proj_dir, lib + ".pretty")
    if os.path.isdir(local_dir):
        fp = pcbnew.FootprintLoad(local_dir, fp_name)
    if fp is None:
        sys_dir = os.path.join(KICAD_FP, lib + ".pretty")
        if os.path.isdir(sys_dir):
            fp = pcbnew.FootprintLoad(sys_dir, fp_name)
    if fp is None:
        raise FileNotFoundError(f"Footprint not found: {fp_id}")
    if fp_id not in LOCAL_CY:
        pts = []
        for gi in fp.GraphicalItems():
            if gi.GetLayerName() == "F.CrtYd":
                bb = gi.GetBoundingBox()
                pts.append((bb.GetLeft() / 1e6, bb.GetTop() / 1e6, bb.GetRight() / 1e6, bb.GetBottom() / 1e6))
        if pts:
            LOCAL_CY[fp_id] = (min(p[0] for p in pts), min(p[1] for p in pts), max(p[2] for p in pts), max(p[3] for p in pts))
        else:
            bb = fp.GetBoundingBox(False, False)
            LOCAL_CY[fp_id] = (bb.GetLeft() / 1e6, bb.GetTop() / 1e6, bb.GetRight() / 1e6, bb.GetBottom() / 1e6)
    return fp


def parse_netlist(xml_path):
    tree = ET.parse(xml_path)
    root = tree.getroot()
    sheet_uuid = ""
    sh = root.find("./design/sheet")
    if sh is not None and sh.get("tstamppath"):
        sheet_uuid = sh.get("tstamppath")
    comps = {}
    for c in root.iter("comp"):
        ref = c.get("ref")
        val = c.findtext("value") or ""
        fp_id = c.findtext("footprint") or ""
        tstamp = c.findtext("tstamp") or ""
        spath = ""
        sp = c.find("sheetpath")
        if sp is not None and sp.get("tstamps"):
            spath = sp.get("tstamps")
        full_path = (spath.rstrip("/") + "/" + tstamp) if tstamp else ""
        fields = {}
        for f in c.findall("./fields/field"):
            fields[f.get("name")] = f.text or ""
        comps[ref] = {
            "ref": ref,
            "value": val,
            "fp": fp_id,
            "path": full_path,
            "fields": fields,
        }
    pad_nets = {}  # (ref, pin) -> net_name
    nets = []
    for n in root.iter("net"):
        net_name = n.get("name")
        nets.append(net_name)
        for node in n.iter("node"):
            pad_nets[(node.get("ref"), node.get("pin"))] = net_name
    return comps, pad_nets, nets, sheet_uuid


def make_empty_board(name, rev):
    b = pcbnew.LoadBoard(TEMPLATE_PCB)
    b.DeleteAllFootprints()
    # Remove old nets cleanly
    ni = b.GetNetInfo()
    for net in list(ni.NetsByName().values()):
        if net.GetNetCode() != 0:
            b.RemoveNative(net)
    b.GetProperties()["BOARD_NAME"] = name
    b.GetProperties()["REV"] = rev
    try:
        b.SetPageSettings(pcbnew.PAGE_INFO("A2"))
    except Exception:
        pass
    return b


def setup_footprint(fp, comp, pad_nets, net_map):
    fp.SetReference(comp["ref"])
    fp.SetValue(comp["value"])
    if comp["path"]:
        fp.SetPath(pcbnew.KIID_PATH(comp["path"]))
    for fname in ("MPN", "Manufacturer", "LCSC", "Description"):
        if fname in comp["fields"] and comp["fields"][fname]:
            fp.SetField(fname, comp["fields"][fname])
    # Tidy Reference & Value text
    ref_t = fp.Reference()
    ref_t.SetLayer(pcbnew.F_SilkS)
    ref_t.SetTextSize(pcbnew.VECTOR2I(mm(0.75), mm(0.75)))
    ref_t.SetTextThickness(mm(0.11))
    ref_t.SetVisible(True)
    for fld in fp.GetFields():
        if fld.GetName() != "Reference":
            fld.SetVisible(False)
    for pad in fp.Pads():
        pnum = pad.GetNumber()
        nname = pad_nets.get((comp["ref"], pnum))
        if nname and nname in net_map:
            pad.SetNet(net_map[nname])


def rotated_bbox(fp, x_mm, y_mm, rot_deg):
    """Compute world-space courtyard bbox (x1, y1, x2, y2) in mm when fp is at (x_mm, y_mm, rot_deg)."""
    x1, y1, x2, y2 = LOCAL_CY[fp._fp_id]
    a = math.radians(-rot_deg)  # KiCad CCW positive, y down
    ca, sa = math.cos(a), math.sin(a)
    corners = [(x1, y1), (x2, y1), (x2, y2), (x1, y2)]
    xs = [x_mm + cx * ca - cy * sa for cx, cy in corners]
    ys = [y_mm + cx * sa + cy * ca for cx, cy in corners]
    return (min(xs), min(ys), max(xs), max(ys))


def pad_world_xy(fp, pad_num):
    for p in fp.Pads():
        if p.GetNumber() == str(pad_num):
            pos = p.GetPosition()
            return (pos.x / 1e6, pos.y / 1e6)
    return None


def place_fp(fp, x_mm, y_mm, rot_deg=0):
    fp.SetPosition(pcbnew.VECTOR2I(mm(x_mm), mm(y_mm)))
    fp.SetOrientationDegrees(rot_deg)


def set_ref_offset(fp, dx=0.0, dy=0.0, rot_deg=None):
    r = fp.Reference()
    r.SetPosition(pcbnew.VECTOR2I(mm(fp.GetPosition().x / 1e6 + dx), mm(fp.GetPosition().y / 1e6 + dy)))
    if rot_deg is not None:
        r.SetTextAngleDegrees(rot_deg)


def resolve_block_overlaps(fps_in_block, margin=0.35):
    """Check and minimally push overlapping footprints apart only if needed (preserves intentional tight placement)."""
    # First check exact courtyard overlaps
    overlaps = []
    n = len(fps_in_block)
    for i in range(n):
        for j in range(i + 1, n):
            fi, fj = fps_in_block[i], fps_in_block[j]
            bi = rotated_bbox(fi, fi.GetPosition().x / 1e6, fi.GetPosition().y / 1e6, fi.GetOrientationDegrees())
            bj = rotated_bbox(fj, fj.GetPosition().x / 1e6, fj.GetPosition().y / 1e6, fj.GetOrientationDegrees())
            if (bi[0] < bj[2] + margin and bj[0] < bi[2] + margin and
                    bi[1] < bj[3] + margin and bj[1] < bi[3] + margin):
                overlaps.append((fi.GetReference(), fj.GetReference(), bi, bj))
    return overlaps


def auto_resolve(fps_in_block, margin=0.35, max_iter=80):
    """Push any overlapping passives/ICs gently along minimum-penetration axis."""
    for _ in range(max_iter):
        moved = False
        n = len(fps_in_block)
        for i in range(n):
            for j in range(i + 1, n):
                fi, fj = fps_in_block[i], fps_in_block[j]
                xi, yi = fi.GetPosition().x / 1e6, fi.GetPosition().y / 1e6
                xj, yj = fj.GetPosition().x / 1e6, fj.GetPosition().y / 1e6
                bi = rotated_bbox(fi, xi, yi, fi.GetOrientationDegrees())
                bj = rotated_bbox(fj, xj, yj, fj.GetOrientationDegrees())
                ox = min(bi[2], bj[2]) - max(bi[0], bj[0]) + margin
                oy = min(bi[3], bj[3]) - max(bi[1], bj[1]) + margin
                if ox > 0 and oy > 0:
                    # Prefer keeping larger/anchor parts fixed (earlier in list or more pads)
                    wi = 0 if len(fi.Pads()) >= 6 or len(fi.Pads()) < len(fj.Pads()) else 0.5
                    wj = 1.0 - wi
                    if len(fi.Pads()) == len(fj.Pads()):
                        wi, wj = 0.5, 0.5
                    if ox < oy:
                        sgn = 1.0 if (xj + x_center(bj) * 0 >= xi) else -1.0
                        if (bi[0] + bi[2]) <= (bj[0] + bj[2]):
                            sgn = 1.0
                        else:
                            sgn = -1.0
                        fi.SetPosition(pcbnew.VECTOR2I(mm(xi - sgn * ox * wi), mm(yi)))
                        fj.SetPosition(pcbnew.VECTOR2I(mm(xj + sgn * ox * wj), mm(yj)))
                    else:
                        if (bi[1] + bi[3]) <= (bj[1] + bj[3]):
                            sgn = 1.0
                        else:
                            sgn = -1.0
                        fi.SetPosition(pcbnew.VECTOR2I(mm(xi), mm(yi - sgn * oy * wi)))
                        fj.SetPosition(pcbnew.VECTOR2I(mm(xj), mm(yj + sgn * oy * wj)))
                    moved = True
        if not moved:
            break


def x_center(b):
    return (b[0] + b[2]) / 2


# ==============================================================================
# Helper builders for common sub-circuits (local coords relative to block origin)
# ==============================================================================

def place_tps54560_buck(F, refs_map, x0=0.0, y0=0.0):
    """Optimal placement for a TPS54560BDDA 5A buck converter block.
    refs_map keys: u, cin1, cin2, cin_hf, en_r, en_pd, q_en(opt), rt, comp_r, comp_c, comp_cp,
                   boot_c, diode, ind, cout1, cout2, cout3, cout_hf, fb1, fb2, fbx(opt), jp(opt),
                   led_r, led, shunt(opt), out_conn, cc1(opt), cc2(opt), out_type('usbc'|'kf128'|'polyfuse'),
                   pf(opt), pf_c(opt)
    """
    # Input caps on left (aligned to VIN pin 2 at (-2.56, -0.64))
    place_fp(F[refs_map["cin_hf"]], x0 - 6.2, y0 - 0.8, 90)
    place_fp(F[refs_map["cin1"]], x0 - 10.2, y0 - 2.0, 90)
    place_fp(F[refs_map["cin2"]], x0 - 14.2, y0 - 2.0, 90)

    # TPS54560BDDA centered at (x0, y0)
    place_fp(F[refs_map["u"]], x0, y0, 0)

    # EN/RT/COMP cluster below IC (pins 3, 4 on left, 6, 5 on right)
    place_fp(F[refs_map["rt"]], x0 - 3.0, y0 + 5.0, 0)
    if "en_r" in refs_map and refs_map["en_r"]:
        place_fp(F[refs_map["en_r"]], x0 - 7.0, y0 + 2.8, 0)
        place_fp(F[refs_map["en_pd"]], x0 - 7.0, y0 + 5.0, 0)
    if "q_en" in refs_map and refs_map["q_en"]:
        place_fp(F[refs_map["q_en"]], x0 - 11.2, y0 + 4.5, 90)

    # COMP network (pins 6) below-right
    place_fp(F[refs_map["comp_cp"]], x0 + 1.5, y0 + 5.0, 90)
    place_fp(F[refs_map["comp_r"]], x0 + 4.0, y0 + 5.0, 90)
    place_fp(F[refs_map["comp_c"]], x0 + 6.5, y0 + 5.0, 90)

    # BOOT cap bridging pin 1 (-2.56, -1.91) and pin 8 (+2.56, -1.91) right above IC
    place_fp(F[refs_map["boot_c"]], x0, y0 - 4.2, 0)

    # Freewheeling Schottky B560C (D_SMC: pad 1=K at -3.4, pad 2=A at +3.4)
    # Rotate 270 -> K at top (near SW), A at bottom (GND)
    place_fp(F[refs_map["diode"]], x0 + 8.5, y0 - 3.5, 270)

    # Inductor 6.8uH (SRP1245A: pads +-5.55) directly right of SW & diode K
    place_fp(F[refs_map["ind"]], x0 + 20.5, y0 - 2.0, 0)

    # Output caps right after inductor (+5V side at x0+26.05)
    place_fp(F[refs_map["cout_hf"]], x0 + 30.2, y0 - 4.0, 90)
    place_fp(F[refs_map["cout1"]], x0 + 33.8, y0 - 3.5, 90)
    place_fp(F[refs_map["cout2"]], x0 + 37.8, y0 - 3.5, 90)
    place_fp(F[refs_map["cout3"]], x0 + 41.8, y0 - 3.5, 90)

    # Feedback divider tucked below output caps -> routes cleanly back to FB pin 5
    place_fp(F[refs_map["fb1"]], x0 + 30.5, y0 + 2.5, 0)
    place_fp(F[refs_map["fb2"]], x0 + 30.5, y0 + 5.0, 0)
    if "fbx" in refs_map and refs_map["fbx"]:
        place_fp(F[refs_map["fbx"]], x0 + 34.5, y0 + 2.5, 0)
        place_fp(F[refs_map["jp"]], x0 + 34.5, y0 + 5.5, 0)

    # Status LED + resistor
    place_fp(F[refs_map["led_r"]], x0 + 39.5, y0 + 2.5, 0)
    place_fp(F[refs_map["led"]], x0 + 39.5, y0 + 5.0, 0)

    # Output stage
    x_out = x0 + 49.0
    if refs_map.get("shunt"):
        place_fp(F[refs_map["shunt"]], x_out, y0 - 2.0, 0)
        x_out += 9.5
    otype = refs_map.get("out_type")
    if otype == "usbc":
        place_fp(F[refs_map["cc1"]], x_out - 2.0, y0 - 6.5, 90)
        place_fp(F[refs_map["cc2"]], x_out + 2.0, y0 - 6.5, 90)
        place_fp(F[refs_map["out_conn"]], x_out + 1.0, y0 + 3.0, 0)
    elif otype == "kf128":
        place_fp(F[refs_map["out_conn"]], x_out + 3.0, y0 - 2.0, 90)
    elif otype == "polyfuse":
        place_fp(F[refs_map["pf"]], x0 + 49.0, y0 - 2.0, 0)
        place_fp(F[refs_map["pf_c"]], x0 + 55.5, y0 - 2.0, 90)


def place_lmr51606(F, u, cin1, cin2, cb, ind, cout1, cout2, fb1, fb2, x0=0.0, y0=0.0):
    """LMR51606 SOT-23-6: pins 1(CB), 2(GND), 3(FB) on left; 6(SW), 5(VIN), 4(EN) on right.
    Rotate 180 -> VIN/EN on left, CB/FB on right, SW on bottom-left? Wait: at 180 deg:
      pin 5 (VIN) = (-1.14, 0), pin 4 (EN) = (-1.14, -0.95), pin 6 (SW) = (-1.14, +0.95)
      pin 1 (CB) = (+1.14, +0.95), pin 2 (GND) = (+1.14, 0), pin 3 (FB) = (+1.14, -0.95)
    At 0 deg: left=(CB, GND, FB), right=(SW, VIN, EN).
    Actually at 0 deg, if input caps are on RIGHT/TOP and inductor is on RIGHT-TOP, OR at 180 deg if input is left and inductor is bottom/right:
    Even cleaner at 0 deg: VIN/EN on RIGHT -> let's rotate 180 so input is LEFT, then SW is (-1.14, +0.95) and CB is (+1.14, +0.95)!
    Wait: at 180 deg, SW(-1.14, +0.95) and CB(+1.14, +0.95) are BOTH on the BOTTOM edge, so CB cap bridges horizontally right underneath U, and L2 goes right from SW! Let's check FB(+1.14, -0.95): top-right!"""
    place_fp(F[u], x0, y0, 180)
    if cin1:
        place_fp(F[cin1], x0 - 7.5, y0 - 0.5, 90)
    if cin2:
        place_fp(F[cin2], x0 - 4.0, y0 - 0.5, 90)
    place_fp(F[cb], x0, y0 + 3.2, 0)
    place_fp(F[ind], x0 + 5.5, y0 + 2.0, 0)
    place_fp(F[cout1], x0 + 11.2, y0 + 2.0, 90)
    if cout2:
        place_fp(F[cout2], x0 + 14.5, y0 + 2.0, 90)
    place_fp(F[fb1], x0 + 6.5, y0 - 3.0, 0)
    place_fp(F[fb2], x0 + 10.5, y0 - 3.0, 0)


def place_mcu_decoupling(F, mcu_ref, cap_refs, vdda_refs, xtal_refs, extra_caps=()):
    """Place decoupling caps, VDDA filter, and crystal directly next to real MCU pad locations."""
    mcu = F[mcu_ref]
    mcx, mcy = mcu.GetPosition().x / 1e6, mcu.GetPosition().y / 1e6
    bb = rotated_bbox(mcu, mcx, mcy, mcu.GetOrientationDegrees())
    hw = (bb[2] - bb[0]) / 2.0
    hh = (bb[3] - bb[1]) / 2.0

    # Group VDD pads by side (N, E, S, W) excluding VDDA/VREF+
    vdd_pads = []
    vdda_pads = []
    osc_pads = []
    vcap_pads = {}
    for p in mcu.Pads():
        nn = p.GetNetname()
        pn = p.GetNetname()
        px, py = p.GetPosition().x / 1e6, p.GetPosition().y / 1e6
        if nn == "+3V3":
            vdd_pads.append((px, py))
        elif nn == "VDDA":
            vdda_pads.append((px, py))
        elif "PH0" in nn or "PH1" in nn or "PF0" in nn or "PF1" in nn:
            osc_pads.append((px, py))
        elif "VCAP" in nn:
            vcap_pads[nn] = (px, py)

    # Place one decoupling cap near each cluster of VDD pads
    # Sort vdd_pads by angle around MCU
    vdd_sorted = sorted(vdd_pads, key=lambda pt: math.atan2(pt[1] - mcy, pt[0] - mcx))
    # Pick evenly spaced targets matching len(cap_refs)
    for idx, cref in enumerate(cap_refs):
        if vdd_sorted:
            t = vdd_sorted[min(idx * len(vdd_sorted) // len(cap_refs), len(vdd_sorted) - 1)]
            dx, dy = t[0] - mcx, t[1] - mcy
        else:
            ang = idx * 2 * math.pi / len(cap_refs)
            dx, dy = math.cos(ang), math.sin(ang)
        if abs(dx) > abs(dy):
            sx = 1 if dx > 0 else -1
            cx = mcx + sx * (hw + 2.2)
            cy = t[1] if vdd_sorted else mcy
            rot = 90
        else:
            sy = 1 if dy > 0 else -1
            cx = t[0] if vdd_sorted else mcx
            cy = mcy + sy * (hh + 2.2)
            rot = 0
        place_fp(F[cref], cx, cy, rot)

    # VCAP caps (F407)
    for idx, (vname, cref) in enumerate(extra_caps):
        pt = vcap_pads.get(f"Net-(U3-{vname})") or vcap_pads.get(vname)
        if pt:
            dx, dy = pt[0] - mcx, pt[1] - mcy
            if abs(dx) > abs(dy):
                sx = 1 if dx > 0 else -1
                place_fp(F[cref], mcx + sx * (hw + 2.2), pt[1], 90)
            else:
                sy = 1 if dy > 0 else -1
                place_fp(F[cref], pt[0], mcy + sy * (hh + 2.2), 0)

    # VDDA filter (FB + 1uF + 100nF) near VDDA pads
    if vdda_pads:
        vx = sum(p[0] for p in vdda_pads) / len(vdda_pads)
        vy = sum(p[1] for p in vdda_pads) / len(vdda_pads)
        dx, dy = vx - mcx, vy - mcy
        fb_ref, c1_ref, c2_ref = vdda_refs
        if abs(dx) > abs(dy):
            sx = 1 if dx > 0 else -1
            place_fp(F[c2_ref], mcx + sx * (hw + 2.2), vy - 1.5, 90)
            place_fp(F[c1_ref], mcx + sx * (hw + 2.2), vy + 1.5, 90)
            place_fp(F[fb_ref], mcx + sx * (hw + 5.0), vy, 0)
        else:
            sy = 1 if dy > 0 else -1
            place_fp(F[c2_ref], vx - 1.5, mcy + sy * (hh + 2.2), 0)
            place_fp(F[c1_ref], vx + 1.5, mcy + sy * (hh + 2.2), 0)
            place_fp(F[fb_ref], vx, mcy + sy * (hh + 5.0), 90)

    # HSE crystal + 2 x 20pF near OSC pads
    if osc_pads:
        ox = sum(p[0] for p in osc_pads) / len(osc_pads)
        oy = sum(p[1] for p in osc_pads) / len(osc_pads)
        dx, dy = ox - mcx, oy - mcy
        y_ref, cl1_ref, cl2_ref = xtal_refs
        if abs(dx) > abs(dy):
            sx = 1 if dx > 0 else -1
            place_fp(F[y_ref], mcx + sx * (hw + 6.5), oy, 90)
            place_fp(F[cl1_ref], mcx + sx * (hw + 2.6), oy - 2.2, 0)
            place_fp(F[cl2_ref], mcx + sx * (hw + 2.6), oy + 2.2, 0)
        else:
            sy = 1 if dy > 0 else -1
            place_fp(F[y_ref], ox, mcy + sy * (hh + 6.5), 0)
            place_fp(F[cl1_ref], ox - 2.2, mcy + sy * (hh + 2.6), 90)
            place_fp(F[cl2_ref], ox + 2.2, mcy + sy * (hh + 2.6), 90)


# ==============================================================================
# POWERBOARD: 14 Blocks
# ==============================================================================

def layout_power_board(F):
    # Block 1: Input XT60 -> Q1/Q2 back-to-back -> SMAJ26A -> 2mR shunt -> caps + VBAT_SENSE
    # Above shunt: U2 (INA240) + C3; Below Q1/Q2: U1 (LM74502) + C1/C2/R1/SW1
    place_fp(F["J1"], -24.0, 2.0, 90)
    place_fp(F["Q1"], -10.0, 0.0, 180)   # Drain left (to J1), Source right
    place_fp(F["Q2"], -2.0, 0.0, 0)      # Source left (to Q1.S), Drain right
    place_fp(F["D1"], 5.0, 0.0, 270)     # SMAJ26A vertical
    place_fp(F["R2"], 13.0, 0.0, 0)      # 2mR WSK2512 horizontal along current flow
    place_fp(F["U2"], 13.0, -5.5, 180)   # INA240 pins 8,1 facing DOWN toward R2 Kelvin pads
    place_fp(F["C3"], 13.0, -9.8, 0)     # 100nF near U2 VCC (pin 6)
    place_fp(F["U1"], -6.0, 6.2, 90)     # LM74502 pins 5,6,8 facing UP toward Q1/Q2
    place_fp(F["C2"], -2.5, 6.2, 90)     # VCAP 100nF
    place_fp(F["C1"], -9.5, 6.2, 90)     # VS 100nF
    place_fp(F["R1"], -9.5, 9.8, 0)      # EN 100k
    place_fp(F["SW1"], -3.0, 11.2, 0)    # POWER slide switch
    place_fp(F["C4"], 21.0, 0.0, 90)     # 10uF 1210
    place_fp(F["C5"], 25.0, 0.0, 90)     # 100nF
    place_fp(F["C6"], 29.0, 0.0, 90)     # 100uF/35V
    place_fp(F["R3"], 34.0, -2.0, 0)     # 82k VBAT_SENSE
    place_fp(F["R4"], 34.0, 0.5, 0)      # 10k
    place_fp(F["C7"], 34.0, 3.0, 0)      # 100nF

    # Block 2: Dual LMR51606 (5V_AUX -> OR-ing -> 3V3)
    place_lmr51606(F, "U3", "C8", "C9", "C10", "L1", "C11", None, "R5", "R6", x0=0.0, y0=0.0)
    place_fp(F["D2"], 16.5, 2.0, 0)      # B5819W from 5V_AUX (K right)
    place_fp(F["D3"], 16.5, -1.5, 0)     # B5819W from VBUS_USB (K right)
    place_fp(F["C12"], 21.5, 0.5, 90)    # 10uF +5V_AUX
    place_lmr51606(F, "U4", None, None, "C13", "L2", "C14", "C15", "R7", "R8", x0=30.0, y0=0.0)

    # Block 3: STM32G431RBT6 + decoupling + VDDA + 16MHz crystal
    place_fp(F["U5"], 0.0, 0.0, 0)
    place_mcu_decoupling(
        F, "U5",
        cap_refs=("C16", "C17", "C18", "C19", "C20"),
        vdda_refs=("FB1", "C21", "C22"),
        xtal_refs=("Y1", "C23", "C24"),
    )

    # Block 4: Debug SWD, RESET, BOOT0, UART DBG
    place_fp(F["J2"], -10.0, -4.0, 0)
    place_fp(F["SW2"], 0.0, -2.0, 0)
    place_fp(F["C25"], 0.0, 2.0, 0)
    place_fp(F["SW3"], 0.0, 6.0, 0)
    place_fp(F["R9"], 0.0, 9.5, 0)
    place_fp(F["J3"], 10.0, -2.5, 0)

    # Block 5: USB-C PMU
    place_fp(F["J4"], 0.0, 3.0, 0)
    place_fp(F["R10"], -4.5, -5.0, 90)
    place_fp(F["R11"], 4.5, -5.0, 90)
    place_fp(F["U6"], 0.0, -5.0, 90)

    # Block 6: VM Motor rail: Q3 -> R14 (2mR) -> caps/sense -> 2 x 10A Fuses -> 2 x KF128
    place_fp(F["Q3"], -10.0, 0.0, 0)
    place_fp(F["U7"], -10.0, 6.2, 90)
    place_fp(F["C27"], -6.5, 6.2, 90)
    place_fp(F["C26"], -13.5, 6.2, 90)
    place_fp(F["R12"], -13.5, 9.8, 0)
    place_fp(F["R13"], -17.0, 9.8, 0)
    place_fp(F["Q4"], -17.0, 13.0, 0)     # ESTOP clamp AO3400A
    place_fp(F["SW4"], -7.5, 11.2, 0)     # MOTOR switch
    place_fp(F["R14"], 0.0, 0.0, 0)       # 2mR shunt
    place_fp(F["U8"], 0.0, -5.5, 180)     # INA240A2D facing R14 Kelvin pads
    place_fp(F["C28"], 0.0, -9.8, 0)
    place_fp(F["C29"], 8.0, 0.0, 90)      # 100uF/35V
    place_fp(F["C30"], 12.0, 0.0, 90)     # 100nF
    place_fp(F["R15"], 15.8, -2.5, 0)     # 82k VM_SENSE
    place_fp(F["R16"], 15.8, 0.0, 0)
    place_fp(F["C31"], 15.8, 2.5, 0)
    place_fp(F["F1"], 22.0, -5.0, 0)      # 10A fuse A
    place_fp(F["J5"], 38.0, -4.5, 90)     # KF128 MINIPID A
    place_fp(F["F2"], 22.0, 5.0, 0)       # 10A fuse B
    place_fp(F["J6"], 38.0, 6.5, 90)      # KF128 MINIPID B

    # Block 7: E-STOP
    place_fp(F["J7"], 0.0, 0.0, 0)
    place_fp(F["R17"], 0.0, -5.0, 0)
    place_fp(F["C32"], 4.0, -5.0, 0)

    # Block 8: Buck 5V/5A 5V_HOST -> USB-C
    place_tps54560_buck(F, {
        "u": "U9", "cin1": "C33", "cin2": "C34", "cin_hf": "C35",
        "en_r": "R18", "en_pd": "R19", "rt": "R20",
        "comp_cp": "C36", "comp_r": "R21", "comp_c": "C37",
        "boot_c": "C38", "diode": "D4", "ind": "L3",
        "cout1": "C39", "cout2": "C40", "cout3": "C41", "cout_hf": "C42",
        "fb1": "R22", "fb2": "R23", "led_r": "R24", "led": "D5",
        "shunt": "R25", "out_type": "usbc", "out_conn": "J8", "cc1": "R26", "cc2": "R27",
    })

    # Block 9: Buck VSERVO 5/6V 5A -> KF128
    place_tps54560_buck(F, {
        "u": "U10", "cin1": "C43", "cin2": "C44", "cin_hf": "C45",
        "en_r": "R28", "en_pd": "R29", "q_en": "Q5", "rt": "R30",
        "comp_cp": "C46", "comp_r": "R31", "comp_c": "C47",
        "boot_c": "C48", "diode": "D6", "ind": "L4",
        "cout1": "C49", "cout2": "C50", "cout3": "C51", "cout_hf": "C52",
        "fb1": "R32", "fb2": "R34", "fbx": "R33", "jp": "JP1", "led_r": "R35", "led": "D7",
        "shunt": "R36", "out_type": "kf128", "out_conn": "J9",
    })

    # Block 10: Buck VSBUS 7.4V 5A -> KF128
    place_tps54560_buck(F, {
        "u": "U11", "cin1": "C53", "cin2": "C54", "cin_hf": "C55",
        "en_r": "R37", "en_pd": "R38", "q_en": "Q6", "rt": "R39",
        "comp_cp": "C56", "comp_r": "R40", "comp_c": "C57",
        "boot_c": "C58", "diode": "D8", "ind": "L5",
        "cout1": "C59", "cout2": "C60", "cout3": "C61", "cout_hf": "C62",
        "fb1": "R41", "fb2": "R42", "led_r": "R43", "led": "D9",
        "shunt": "R44", "out_type": "kf128", "out_conn": "J10",
    })

    # Block 11: PAC1934 + NTC1/NTC2
    place_fp(F["U12"], 0.0, 0.0, 0)
    place_fp(F["C63"], -4.5, -1.0, 90)
    place_fp(F["R45"], 0.0, 4.5, 0)
    place_fp(F["R46"], 5.5, -2.5, 0)
    place_fp(F["R47"], 5.5, 0.0, 0)
    place_fp(F["R48"], 5.5, 2.5, 0)
    # NTC1 sub-unit
    place_fp(F["TH1"], 13.0, -2.5, 0)
    place_fp(F["R49"], 13.0, 0.0, 0)
    place_fp(F["C64"], 13.0, 2.5, 0)
    # NTC2 sub-unit
    place_fp(F["TH2"], 19.0, -2.5, 0)
    place_fp(F["R50"], 19.0, 0.0, 0)
    place_fp(F["C65"], 19.0, 2.5, 0)

    # Block 12: F4 LINK 2x4 + 2A Polyfuse + 10mR shunt + 6S hot-plug protection (2x10R + 100nF + SMAJ26A)
    place_fp(F["F3"], -14.0, 0.0, 0)
    place_fp(F["R51"], -3.0, 0.0, 0)
    place_fp(F["R52"], -6.5, -4.5, 90)   # 10R on PAC_S4P
    place_fp(F["R53"], 0.5, -4.5, 90)    # 10R on PAC_S4N
    place_fp(F["C66"], -3.0, -4.5, 0)    # 100nF diff filter
    place_fp(F["D10"], -3.0, -8.0, 0)    # SMAJ26A clamp
    place_fp(F["J11"], 8.0, -3.5, 0)

    # Block 13: HMI (PWR button, 6 LEDs, Buzzer, PMU EXT 2x4)
    place_fp(F["SW5"], -14.0, -3.0, 0)
    place_fp(F["R54"], -14.0, 1.0, 0)
    place_fp(F["C67"], -14.0, 3.5, 0)
    for idx, (rref, dref) in enumerate((
        ("R55", "D11"), ("R56", "D12"), ("R57", "D13"),
        ("R58", "D14"), ("R59", "D15"), ("R60", "D16"),
    )):
        yk = -6.0 + idx * 2.5
        place_fp(F[rref], -5.0, yk, 0)
        place_fp(F[dref], -0.5, yk, 0)
    place_fp(F["BZ1"], 10.0, -2.0, 0)
    place_fp(F["D17"], 10.0, 5.5, 0)
    place_fp(F["Q7"], 4.5, 5.5, 0)
    place_fp(F["R61"], 4.5, 9.0, 0)
    place_fp(F["R62"], 9.5, 9.0, 0)
    place_fp(F["J12"], 20.0, -3.5, 0)

    # Block 14: Mounting Holes M3
    for idx, href in enumerate(("H1", "H2", "H3", "H4")):
        place_fp(F[href], idx * 10.0, 0.0, 0)


# ==============================================================================
# MAINBOARD_F4: 20 Blocks
# ==============================================================================

def layout_f4_board(F):
    # Block 1: VIN_PMU / XH-2P -> F1 (2A 2920) -> Q1 (HD304P140S) + D1 + R1 -> D2 (SMAJ26A) -> caps -> VIN_SENSE
    place_fp(F["J1"], -22.0, -1.0, 90)
    place_fp(F["F1"], -13.0, 0.0, 0)
    place_fp(F["Q1"], -4.5, 0.0, 180)   # Drain left (to F1), Source right (to VIN)
    place_fp(F["D1"], -4.5, -4.2, 0)     # BZT52C10 right at Q1 Gate
    place_fp(F["R1"], -4.5, 4.2, 0)      # 10k Gate pull-down
    place_fp(F["D2"], 2.5, 0.0, 270)     # SMAJ26A
    place_fp(F["C1"], 7.5, 0.0, 90)      # 10uF 1210
    place_fp(F["C2"], 11.5, 0.0, 90)     # 100nF
    place_fp(F["R2"], 16.0, -2.0, 0)     # 82k VIN_SENSE
    place_fp(F["R3"], 16.0, 0.5, 0)      # 10k
    place_fp(F["C3"], 16.0, 3.0, 0)      # 100nF

    # Block 2: Buck 5V (TPS54560B) + Polyfuse 5V_IO (top), Dual-Schottky OR + Buck 3.3V (LMR51606) + Polyfuse 3V3_IO (bottom)
    place_tps54560_buck(F, {
        "u": "U1", "cin1": "C4", "cin2": "C5", "cin_hf": "C6",
        "rt": "R4", "comp_cp": "C7", "comp_r": "R5", "comp_c": "C8",
        "boot_c": "C9", "diode": "D3", "ind": "L1",
        "cout1": "C10", "cout2": "C11", "cout3": "C12", "cout_hf": "C13",
        "fb1": "R6", "fb2": "R7", "led_r": "R8", "led": "D4",
        "out_type": "polyfuse", "pf": "F2", "pf_c": "C14",
    }, x0=0.0, y0=0.0)
    # 3.3V section placed cleanly below (y0=+16.5)
    place_fp(F["D5"], -13.0, 14.5, 0)    # B5819W (+5V -> _V3IN)
    place_fp(F["D6"], -13.0, 18.0, 0)    # B5819W (VBUS_USB -> _V3IN)
    place_lmr51606(F, "U2", "C15", "C16", "C17", "L2", "C18", "C19", "R9", "R10", x0=0.0, y0=16.5)
    place_fp(F["R11"], 15.0, 13.5, 0)    # 1k 3V3 LED
    place_fp(F["D7"], 19.0, 13.5, 0)     # KT-0603R
    place_fp(F["F3"], 20.0, 18.5, 0)     # 500mA +3V3_IO polyfuse
    place_fp(F["C20"], 25.0, 18.5, 90)

    # Block 3: STM32F407VET6 + decoupling + VCAP + VDDA + 16MHz crystal
    place_fp(F["U3"], 0.0, 0.0, 0)
    place_mcu_decoupling(
        F, "U3",
        cap_refs=("C21", "C22", "C23", "C24", "C25", "C26", "C27", "C28"),
        vdda_refs=("FB1", "C29", "C30"),
        xtal_refs=("Y1", "C33", "C34"),
        extra_caps=(("VCAP_1", "C31"), ("VCAP_2", "C32")),
    )

    # Block 4: SWD / RESET / BOOT
    place_fp(F["J2"], -8.0, -5.0, 0)
    place_fp(F["SW1"], 2.0, -3.5, 0)
    place_fp(F["C35"], 2.0, 0.0, 0)
    place_fp(F["SW2"], 2.0, 4.5, 0)
    place_fp(F["R12"], 2.0, 8.0, 0)
    place_fp(F["R13"], 7.0, 8.0, 0)

    # Block 5: USB-C HOST LINK
    place_fp(F["J3"], 0.0, 3.0, 0)
    place_fp(F["R14"], -4.5, -5.0, 90)
    place_fp(F["R15"], 4.5, -5.0, 90)
    place_fp(F["U4"], 0.0, -5.0, 90)

    # Block 6: USB-C DEBUG + CH9102F
    place_fp(F["J4"], 0.0, 4.0, 0)
    place_fp(F["R16"], -4.5, -4.0, 90)
    place_fp(F["R17"], 4.5, -4.0, 90)
    place_fp(F["U5"], 0.0, -4.0, 90)
    place_fp(F["U6"], 0.0, -10.5, 0)
    place_fp(F["C36"], -5.5, -10.0, 90)
    place_fp(F["C37"], -5.5, -13.0, 90)
    place_fp(F["R18"], 5.5, -9.5, 0)
    place_fp(F["R19"], 5.5, -12.0, 0)

    # Block 7: USB-A HOST
    place_fp(F["J5"], -3.5, -2.0, 0)
    place_fp(F["U7"], 0.0, -6.5, 90)
    place_fp(F["F4"], -6.0, -6.5, 0)
    place_fp(F["C38"], -6.0, -10.5, 0)

    # Block 8: IMU ICM-42605
    place_fp(F["U8"], 0.0, 0.0, 0)
    place_fp(F["C40"], -4.0, -1.0, 90)
    place_fp(F["C41"], -4.0, 1.5, 90)
    place_fp(F["C39"], 4.0, 0.0, 90)
    place_fp(F["FB2"], 0.0, -4.0, 0)

    # Block 9: CAN SN65HVD230 -> 120R/JP1 -> SRV05-4 -> XH-3P
    place_fp(F["U9"], -10.0, 0.0, 0)
    place_fp(F["C42"], -15.5, -1.0, 90)
    place_fp(F["R20"], -3.5, -2.0, 0)
    place_fp(F["JP1"], -3.5, 1.5, 0)
    place_fp(F["U10"], 2.5, 0.0, 0)      # SRV05-4
    place_fp(F["J6"], 10.0, -2.5, 90)    # CAN XH-3P facing left

    # Block 10: Servo PWM x4 + Servo Bus x2 + KF128 VSERVO/VSBUS + NT1
    for idx, (jref, rref) in enumerate((("J7", "R21"), ("J8", "R22"), ("J9", "R23"), ("J10", "R24"))):
        xk = -18.0 + idx * 5.0
        place_fp(F[jref], xk, -5.0, 0)
        place_fp(F[rref], xk, 4.5, 90)
    place_fp(F["J11"], -18.0, 13.0, 0)
    place_fp(F["J12"], -9.0, 13.0, 0)
    place_fp(F["R25"], -18.0, 9.0, 0)
    place_fp(F["JP2"], -13.0, 9.0, 0)
    # VSERVO KF128 + 2x100uF + 100nF + SMAJ8.0A
    place_fp(F["J13"], 10.0, -5.0, 90)
    place_fp(F["C43"], 17.5, -6.5, 90)
    place_fp(F["C44"], 17.5, 1.0, 90)
    place_fp(F["C45"], 13.0, -10.5, 0)
    place_fp(F["D8"], 6.0, -10.5, 0)
    # VSBUS KF128 + 2x100uF + 100nF + SMAJ8.0A
    place_fp(F["J14"], 10.0, 10.0, 90)
    place_fp(F["C46"], 17.5, 8.5, 90)
    place_fp(F["C47"], 17.5, 16.0, 90)
    place_fp(F["C48"], 13.0, 19.0, 0)
    place_fp(F["D9"], 6.0, 19.0, 0)
    # NetTie NT1 right between J13 & J14 GND_SERVO pins
    place_fp(F["NT1"], 4.5, 3.0, 0)

    # Block 11: SBUS + BLE
    place_fp(F["J15"], -12.0, -2.5, 0)
    place_fp(F["U11"], -6.5, 0.0, 0)     # SRV05-4
    place_fp(F["R26"], -2.0, -1.5, 0)    # 1k
    place_fp(F["R27"], -2.0, 1.0, 0)     # 100k
    place_fp(F["Q2"], 2.5, 0.0, 0)       # AO3400A
    place_fp(F["R28"], 7.0, -1.5, 0)     # 10k
    place_fp(F["JP3"], 7.0, 2.0, 0)
    place_fp(F["J16"], 15.0, -4.0, 0)    # BLE HC-08

    # Block 12: Expansion I2C, UART2/3/4, SPI2 + 2xSRV05-4
    place_fp(F["J17"], -18.0, -8.0, 0)   # I2C XH-4P
    place_fp(F["R29"], -16.0, -12.5, 90)
    place_fp(F["R30"], -13.0, -12.5, 90)
    place_fp(F["J18"], -4.0, -8.0, 0)    # UART2 XH-4P
    place_fp(F["J19"], 10.0, -8.0, 0)    # UART3 XH-4P
    place_fp(F["U12"], 3.0, -13.5, 0)    # SRV05-4 (UART2/3)
    place_fp(F["J20"], -18.0, 6.0, 0)    # UART4 XH-4P
    place_fp(F["U13"], -11.0, 1.0, 0)    # SRV05-4 (UART4/I2C)
    place_fp(F["J21"], -2.0, 6.0, 0)     # SPI2 XH-6P

    # Block 13: HMI (LCD, KEY1/2, LED_SYS, Buzzer)
    place_fp(F["J22"], -14.0, -9.0, 0)   # LCD 1x8
    place_fp(F["SW3"], -4.0, -6.0, 0)
    place_fp(F["R31"], -4.0, -2.5, 0)
    place_fp(F["SW4"], -4.0, 2.0, 0)
    place_fp(F["R32"], -4.0, 5.5, 0)
    place_fp(F["R33"], 3.0, -6.0, 0)
    place_fp(F["D10"], 7.0, -6.0, 0)
    place_fp(F["BZ1"], 10.0, 2.5, 0)
    place_fp(F["D11"], 3.0, 1.0, 0)
    place_fp(F["Q3"], 3.0, 5.0, 0)
    place_fp(F["R34"], 3.0, 8.5, 0)
    place_fp(F["R35"], 8.0, 9.5, 0)

    # Block 14: MiniPID UART A/B + I2C A/B
    place_fp(F["J23"], -10.0, -4.0, 0)
    place_fp(F["J24"], 6.0, -4.0, 0)
    place_fp(F["J25"], -10.0, 5.0, 0)
    place_fp(F["J26"], 6.0, 5.0, 0)
    place_fp(F["R36"], -2.0, -4.0, 90)
    place_fp(F["R37"], -2.0, 3.5, 90)
    place_fp(F["R38"], 0.0, 3.5, 90)

    # Block 15: PMU LINK 2x4
    place_fp(F["J27"], 0.0, -4.0, 0)
    place_fp(F["R39"], 6.5, 2.5, 0)

    # Block 16: Mounting Holes M3
    for idx, href in enumerate(("H1", "H2", "H3", "H4")):
        place_fp(F[href], idx * 10.0, 0.0, 0)

    # Block 17: SPI Flash W25Q128
    place_fp(F["U14"], 0.0, 0.0, 0)
    place_fp(F["C49"], 6.5, -2.0, 90)
    place_fp(F["R40"], -6.5, 1.0, 0)
    place_fp(F["R41"], -6.5, -2.0, 0)

    # Block 18: ENC1, ENC2 + JP4, JP5 + SRV05-4 (U15)
    place_fp(F["J28"], -16.0, 0.0, 0)
    place_fp(F["JP4"], -13.5, -5.0, 0)
    place_fp(F["R42"], -11.0, -8.5, 90)
    place_fp(F["R43"], -8.5, -8.5, 90)
    place_fp(F["C50"], -6.0, -8.5, 90)
    place_fp(F["R44"], -11.0, -13.0, 90)
    place_fp(F["R45"], -8.5, -13.0, 90)
    place_fp(F["C51"], -6.0, -13.0, 90)
    place_fp(F["U15"], 0.0, -5.0, 0)      # Shared ESD between ENC1 & ENC2
    place_fp(F["J29"], 8.0, 0.0, 0)
    place_fp(F["JP5"], 10.5, -5.0, 0)
    place_fp(F["R46"], 11.0, -8.5, 90)
    place_fp(F["R47"], 13.5, -8.5, 90)
    place_fp(F["C52"], 16.0, -8.5, 90)
    place_fp(F["R48"], 11.0, -13.0, 90)
    place_fp(F["R49"], 13.5, -13.0, 90)
    place_fp(F["C53"], 16.0, -13.0, 90)

    # Block 19: LIM1..LIM4 + 2 x SRV05-4 (U16, U17)
    lim_specs = (
        ("J30", "R50", "R51", "C54", "R52", "R53", "C55", -16.0, -10.0),
        ("J31", "R54", "R55", "C56", "R56", "R57", "C57", 8.0, -10.0),
        ("J32", "R58", "R59", "C58", "R60", "R61", "C59", -16.0, 10.0),
        ("J33", "R62", "R63", "C60", "R64", "R65", "C61", 8.0, 10.0),
    )
    for jref, ra, rpa, ca, rb, rpb, cb, xk, yk in lim_specs:
        place_fp(F[jref], xk, yk, 0)
        place_fp(F[ra], xk + 1.0, yk - 5.0, 90)
        place_fp(F[rpa], xk + 3.2, yk - 5.0, 90)
        place_fp(F[ca], xk + 5.4, yk - 5.0, 90)
        place_fp(F[rb], xk + 7.6, yk - 5.0, 90)
        place_fp(F[rpb], xk + 9.8, yk - 5.0, 90)
        place_fp(F[cb], xk + 12.0, yk - 5.0, 90)
    place_fp(F["U16"], 1.0, -10.0, 0)
    place_fp(F["U17"], 1.0, 10.0, 0)

    # Block 20: AIN1..3 + GPIO1..4 + 2 x SRV05-4 (U18, U19)
    ain_specs = (
        ("J34", "R66", "JP6", "C62", "R67", "JP7", "C63", -18.0, -10.0),
        ("J35", "R68", "JP8", "C64", "R69", "JP9", "C65", 6.0, -10.0),
    )
    for jref, ra, jpa, ca, rb, jpb, cb, xk, yk in ain_specs:
        place_fp(F[jref], xk, yk, 0)
        place_fp(F[ra], xk + 1.0, yk - 5.5, 90)
        place_fp(F[jpa], xk + 3.5, yk - 5.5, 90)
        place_fp(F[ca], xk + 6.0, yk - 5.5, 90)
        place_fp(F[rb], xk + 8.5, yk - 5.5, 90)
        place_fp(F[jpb], xk + 11.0, yk - 5.5, 90)
        place_fp(F[cb], xk + 13.5, yk - 5.5, 90)
    place_fp(F["U18"], -1.0, -10.0, 0)
    place_fp(F["J36"], -18.0, 5.0, 0)     # AIN3
    place_fp(F["R70"], -15.0, 0.0, 90)
    place_fp(F["JP10"], -12.5, 0.0, 90)
    place_fp(F["C66"], -10.0, 0.0, 90)
    place_fp(F["U19"], -6.5, 5.0, 0)
    # GPIO1..4 row
    for idx, jref in enumerate(("J37", "J38", "J39", "J40")):
        place_fp(F[jref], -18.0 + idx * 14.0, 18.0, 0)


# ==============================================================================
# Canvas Grid Pack + Dwgs.User / Cmts.User Block Frames
# ==============================================================================

def add_rect(board, x1, y1, x2, y2, layer=pcbnew.Dwgs_User, width=0.2):
    pts = [(x1, y1), (x2, y1), (x2, y2), (x1, y2), (x1, y1)]
    for a, b in zip(pts, pts[1:]):
        seg = pcbnew.PCB_SHAPE(board)
        seg.SetShape(pcbnew.SHAPE_T_SEGMENT)
        seg.SetLayer(layer)
        seg.SetWidth(mm(width))
        seg.SetStart(pcbnew.VECTOR2I(mm(a[0]), mm(a[1])))
        seg.SetEnd(pcbnew.VECTOR2I(mm(b[0]), mm(b[1])))
        board.Add(seg)


def add_label(board, x, y, text, layer=pcbnew.Cmts_User, size=1.4):
    t = pcbnew.PCB_TEXT(board)
    t.SetText(text)
    t.SetLayer(layer)
    t.SetPosition(pcbnew.VECTOR2I(mm(x), mm(y)))
    t.SetTextSize(pcbnew.VECTOR2I(mm(size), mm(size)))
    t.SetTextThickness(mm(0.22))
    t.SetHorizJustify(pcbnew.GR_TEXT_H_ALIGN_LEFT)
    board.Add(t)


def build_board(name, rev, layout_fn, cols=4):
    proj_dir = os.path.join(ROOT, name)
    comps, pad_nets, nets, _ = parse_netlist(os.path.join(proj_dir, f"{name}_netlist.xml"))
    blocks = json.load(open(os.path.join(proj_dir, f"{name}_blocks.json"), encoding="utf-8"))

    board = make_empty_board(name, rev)
    net_map = {}
    for nname in nets:
        ni = pcbnew.NETINFO_ITEM(board, nname)
        board.Add(ni)
        net_map[nname] = ni

    F = {}
    for ref, comp in comps.items():
        fp = load_fp(comp["fp"], proj_dir)
        fp._fp_id = comp["fp"]
        setup_footprint(fp, comp, pad_nets, net_map)
        board.Add(fp)
        F[ref] = fp

    # Run intra-block relative placement
    layout_fn(F)

    # Resolve any residual overlaps inside each block & compute local block bboxes
    block_data = []
    for blk_title, refs in blocks.items():
        fps = [F[r] for r in refs if r in F]
        auto_resolve(fps, margin=0.4)
        overlaps = resolve_block_overlaps(fps, margin=0.25)
        if overlaps:
            print(f"  WARN [{name}] {blk_title} overlaps remaining: {[(a, b) for a, b, _, _ in overlaps]}")
        bbs = [rotated_bbox(fp, fp.GetPosition().x / 1e6, fp.GetPosition().y / 1e6, fp.GetOrientationDegrees()) for fp in fps]
        x1 = min(b[0] for b in bbs)
        y1 = min(b[1] for b in bbs)
        x2 = max(b[2] for b in bbs)
        y2 = max(b[3] for b in bbs)
        block_data.append((blk_title, fps, (x1, y1, x2, y2)))

    # Arrange blocks in a neat canvas grid with 18 mm gap between block boxes
    pad_box = 4.0
    title_h = 5.5
    gap = 16.0
    rows = [block_data[i:i + cols] for i in range(0, len(block_data), cols)]
    cur_y = 25.0
    col_widths = [0.0] * cols
    for row in rows:
        for c_idx, (title, fps, (x1, y1, x2, y2)) in enumerate(row):
            w = max(x2 - x1 + 2 * pad_box, len(title) * 1.45 + 8.0)
            col_widths[c_idx] = max(col_widths[c_idx], w)

    block_boxes = {}
    for row in rows:
        cur_x = 25.0
        row_h = 0.0
        for c_idx, (title, fps, (x1, y1, x2, y2)) in enumerate(row):
            bw = col_widths[c_idx]
            bh = (y2 - y1) + 2 * pad_box + title_h
            # Shift all fps in block so top-left of their bbox lands inside box
            dx = cur_x + (bw - (x2 - x1)) / 2.0 - x1
            dy = cur_y + title_h + pad_box - y1
            for fp in fps:
                px, py = fp.GetPosition().x / 1e6, fp.GetPosition().y / 1e6
                fp.SetPosition(pcbnew.VECTOR2I(mm(px + dx), mm(py + dy)))
            add_rect(board, cur_x, cur_y, cur_x + bw, cur_y + bh)
            add_label(board, cur_x + 1.5, cur_y + 2.8, title)
            block_boxes[title] = (cur_x, cur_y, cur_x + bw, cur_y + bh)
            row_h = max(row_h, bh)
            cur_x += bw + gap
        cur_y += row_h + gap

    # Calculate intra-block airwire stats & verify pad nets
    total_unassigned = 0
    for fp in board.GetFootprints():
        ref = fp.GetReference()
        for pad in fp.Pads():
            exp = pad_nets.get((ref, pad.GetNumber()))
            if exp and pad.GetNetname() != exp:
                total_unassigned += 1

    pcb_path = os.path.join(proj_dir, f"{name}.kicad_pcb")
    board.Save(pcb_path)
    with open(os.path.join(proj_dir, f"{name}_pcb_boxes.json"), "w", encoding="utf-8") as bf:
        json.dump(block_boxes, bf, indent=2, ensure_ascii=False)
    print(f"Saved {pcb_path}: {len(F)} footprints, {len(blocks)} blocks, net_mismatches={total_unassigned}")
    return pcb_path


if __name__ == "__main__":
    build_board("PowerBoard", "V1.0", layout_power_board, cols=4)
    build_board("MainBoard_F4", "V2.0", layout_f4_board, cols=4)
