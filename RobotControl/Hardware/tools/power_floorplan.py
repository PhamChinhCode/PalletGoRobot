"""Compact, edge-connector, routability-optimized floorplan for PowerBoard (2-layer 1 oz PCB).

Target density: 50% - 70% courtyard coverage (108 x 82 mm -> ~54.3% coverage).
All connectors placed on PCB perimeter facing outward; 4 x M3 holes at corners;
zero courtyard overlaps, zero out-of-bounds pads, no copper routing yet.

Run with KiCad 10 Python:
    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" Hardware\\tools\\power_floorplan.py
"""
import json
import math
import os
import sys
import pcbnew

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import pcb_blocks as pb

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ORIGIN_X = 20.0
ORIGIN_Y = 20.0
BOARD_W = 108.0
BOARD_H = 83.0


def bx(x):
    return ORIGIN_X + x


def by(y):
    return ORIGIN_Y + y


def place_local(F, ref, lx, ly, rot=0):
    pb.place_fp(F[ref], bx(lx), by(ly), rot)


def add_edge_cuts(board, x1, y1, x2, y2, chamfer=2.0):
    pts = [
        (x1 + chamfer, y1), (x2 - chamfer, y1),
        (x2, y1 + chamfer), (x2, y2 - chamfer),
        (x2 - chamfer, y2), (x1 + chamfer, y2),
        (x1, y2 - chamfer), (x1, y1 + chamfer),
        (x1 + chamfer, y1),
    ]
    for a, b in zip(pts, pts[1:]):
        seg = pcbnew.PCB_SHAPE(board)
        seg.SetShape(pcbnew.SHAPE_T_SEGMENT)
        seg.SetLayer(pcbnew.Edge_Cuts)
        seg.SetWidth(pb.mm(0.15))
        seg.SetStart(pcbnew.VECTOR2I(pb.mm(a[0]), pb.mm(a[1])))
        seg.SetEnd(pcbnew.VECTOR2I(pb.mm(b[0]), pb.mm(b[1])))
        board.Add(seg)


def add_zone_box(board, lx1, ly1, lx2, ly2, title):
    pb.add_rect(board, bx(lx1), by(ly1), bx(lx2), by(ly2), layer=pcbnew.Cmts_User, width=0.10)
    pb.add_label(board, bx(lx1) + 0.8, by(ly1) - 0.6 if ly1 > 3 else by(ly1) + 0.8, title, layer=pcbnew.Cmts_User, size=0.85)


def place_buck_strip(F, cfg, y_mid, y_conn):
    """Collision-free horizontal TPS54560B buck strip flowing Left -> Right to Right Edge."""
    x_u = 56.2
    # Input caps on left (aligned to VIN pin 2)
    place_local(F, cfg["cin_hf"], x_u - 5.2, y_mid - 1.2, 90)
    place_local(F, cfg["cin1"], x_u - 8.2, y_mid - 1.6, 90)
    place_local(F, cfg["cin2"], x_u - 11.8, y_mid - 1.6, 90)

    # Buck IC U9/U10/U11
    place_local(F, cfg["u"], x_u, y_mid, 0)

    # EN + ESTOP clamp + RT below-left
    place_local(F, cfg["en_r"], x_u - 5.4, y_mid + 2.8, 0)
    place_local(F, cfg["en_pd"], x_u - 8.8, y_mid + 2.8, 0)
    if cfg.get("q_en"):
        place_local(F, cfg["q_en"], x_u - 12.2, y_mid + 3.4, 90)
    place_local(F, cfg["rt"], x_u - 3.6, y_mid + 4.8, 0)

    # COMP network below IC
    place_local(F, cfg["comp_cp"], x_u - 0.6, y_mid + 4.8, 90)
    place_local(F, cfg["comp_r"], x_u + 1.2, y_mid + 4.8, 90)
    place_local(F, cfg["comp_c"], x_u + 3.0, y_mid + 4.8, 90)

    # BOOT cap bridging pin 1 & pin 8 above IC
    place_local(F, cfg["boot_c"], x_u, y_mid - 4.0, 0)

    # Freewheeling diode B560C (rot=270: +-3.38 x +-4.97) right of SW
    place_local(F, cfg["diode"], x_u + 7.6, y_mid - 1.4, 270)

    # Inductor 6.8uH (SRP1245A: +-7.38 x +-6.53 -> x = 67.62..82.38) right of diode
    place_local(F, cfg["ind"], x_u + 18.8, y_mid - 1.4, 0)

    # Output caps (2 columns x 2 rows: x = 84.4..91.2, clear of L at 82.38 and shunt at 91.87)
    place_local(F, cfg["cout_hf"], x_u + 28.0, y_mid - 4.8, 90)
    place_local(F, cfg["cout1"], x_u + 28.4, y_mid + 0.3, 90)
    place_local(F, cfg["cout2"], x_u + 32.0, y_mid - 3.8, 90)
    place_local(F, cfg["cout3"], x_u + 32.0, y_mid + 1.2, 90)

    # FB divider + optional JP1 + LED neatly below diode/L (y_mid + 6.6)
    place_local(F, cfg["fb1"], x_u + 6.4, y_mid + 6.4, 0)
    place_local(F, cfg["fb2"], x_u + 9.8, y_mid + 6.4, 0)
    if cfg.get("fbx"):
        place_local(F, cfg["fbx"], x_u + 13.4, y_mid + 6.6, 0)
        place_local(F, cfg["jp"], x_u + 17.2, y_mid + 6.6, 0)
        place_local(F, cfg["led_r"], x_u + 21.4, y_mid + 6.6, 0)
        place_local(F, cfg["led"], x_u + 24.8, y_mid + 6.6, 0)
    else:
        place_local(F, cfg["led_r"], x_u + 13.4, y_mid + 6.6, 0)
        place_local(F, cfg["led"], x_u + 16.8, y_mid + 6.6, 0)

    # 10mR shunt (WSK2512: rot=90 -> +-1.93 x +-4.41) right before edge connector
    place_local(F, cfg["shunt"], x_u + 36.8, y_mid - 1.2, 90)

    # Edge connector on RIGHT edge (BOARD_W = 108)
    if cfg["out_type"] == "usbc":
        place_local(F, cfg["cc1"], BOARD_W - 11.4, y_conn - 3.6, 90)
        place_local(F, cfg["cc2"], BOARD_W - 11.4, y_conn + 3.6, 90)
        place_local(F, cfg["out_conn"], BOARD_W - 4.4, y_conn, 90)
    else:
        place_local(F, cfg["out_conn"], BOARD_W - 5.6, y_conn, 90)


def build_power_floorplan():
    proj_dir = os.path.join(ROOT, "PowerBoard")
    comps, pad_nets, nets, _ = pb.parse_netlist(os.path.join(proj_dir, "PowerBoard_netlist.xml"))

    board = pb.make_empty_board("PowerBoard", "V1.0")
    try:
        board.SetPageSettings(pcbnew.PAGE_INFO("A3"))
    except Exception:
        pass

    net_map = {}
    for nname in nets:
        ni = pcbnew.NETINFO_ITEM(board, nname)
        board.Add(ni)
        net_map[nname] = ni

    F = {}
    for ref, comp in comps.items():
        fp = pb.load_fp(comp["fp"], proj_dir)
        fp._fp_id = comp["fp"]
        pb.setup_footprint(fp, comp, pad_nets, net_map)
        board.Add(fp)
        F[ref] = fp

    # =========================================================================
    # 0. BOARD OUTLINE (108 x 82 mm) & 4 x M3 CORNER MOUNTING HOLES
    # =========================================================================
    add_edge_cuts(board, bx(0), by(0), bx(BOARD_W), by(BOARD_H), chamfer=2.0)
    place_local(F, "H1", 4.5, 4.5, 0)
    place_local(F, "H2", BOARD_W - 4.5, 4.5, 0)
    place_local(F, "H3", 4.5, BOARD_H - 4.5, 0)
    place_local(F, "H4", BOARD_W - 4.5, BOARD_H - 4.5, 0)

    # =========================================================================
    # ZONE A: BATTERY INPUT 25A (Top-Left: X 0..48, Y 1..29)
    # =========================================================================
    place_local(F, "J1", 17.1, 20.5, 90)
    place_local(F, "SW1", 14.5, 3.6, 0)
    place_local(F, "Q1", 23.6, 13.5, 180)
    place_local(F, "Q2", 31.2, 13.5, 0)
    place_local(F, "U1", 27.4, 19.6, 90)
    place_local(F, "C1", 23.4, 19.6, 90)
    place_local(F, "C2", 31.4, 19.6, 90)
    place_local(F, "R1", 27.4, 23.2, 0)
    place_local(F, "D1", 37.0, 13.5, 270)
    place_local(F, "R2", 43.4, 13.5, 0)
    place_local(F, "U2", 43.4, 8.2, 180)
    place_local(F, "C3", 43.4, 4.2, 0)
    place_local(F, "C4", 38.0, 19.6, 90)
    place_local(F, "C5", 41.0, 19.6, 90)
    place_local(F, "C6", 45.8, 21.6, 90)
    place_local(F, "R3", 36.8, 24.4, 0)
    place_local(F, "R4", 40.4, 24.4, 0)
    place_local(F, "C7", 40.4, 26.8, 0)

    # =========================================================================
    # ZONE B: MOTOR RAIL VM 20A + E-STOP (Top-Right: X 48..108, Y 1..30)
    # =========================================================================
    place_local(F, "J7", 52.0, 3.2, 0)
    place_local(F, "R17", 59.5, 2.2, 0)
    place_local(F, "C32", 59.5, 4.4, 0)
    place_local(F, "SW4", 66.5, 3.2, 0)
    # Thermal sensor TH1 (NTC1) right beside Q2/Q3 MOSFET hot zone
    place_local(F, "TH1", 50.6, 11.2, 90)
    place_local(F, "R49", 50.6, 14.8, 90)
    place_local(F, "C64", 50.6, 18.4, 90)
    # Q3 + U7 + Q4
    place_local(F, "Q3", 56.6, 13.5, 0)
    place_local(F, "U7", 56.6, 19.6, 90)
    place_local(F, "C26", 53.2, 19.6, 90)
    place_local(F, "C27", 60.0, 19.6, 90)
    place_local(F, "R12", 53.4, 23.2, 0)
    place_local(F, "R13", 56.8, 23.2, 0)
    place_local(F, "Q4", 60.6, 24.2, 0)
    # 2mR VM shunt R14 + INA240 U8 directly above
    place_local(F, "R14", 66.0, 14.5, 0)
    place_local(F, "U8", 66.0, 9.2, 180)
    place_local(F, "C28", 72.0, 9.2, 90)
    # VM bulk cap + sense divider
    place_local(F, "C29", 74.6, 16.2, 90)
    place_local(F, "C30", 70.2, 21.6, 90)
    place_local(F, "R15", 66.0, 21.2, 0)
    place_local(F, "R16", 66.0, 23.4, 0)
    place_local(F, "C31", 66.0, 25.6, 0)
    # 2 x 10A blade fuses -> 2 x KF128 MINIPID A/B on RIGHT EDGE
    place_local(F, "F1", 82.5, 10.6, 0)
    place_local(F, "J5", BOARD_W - 5.6, 17.0, 90)
    place_local(F, "F2", 82.5, 22.0, 0)
    place_local(F, "J6", BOARD_W - 5.6, 29.0, 90)

    # =========================================================================
    # ZONE C: 3 x TPS54560B 5A BUCKS + NTC2 (Mid/Lower-Right: X 42..108, Y 31..80)
    # =========================================================================
    place_buck_strip(F, {
        "u": "U9", "cin1": "C33", "cin2": "C34", "cin_hf": "C35",
        "en_r": "R18", "en_pd": "R19", "rt": "R20",
        "comp_cp": "C36", "comp_r": "R21", "comp_c": "C37",
        "boot_c": "C38", "diode": "D4", "ind": "L3",
        "cout1": "C39", "cout2": "C40", "cout3": "C41", "cout_hf": "C42",
        "fb1": "R22", "fb2": "R23", "led_r": "R24", "led": "D5",
        "shunt": "R25", "out_type": "usbc", "out_conn": "J8", "cc1": "R26", "cc2": "R27",
    }, y_mid=37.0, y_conn=38.4)

    place_buck_strip(F, {
        "u": "U10", "cin1": "C43", "cin2": "C44", "cin_hf": "C45",
        "en_r": "R28", "en_pd": "R29", "q_en": "Q5", "rt": "R30",
        "comp_cp": "C46", "comp_r": "R31", "comp_c": "C47",
        "boot_c": "C48", "diode": "D6", "ind": "L4",
        "cout1": "C49", "cout2": "C50", "cout3": "C51", "cout_hf": "C52",
        "fb1": "R32", "fb2": "R34", "fbx": "R33", "jp": "JP1", "led_r": "R35", "led": "D7",
        "shunt": "R36", "out_type": "kf128", "out_conn": "J9",
    }, y_mid=53.0, y_conn=54.0)

    place_buck_strip(F, {
        "u": "U11", "cin1": "C53", "cin2": "C54", "cin_hf": "C55",
        "en_r": "R37", "en_pd": "R38", "q_en": "Q6", "rt": "R39",
        "comp_cp": "C56", "comp_r": "R40", "comp_c": "C57",
        "boot_c": "C58", "diode": "D8", "ind": "L5",
        "cout1": "C59", "cout2": "C60", "cout3": "C61", "cout_hf": "C62",
        "fb1": "R41", "fb2": "R42", "led_r": "R43", "led": "D9",
        "shunt": "R44", "out_type": "kf128", "out_conn": "J10",
    }, y_mid=69.2, y_conn=69.5)

    # Thermal sensor TH2 (NTC2) placed quietly above U9 near VIN input spine
    place_local(F, "TH2", 52.0, 29.0, 0)
    place_local(F, "R50", 55.4, 29.0, 0)
    place_local(F, "C65", 58.8, 29.0, 0)

    # =========================================================================
    # ZONE D: AUX POWER 2xLMR51606 (Mid-Left: X 1..43, Y 28..42)
    # =========================================================================
    place_local(F, "C8", 40.6, 30.6, 0)
    place_local(F, "C9", 36.6, 30.8, 0)
    place_local(F, "U3", 32.4, 32.0, 0)
    place_local(F, "C10", 32.4, 35.4, 0)
    place_local(F, "L1", 27.4, 33.0, 0)
    place_local(F, "C11", 22.8, 32.8, 90)
    place_local(F, "R5", 25.8, 29.0, 0)
    place_local(F, "R6", 29.4, 29.0, 0)
    place_local(F, "D2", 18.6, 31.4, 180)
    place_local(F, "D3", 18.6, 34.2, 180)
    place_local(F, "C12", 13.8, 32.8, 90)
    place_local(F, "U4", 9.8, 32.8, 0)
    place_local(F, "C13", 9.8, 36.2, 0)
    place_local(F, "L2", 4.6, 33.8, 0)
    place_local(F, "C14", 4.5, 39.0, 0)
    place_local(F, "C15", 8.5, 39.0, 0)
    place_local(F, "R7", 12.2, 39.0, 0)
    place_local(F, "R8", 15.8, 39.0, 0)

    # F4 LINK 2x4 (J11) on LEFT-LOWER edge + Polyfuse F3 + Shunt R51 + 6S Filter
    place_local(F, "F3", 5.8, 45.2, 0)
    place_local(F, "R51", 15.6, 45.2, 0)
    place_local(F, "R52", 12.2, 49.6, 90)
    place_local(F, "C66", 14.6, 49.6, 90)
    place_local(F, "R53", 17.0, 49.6, 90)
    place_local(F, "D10", 5.8, 50.2, 0)
    place_local(F, "J11", 3.5, 61.5, 0)

    # =========================================================================
    # ZONE E: QUIET DIGITAL PMU STM32G431 + PAC1934 + USB/DBG/HMI
    # =========================================================================
    # U5 STM32G431RBT6 at (25.2, 54.5) rot=270 (all 4 pin sides aligned to zones!)
    place_local(F, "U5", 25.2, 54.5, 270)
    place_local(F, "C16", 22.0, 45.8, 0)
    place_local(F, "C17", 25.2, 45.8, 0)
    place_local(F, "C18", 17.2, 53.2, 90)
    place_local(F, "C19", 27.6, 62.6, 0)
    place_local(F, "C20", 33.2, 55.4, 90)
    # VDDA filter (FB1 + C21 + C22)
    place_local(F, "C22", 28.4, 45.8, 0)
    place_local(F, "C21", 28.4, 43.8, 0)
    place_local(F, "FB1", 33.1, 50.2, 90)
    # HSE 16MHz crystal Y1 + C23/C24
    place_local(F, "C23", 20.8, 41.8, 0)
    place_local(F, "C24", 24.0, 41.8, 0)
    place_local(F, "Y1", 28.0, 40.8, 0)

    # Buzzer MLT-8530 + flyback + AO3400A tucked cleanly at (36.8, 42.4)
    place_local(F, "BZ1", 36.8, 42.4, 0)
    place_local(F, "D17", 36.7, 50.0, 0)
    place_local(F, "Q7", 40.0, 54.6, 0)
    place_local(F, "R61", 35.8, 52.6, 0)
    place_local(F, "R62", 41.0, 50.6, 0)

    # PAC1934 (U12) at (38.0, 60.5) + C63 + R45..R48
    place_local(F, "U12", 38.0, 60.5, 0)
    place_local(F, "C63", 33.8, 60.5, 90)
    place_local(F, "R45", 38.0, 64.2, 0)
    place_local(F, "R46", 35.4, 66.8, 90)
    place_local(F, "R47", 37.8, 66.8, 90)
    place_local(F, "R48", 40.2, 66.8, 90)

    # BOTTOM EDGE INTERFACE BAR
    place_local(F, "J12", 11.2, BOARD_H - 3.6, 90)     # PMU EXT 2x4
    place_local(F, "J2", 10.2, BOARD_H - 11.2, 90)     # SWD 1x5
    place_local(F, "SW2", 13.4, 57.0, 0)               # RESET
    place_local(F, "C25", 13.4, 60.0, 0)
    place_local(F, "SW3", 13.4, 63.0, 0)               # BOOT0
    place_local(F, "R9", 18.2, 63.0, 90)

    # USB-C PMU (J4) flush on BOTTOM edge + USBLC6 + 5.1k CC
    place_local(F, "J4", 29.0, BOARD_H - 4.4, 0)
    place_local(F, "U6", 29.0, BOARD_H - 12.2, 90)
    place_local(F, "R10", 25.0, BOARD_H - 12.2, 90)
    place_local(F, "R11", 33.0, BOARD_H - 12.2, 90)

    # UART DBG (J3) on BOTTOM edge
    place_local(F, "J3", 37.6, BOARD_H - 2.6, 90)

    # PWR Button (SW5) + 6 Status LEDs neatly along BOTTOM-RIGHT open edge
    place_local(F, "SW5", 52.5, BOARD_H - 3.0, 0)
    place_local(F, "R54", 57.6, BOARD_H - 3.0, 0)
    place_local(F, "C67", 61.2, BOARD_H - 3.0, 0)
    for idx, (rref, dref) in enumerate((
        ("R55", "D11"), ("R56", "D12"), ("R57", "D13"),
        ("R58", "D14"), ("R59", "D15"), ("R60", "D16"),
    )):
        xk = 66.5 + idx * 4.4
        place_local(F, rref, xk, BOARD_H - 2.0, 0)
        place_local(F, dref, xk, BOARD_H - 4.0, 0)

    # =========================================================================
    # VERIFY ZERO OVERLAPS, BOUNDARY, NETS, DENSITY & RATSNEST
    # =========================================================================
    all_fps = list(F.values())
    overlaps = pb.resolve_block_overlaps(all_fps, margin=0.15)
    print(f"Initial overlaps (margin=0.15 mm): {len(overlaps)}")
    if overlaps:
        for a, b, ba, bb in overlaps[:25]:
            print(f"  INIT OVERLAP: {a} {tuple(round(v,1) for v in ba)} vs {b} {tuple(round(v,1) for v in bb)}")

    # Clean subtle Zone boundary lines on Cmts.User (titles placed in open margins)
    pb.add_rect(board, bx(1.0), by(1.0), bx(47.5), by(28.0), layer=pcbnew.Cmts_User, width=0.10)
    pb.add_rect(board, bx(48.0), by(1.0), bx(BOARD_W - 1.0), by(28.0), layer=pcbnew.Cmts_User, width=0.10)
    pb.add_rect(board, bx(42.5), by(28.4), bx(BOARD_W - 1.0), by(BOARD_H - 1.0), layer=pcbnew.Cmts_User, width=0.10)
    pb.add_rect(board, bx(1.0), by(28.4), bx(42.0), by(41.2), layer=pcbnew.Cmts_User, width=0.10)
    pb.add_rect(board, bx(1.0), by(41.6), bx(42.0), by(BOARD_H - 1.0), layer=pcbnew.Cmts_User, width=0.10)
    pb.add_label(board, bx(2.0), by(9.8), "ZONE A: BAT IN 25A", layer=pcbnew.Cmts_User, size=0.9)
    pb.add_label(board, bx(73.0), by(3.0), "ZONE B: MOTOR VM 20A", layer=pcbnew.Cmts_User, size=0.9)
    pb.add_label(board, bx(64.0), by(29.8), "ZONE C: 3 x TPS54560B", layer=pcbnew.Cmts_User, size=0.9)
    pb.add_label(board, bx(2.0), by(29.8), "ZONE D: AUX 5V/3V3", layer=pcbnew.Cmts_User, size=0.9)
    pb.add_label(board, bx(2.0), by(42.8), "ZONE E: PMU G431 / HMI", layer=pcbnew.Cmts_User, size=0.9)

    tot_cy_area = 0.0
    oob_pads = []
    net_mismatches = 0
    for fp in all_fps:
        x1, y1, x2, y2 = pb.LOCAL_CY[fp._fp_id]
        tot_cy_area += (x2 - x1) * (y2 - y1)
        ref = fp.GetReference()
        for p in fp.Pads():
            px, py = p.GetPosition().x / 1e6 - ORIGIN_X, p.GetPosition().y / 1e6 - ORIGIN_Y
            if px < 0.4 or px > BOARD_W - 0.4 or py < 0.4 or py > BOARD_H - 0.4:
                oob_pads.append((ref, p.GetNumber(), round(px, 2), round(py, 2)))
            exp = pad_nets.get((ref, p.GetNumber()))
            if exp and p.GetNetname() != exp:
                net_mismatches += 1

    board_area = BOARD_W * BOARD_H
    density = tot_cy_area / board_area * 100.0
    print(f"Board: {BOARD_W:.1f} x {BOARD_H:.1f} mm = {board_area:.1f} mm^2")
    print(f"Total courtyard area: {tot_cy_area:.1f} mm^2 -> Coverage Density: {density:.2f}% (target 50%-70%)")
    print(f"Pads out-of-bounds (<0.4 mm from edge): {len(oob_pads)} {oob_pads[:10]}")
    print(f"Pad net mismatches: {net_mismatches}")

    by_net = {}
    for fp in all_fps:
        for p in fp.Pads():
            nn = p.GetNetname()
            if not nn or nn == "GND" or nn.startswith("unconnected-"):
                continue
            by_net.setdefault(nn, []).append((p.GetPosition().x / 1e6, p.GetPosition().y / 1e6))

    high_pwr = {"Net-(J1-Pin_1)", "_VCOM", "Net-(D1-A2)", "VIN", "_VM0", "VM",
                "Net-(J5-Pin_1)", "Net-(J6-Pin_1)", "+5V_HOST", "VSERVO", "VSBUS",
                "Net-(D4-K)", "Net-(D6-K)", "Net-(D8-K)", "Net-(C39-Pad1)", "Net-(C49-Pad1)", "Net-(C59-Pad1)",
                "VIN_F4", "Net-(F3-Pad2)", "+5V_AUX"}
    air_pwr, air_sig = [], []
    for nn, pts in by_net.items():
        if len(pts) < 2:
            continue
        used = {0}
        while len(used) < len(pts):
            best = None
            for i in used:
                for j in range(len(pts)):
                    if j in used:
                        continue
                    d = math.hypot(pts[i][0] - pts[j][0], pts[i][1] - pts[j][1])
                    if best is None or d < best[0]:
                        best = (d, i, j)
            used.add(best[2])
            seg = (pts[best[1]][0], pts[best[1]][1], pts[best[2]][0], pts[best[2]][1], nn, best[0])
            if nn in high_pwr:
                air_pwr.append(seg)
            else:
                air_sig.append(seg)

    tot_len = sum(s[5] for s in air_pwr + air_sig)
    cnt = len(air_pwr) + len(air_sig)
    print(f"Board MST airwires (excl. GND): {cnt} edges, avg={tot_len/cnt:.2f} mm, total={tot_len:.1f} mm")
    print(f"  High-power airwires: {len(air_pwr)}, avg={sum(s[5] for s in air_pwr)/max(1,len(air_pwr)):.2f} mm")

    pcb_path = os.path.join(proj_dir, "PowerBoard.kicad_pcb")
    board.Save(pcb_path)
    meta = {
        "origin": [ORIGIN_X, ORIGIN_Y],
        "size": [BOARD_W, BOARD_H],
        "density_pct": round(density, 2),
        "air_pwr": [[s[0], s[1], s[2], s[3]] for s in air_pwr],
        "air_sig": [[s[0], s[1], s[2], s[3]] for s in air_sig],
    }
    json.dump(meta, open(os.path.join(ROOT, "pcb_review", "PowerBoard_floorplan_meta.json"), "w", encoding="utf-8"))
    print(f"Saved {pcb_path}")


if __name__ == "__main__":
    build_power_floorplan()
