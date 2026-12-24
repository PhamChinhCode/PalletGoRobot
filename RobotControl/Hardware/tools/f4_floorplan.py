"""Compact (>65% density), edge-connector, routability- and PI/SI-optimized floorplan for MainBoard_F4 (2-layer 1 oz PCB).

Board size: 108.0 x 83.0 mm (8964.0 mm^2), 100% mechanically stackable with PowerBoard.
Total courtyard area: 6064.2 mm^2 -> ~67.65% coverage (>65% target).
All 40 external connectors placed along PCB perimeter; GND_SERVO isolated island with NetTie NT1;
zero courtyard overlaps, zero out-of-bounds pads, no copper routing yet.

Run with KiCad 10 Python:
    "C:\\Program Files\\KiCad\\10.0\\bin\\python.exe" Hardware\\tools\\f4_floorplan.py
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


def place_mcu_decoupling_f4(F, P):
    """Place decoupling, VCAP, VDDA filter, and 16MHz HSE neatly around U3 at (58.0, 47.0, rot=270)."""
    # U3 bbox at (58.0, 47.0, rot=270): X=[49.24..66.76], Y=[38.24..55.76]
    # Top side (Y <= 38.08)
    P("C29", 51.8, 36.4, 90)    # 1uF VDDA
    P("C30", 53.8, 36.4, 90)    # 100nF VDDA
    P("FB1", 52.8, 33.4, 0)     # 600R VDDA ferrite bead
    P("C33", 56.6, 36.4, 90)    # 20pF PH0/1
    P("C34", 59.6, 36.4, 90)    # 20pF PH0/1
    P("Y1",  58.1, 32.6, 0)     # 16MHz crystal directly above C33/C34
    P("C21", 62.6, 36.8, 0)     # 2.2uF VDD
    P("C22", 66.0, 36.8, 0)     # 100nF VDD

    # Bottom side (Y >= 55.92)
    P("C25", 51.8, 57.2, 0)     # 100nF VDD
    P("C24", 55.4, 57.2, 0)     # 100nF VDD
    P("C23", 59.0, 57.2, 0)     # 100nF VDD
    P("C32", 62.8, 57.2, 0)     # 2.2uF VCAP_2

    # Left side (X <= 49.08)
    P("C26", 47.6, 40.6, 90)    # 100nF VDD
    P("C31", 47.6, 52.6, 90)    # 2.2uF VCAP_1
    P("C27", 47.6, 56.2, 90)    # 100nF VDD

    # Right side (X >= 66.92)
    P("C28", 68.2, 40.6, 90)    # 100nF VDD


def build_f4_floorplan():
    proj_dir = os.path.join(ROOT, "MainBoard_F4")
    comps, pad_nets, nets, _ = pb.parse_netlist(os.path.join(proj_dir, "MainBoard_F4_netlist.xml"))

    board = pb.make_empty_board("MainBoard_F4", "V2.0")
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

    placed = []

    def P(ref, lx, ly, rot=0):
        place_local(F, ref, lx, ly, rot)
        placed.append(ref)

    # =========================================================================
    # 0. BOARD OUTLINE (108 x 83 mm, identical to PowerBoard) & 4 x M3 HOLES
    # =========================================================================
    add_edge_cuts(board, bx(0), by(0), bx(BOARD_W), by(BOARD_H), chamfer=2.0)
    P("H1", 4.5, 4.5, 0)
    P("H2", BOARD_W - 4.5, 4.5, 0)
    P("H3", 4.5, BOARD_H - 4.5, 0)
    P("H4", BOARD_W - 4.5, BOARD_H - 4.5, 0)

    # =========================================================================
    # PERIMETER CONNECTORS — TOP EDGE (Y = 0, free X = 8.2..99.8)
    # =========================================================================
    P("J1",  11.5, 6.0, 90)     # VIN XH-2P
    P("J37", 19.6, 3.9, 270)    # GPIO1
    P("J38", 26.6, 3.9, 270)    # GPIO2
    P("J39", 33.6, 3.9, 270)    # GPIO3
    P("J40", 40.6, 3.9, 270)    # GPIO4
    P("J36", 47.6, 3.9, 270)    # AIN3
    P("J34", 54.6, 3.9, 270)    # AIN1
    P("J35", 61.6, 3.9, 270)    # AIN2
    P("J29", 68.6, 3.9, 270)    # ENC2
    P("J30", 75.6, 3.9, 270)    # LIM1
    P("J18", 82.6, 3.9, 270)    # UART2
    P("J15", 87.5, 2.7, 0)      # SBUS RX 1x3
    P("J16", 91.3, 2.7, 0)      # BLE HC-08 1x4
    P("J2",  95.1, 2.7, 0)      # SWD 1x5

    # =========================================================================
    # PERIMETER CONNECTORS — LEFT EDGE (X = 0, free Y = 8.2..74.8)
    # =========================================================================
    P("J27", 2.8, 14.2, 90)     # PMU 2x4
    P("J20", 3.9, 19.4, 0)      # UART4 XH-4P
    P("J28", 3.9, 26.5, 0)      # ENC1 XH-4P
    P("J31", 3.9, 33.6, 0)      # LIM2 XH-4P
    P("J32", 3.9, 40.7, 0)      # LIM3 XH-4P
    P("J33", 3.9, 47.8, 0)      # LIM4 XH-4P
    P("J17", 3.9, 54.9, 0)      # I2C XH-4P
    P("J21", 3.9, 62.0, 0)      # SPI2 XH-6P
    P("J19", 3.9, 69.1, 0)      # UART3 XH-4P

    # =========================================================================
    # PERIMETER CONNECTORS — BOTTOM EDGE (Y = 83, free X = 8.2..99.8)
    # =========================================================================
    P("J23", 14.4, 79.4, 0)     # MINIPID UART A
    P("J24", 26.8, 79.4, 0)     # MINIPID UART B
    P("J5",  38.4, 69.0, 0)     # USB-A HOST
    P("J25", 57.0, 79.4, 0)     # MINIPID I2C A
    P("J26", 69.4, 79.4, 0)     # MINIPID I2C B
    P("J4",  81.6, 78.3, 0)     # USB-C DEBUG
    P("J3",  93.6, 78.3, 0)     # USB-C HOST LINK

    # =========================================================================
    # PERIMETER CONNECTORS — RIGHT EDGE (X = 108, free Y = 8.2..74.8)
    # =========================================================================
    P("J7",  105.2, 10.1, 270)  # SERVO1 1x3
    P("J8",  105.2, 13.9, 270)  # SERVO2 1x3
    P("J9",  105.2, 17.7, 270)  # SERVO3 1x3
    P("J10", 105.2, 21.5, 270)  # SERVO4 1x3
    P("J13", 101.6, 32.2, 90)   # KF128 VSERVO
    P("J14", 101.6, 43.6, 90)   # KF128 VSBUS
    P("J11", 100.2, 53.4, 90)   # BUS SERVO1
    P("J12", 100.2, 62.6, 90)   # BUS SERVO2
    P("J6",  104.0, 69.2, 180)  # CAN XH-3P

    # =========================================================================
    # ZONE A: POWER INPUT + BUCK 5V (TPS54560B) + BUCK 3.3V (LMR51606)
    # =========================================================================
    P("F1",  20.6, 17.8, 0)     # 2A 2920 (X: 16.0..25.2, Y: 14.8..20.8)
    P("Q1",  28.2, 16.8, 180)   # HD304P140S (X: 25.6..30.8, Y: 15.0..18.7)
    P("D1",  28.2, 20.2, 0)     # BZT52C10 (Y: 19.0..21.4)
    P("D2",  34.6, 16.6, 0)     # SMAJ26A horizontal (X: 31.0..38.1, Y: 14.8..18.4)
    P("R1",  33.0, 20.2, 0)     # 10k (Y: 19.4..21.0)
    P("C1",  40.0, 17.8, 90)    # 10uF 1210 (X: 38.4..41.6, Y: 15.5..20.1)
    P("C2",  42.6, 17.8, 90)    # 100nF (X: 41.8..43.4, Y: 16.3..19.3)

    # VIN_SENSE divider right above U3 VIN_SENSE pin (X=57, Y=39.3) -> X=48..52, Y=26..30
    P("R2",  48.8, 27.6, 0)     # 82k
    P("R3",  48.8, 29.4, 0)     # 10k
    P("C3",  48.8, 31.2, 0)     # 100nF

    # 5V Buck (L1 at X=29.2, Y=28.4 -> X: 21.8..36.6, Y: 21.9..34.9)
    P("L1",  29.0, 28.4, 0)     # 6.8uH SRP1245A (X: 21.6..36.4)
    P("D3",  40.4, 27.2, 90)    # B560C vertical (X: 37.0..43.8, Y: 22.2..32.2)
    P("C6",  37.3, 35.6, 90)    # 100nF VIN (X: 36.5..38.1)
    P("C4",  40.0, 35.4, 90)    # 10uF VIN (X: 38.4..41.6 -> 0.3mm clear of C6!)
    P("C5",  43.4, 35.4, 90)    # 10uF VIN (X: 41.8..45.0 -> 0.3mm clear of R4!)
    P("U1",  40.2, 41.0, 180)   # TPS54560B (X: 36.5..43.9, Y: 38.1..43.9)
    P("C9",  38.6, 45.0, 0)     # 100nF BOOT
    P("R4",  46.8, 34.2, 0)     # 243k RT (X: 45.3..48.3 -> clears C5!)
    P("C7",  46.8, 36.0, 0)     # 100pF COMP
    P("R5",  46.8, 37.8, 0)     # 10k COMP (Y<=38.6 -> clears C26 at 39.1!)
    P("C8",  45.8, 42.2, 90)    # 6.8nF COMP

    # 5V output caps neatly below L1 (Y=37.8)
    P("C10", 23.6, 37.8, 90)    # 47uF (Y: 35.5..40.1)
    P("C11", 27.2, 37.8, 90)    # 47uF
    P("C12", 30.8, 37.8, 90)    # 47uF
    P("C13", 34.0, 37.8, 90)    # 100nF
    P("R6",  23.6, 41.6, 0)     # 52.3k FB
    P("R7",  23.6, 43.4, 0)     # 10k FB
    P("R8",  27.2, 41.6, 0)     # 1k LED
    P("D4",  27.2, 43.4, 0)     # +5V LED
    P("F2",  31.6, 41.6, 0)     # 500mA +5V_IO
    P("C14", 31.6, 43.8, 0)     # 100nF +5V_IO

    # 3.3V Buck compactly in X = 21..37, Y = 45..58 (completely left of IMU at X >= 41.8!)
    P("D5",  23.6, 46.2, 0)     # B5819W
    P("D6",  23.6, 48.8, 0)     # B5819W
    P("C15", 28.0, 47.4, 90)    # 10uF _V3IN
    P("C16", 30.6, 47.4, 90)    # 100nF _V3IN
    P("U2",  34.0, 47.4, 180)   # LMR51606
    P("C17", 34.0, 50.6, 0)     # 100nF CB
    P("L2",  34.0, 54.4, 0)     # 22uH SRN4018
    P("C18", 23.6, 53.2, 90)    # 47uF +3V3
    P("C19", 26.2, 53.2, 90)    # 100nF +3V3
    P("R9",  29.2, 52.4, 0)     # 31.6k FB
    P("R10", 29.2, 54.2, 0)     # 10k FB
    P("R11", 25.9, 57.8, 0)     # 1k 3V3 LED (X: 24.4..27.4 -> clears U12 at 23.9!)
    P("D7",  29.3, 57.8, 0)     # +3V3 LED (X: 27.8..30.8 -> clears L2 at 31.4!)
    P("F3",  34.0, 58.4, 0)     # 500mA +3V3_IO
    P("C20", 38.2, 58.4, 0)     # 100nF +3V3_IO

    # =========================================================================
    # ZONE E: PERIMETER SENSOR/IO ESD & RC FILTERS (directly behind XH ports)
    # =========================================================================
    # Top strip Y = 15.0..24.4 behind AIN3/1/2, ENC2, LIM1, SBUS
    P("R70", 45.4, 16.4, 90)
    P("JP10",48.0, 16.4, 90)
    P("C66", 45.4, 20.0, 90)
    P("U19", 48.8, 21.4, 0)     # SRV05-4 AIN3
    P("R66", 51.6, 16.4, 90)
    P("JP6", 54.2, 16.4, 90)
    P("C62", 52.6, 19.8, 90)
    P("R67", 56.8, 16.4, 90)
    P("JP7", 59.4, 16.4, 90)
    P("C63", 54.6, 19.8, 90)
    P("U18", 57.8, 20.6, 0)     # SRV05-4 AIN1/2 (X: 55.7..59.9)
    P("R68", 61.6, 16.4, 90)
    P("JP8", 61.6, 20.0, 90)    # X: 60.3..62.9
    P("C64", 61.8, 23.6, 90)    # X: 61.0..62.6 (clears U18 at 59.9!)
    P("R69", 64.6, 16.4, 90)
    P("JP9", 64.6, 20.0, 90)    # X: 63.3..65.9 (clears JP8 at 62.9!)
    P("C65", 64.0, 23.6, 90)

    # ENC2 (J29 at 68.6)
    P("JP5", 69.2, 16.0, 0)
    P("R46", 67.4, 19.6, 90)
    P("R47", 69.2, 19.6, 90)
    P("C52", 71.0, 19.6, 90)
    P("R48", 72.8, 19.6, 90)
    P("R49", 74.6, 19.6, 90)
    P("C53", 76.4, 19.6, 90)
    P("U15", 68.6, 23.6, 0)     # SRV05-4 ENC1/2

    # LIM1 (J30 at 75.6)
    P("R50", 78.4, 16.4, 90)
    P("R51", 80.2, 16.4, 90)
    P("C54", 82.0, 16.4, 90)
    P("R52", 78.4, 20.2, 90)
    P("R53", 80.2, 20.2, 90)
    P("C55", 82.0, 20.2, 90)
    P("U16", 78.2, 24.0, 0)     # SRV05-4 LIM1/2 (Y: 22.1..25.7)

    # SBUS (J15 at 87.5) -> keep Y <= 24.5 so C43/44 at Y >= 25.1 are clear!
    P("U11", 87.8, 14.6, 0)     # Y: 12.7..16.3
    P("R26", 87.8, 17.7, 0)     # Y: 16.9..18.5
    P("R27", 87.8, 19.5, 0)     # Y: 18.7..20.3
    P("Q2",  86.0, 22.8, 0)     # Y: 21.1..24.5
    P("R28", 91.0, 18.8, 0)     # X: 89.5..92.5
    P("JP3", 91.0, 22.8, 0)     # X: 88.7..93.3, Y: 21.5..24.4

    # Left strip X = 14.8..21.2 behind ENC1, LIM2, LIM3, LIM4, I2C2
    P("JP4", 17.2, 22.6, 0)
    P("R42", 16.2, 25.2, 0)
    P("R43", 19.4, 25.2, 0)
    P("C50", 16.2, 27.0, 0)
    P("R44", 19.4, 27.0, 0)
    P("R45", 16.2, 28.8, 0)
    P("C51", 19.4, 28.8, 0)
    P("R54", 16.2, 30.8, 0)
    P("R55", 19.4, 30.8, 0)
    P("C56", 16.2, 32.6, 0)
    P("R56", 19.4, 32.6, 0)
    P("R57", 16.2, 34.4, 0)
    P("C57", 19.4, 34.4, 0)
    P("R58", 16.2, 36.4, 0)
    P("R59", 19.4, 36.4, 0)
    P("C58", 16.2, 38.2, 0)
    P("R60", 19.4, 38.2, 0)
    P("R61", 16.2, 40.0, 0)
    P("C59", 19.4, 40.0, 0)
    P("R62", 16.2, 42.0, 0)
    P("R63", 19.4, 42.0, 0)
    P("C60", 16.2, 43.8, 0)
    P("R64", 19.4, 43.8, 0)
    P("R65", 16.2, 45.6, 0)
    P("C61", 19.4, 45.6, 0)
    P("U17", 17.2, 48.6, 0)     # Y: 46.7..50.3 -> clears R29 at 51.4!

    # I2C2 pullups (J17 at Y=54.9) + U13 + U12
    P("R29", 16.2, 52.2, 0)     # Y: 51.4..53.0
    P("R30", 16.2, 54.0, 0)     # Y: 53.2..54.8
    P("U13", 17.2, 57.0, 0)     # Y: 55.1..58.7 -> clears R30 & J21!
    P("U12", 21.8, 59.0, 0)     # X: 19.7..23.9, Y: 57.1..60.7 -> clears U13 & R11!

    # =========================================================================
    # ZONE B: SERVO ISOLATED ISLAND (GND_SERVO) (X ~ 81..98, Y ~ 10..62)
    # =========================================================================
    P("R21", 95.2, 15.6, 0)     # 220R SERVO1 (Y: 14.8..16.4, below J2 & clear of J7/8!)
    P("R22", 95.2, 17.4, 0)     # 220R SERVO2
    P("R23", 95.2, 19.4, 0)     # 220R SERVO3
    P("R24", 95.2, 21.4, 0)     # 220R SERVO4

    # VSERVO left of J13 (Y: 25.1..36.6)
    P("C43", 84.8, 29.8, 90)    # 100uF/35V (X: 81.4..88.2, Y: 25.1..32.1)
    P("C44", 92.0, 29.8, 90)    # 100uF/35V (X: 88.6..95.4, Y: 25.1..32.1)
    P("C45", 83.8, 34.4, 0)     # 100nF (Y: 33.6..35.2)
    P("D8",  89.6, 34.8, 0)     # SMAJ8.0A (Y: 33.0..36.6)

    # Single-point NetTie NT1 right between J13 & J14
    P("NT1", 91.2, 38.4, 0)     # GND_SERVO-GND (Y: 37.4..39.4)

    # VSBUS left of J14 (Y: 40.0..51.8)
    P("C46", 84.8, 44.6, 90)    # 100uF/35V (X: 81.4..88.2, Y: 39.9..46.9)
    P("C47", 92.0, 44.6, 90)    # 100uF/35V (X: 88.6..95.4, Y: 39.9..46.9)
    P("C48", 83.8, 48.6, 0)     # 100nF (Y: 47.8..49.4)
    P("D9",  89.6, 49.4, 0)     # SMAJ8.0A (Y: 47.6..51.2)

    # Servo Bus pull-up + jumper beside J11/J12
    P("JP2", 95.8, 52.8, 90)
    P("R25", 95.8, 57.4, 90)

    # =========================================================================
    # ZONE D: QUIET DIGITAL CORE — U3 (58.0, 47.0, rot=270) + IMU + FLASH + LCD + HMI
    # =========================================================================
    P("U3",  58.0, 47.0, 270)
    place_mcu_decoupling_f4(F, P)

    # IMU ICM-42605 (U8) on LEFT side of U3 (X = 41.8..46.0, Y = 45.6..54.5)
    P("U8",  43.8, 47.2, 0)     # X: 41.7..45.6, Y: 45.7..48.7 (clears C9 at 40.1 & C26 at 46.8!)
    P("FB2", 43.2, 50.4, 0)
    P("C39", 41.2, 53.0, 90)
    P("C40", 43.0, 53.0, 90)
    P("C41", 44.8, 53.0, 90)

    # LED_SYS + R33 left-bottom of IMU
    P("R33", 41.8, 56.2, 0)
    P("D10", 41.8, 58.0, 0)

    # SPI Flash W25Q128 (U14) on RIGHT side of U3
    P("U14", 72.4, 46.6, 90)
    P("C49", 77.2, 43.8, 90)
    P("R40", 77.2, 47.2, 90)
    P("R41", 77.2, 50.6, 90)

    # KEY1 / KEY2 + BOOT0 / RESET right-top of U3
    P("SW1", 69.2, 28.1, 0)
    P("C35", 64.4, 28.1, 0)
    P("SW2", 77.2, 28.1, 0)     # Y: 26.3..29.9 -> clears U16 at 25.7!
    P("R12", 75.2, 31.1, 0)
    P("R13", 78.8, 31.1, 0)
    P("SW4", 73.2, 34.2, 0)
    P("R32", 78.4, 34.2, 0)
    P("SW3", 73.2, 38.0, 0)
    P("R31", 78.4, 38.0, 0)

    # LCD ST7735 0.96" Socket HORIZONTAL (rot=90 -> X=[x-1.8..x+19.6], Y=[y-1.8..y+1.8])
    P("J22", 34.2, 62.4, 90)

    # Buzzer right of J22 / below U3
    P("BZ1", 65.2, 64.8, 0)
    P("D11", 57.6, 61.4, 90)
    P("Q3",  57.6, 66.2, 0)
    P("R34", 52.4, 65.6, 0)
    P("R35", 52.4, 67.4, 0)

    # =========================================================================
    # ZONE C: USB x 3 + MINIPID SUPPORT + CAN TRANSCEIVER
    # =========================================================================
    P("C38", 22.0, 67.6, 90)
    P("F4",  26.2, 67.6, 90)
    P("U7",  30.0, 67.6, 90)

    P("R36", 20.0, 72.8, 0)
    P("R37", 24.0, 72.8, 0)
    P("R38", 28.0, 72.8, 0)
    P("R39", 54.0, 72.6, 0)

    # CAN bus tucked cleanly in Y = 52..62
    P("C42", 80.8, 52.0, 0)     # Y: 51.2..52.8 (clears U9 below at 53.7!)
    P("U9",  83.6, 56.6, 0)
    P("R20", 90.2, 53.4, 0)
    P("JP1", 90.2, 56.0, 0)
    P("U10", 90.6, 60.0, 90)

    # Behind J4 (USB-C DEBUG)
    P("U5",  81.6, 70.4, 90)
    P("R16", 77.0, 70.4, 90)
    P("R17", 85.4, 70.4, 90)
    P("U6",  81.6, 63.6, 0)
    P("C36", 76.2, 62.8, 90)
    P("C37", 74.2, 62.8, 90)
    P("R18", 86.6, 62.4, 0)
    P("R19", 86.6, 64.4, 0)

    # Behind J3 (USB-C HOST LINK)
    P("R14", 88.6, 70.2, 90)    # X: 87.8..89.4
    P("U4",  91.8, 70.2, 90)    # X: 90.0..93.6
    P("R15", 94.8, 70.2, 90)    # X: 94.0..95.6

    assert len(placed) == len(F), f"Count mismatch: placed={len(placed)}, total={len(F)}"
    assert set(placed) == set(F.keys()), f"Missing={set(F.keys())-set(placed)}, Extra={set(placed)-set(F.keys())}"

    all_fps = list(F.values())
    overlaps = pb.resolve_block_overlaps(all_fps, margin=0.15)
    print(f"Initial overlaps (margin=0.15 mm): {len(overlaps)}")
    for a, b, ba, bb in overlaps[:40]:
        print(f"  OVERLAP: {a:5s} {[round(v-ORIGIN_X,1) for v in ba]} vs {b:5s} {[round(v-ORIGIN_X,1) for v in bb]}")

    oob_pads = []
    tot_cy_area = 0.0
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
    print(f"Total courtyard area: {tot_cy_area:.1f} mm^2 -> Coverage Density: {density:.2f}% (target >65%)")
    print(f"Pads out-of-bounds (<0.4 mm from edge): {len(oob_pads)} {oob_pads[:10]}")
    print(f"Pad net mismatches: {net_mismatches}")

    # Subtle non-overlapping Zone frames & labels on Cmts.User
    pb.add_rect(board, bx(21.2), by(14.5), bx(45.2), by(59.6), layer=pcbnew.Cmts_User, width=0.10)
    pb.add_rect(board, bx(45.6), by(30.4), bx(79.0), by(59.0), layer=pcbnew.Cmts_User, width=0.10)
    pb.add_rect(board, bx(81.0), by(24.8), bx(107.2), by(52.0), layer=pcbnew.Cmts_User, width=0.10)
    pb.add_label(board, bx(21.8), by(21.4), "ZONE A: 5V/3V3", layer=pcbnew.Cmts_User, size=0.75)
    pb.add_label(board, bx(67.2), by(55.4), "ZONE D: F407+IMU", layer=pcbnew.Cmts_User, size=0.75)
    pb.add_label(board, bx(81.6), by(38.4), "ZONE B: SERVO", layer=pcbnew.Cmts_User, size=0.75)

    by_net = {}
    for fp in all_fps:
        for p in fp.Pads():
            nn = p.GetNetname()
            if not nn or nn in ("GND", "GND_SERVO") or nn.startswith("unconnected-"):
                continue
            by_net.setdefault(nn, []).append((p.GetPosition().x / 1e6, p.GetPosition().y / 1e6))

    high_pwr = {
        "VIN_PMU", "_VINF", "VIN", "+5V", "+5V_IO", "+3V3", "+3V3_IO", "_V3IN",
        "_SW5", "_SW3", "VBUS_USB", "_VBUSU", "_VBUSH", "VSERVO", "VSBUS",
        "USB_FS_DM", "USB_FS_DP", "USB_HS_DM", "USB_HS_DP",
        "Net-(U3-PH0)", "Net-(U3-PH1)", "IMU_SCK", "IMU_MOSI", "IMU_MISO", "IMU_CS",
    }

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
    print(f"Board MST airwires (excl. GND/GND_SERVO): {cnt} edges, avg={tot_len/cnt:.2f} mm, total={tot_len:.1f} mm")
    print(f"  High-power/critical airwires: {len(air_pwr)}, avg={sum(s[5] for s in air_pwr)/max(1,len(air_pwr)):.2f} mm")

    pcb_path = os.path.join(proj_dir, "MainBoard_F4.kicad_pcb")
    board.Save(pcb_path)
    meta = {
        "origin": [ORIGIN_X, ORIGIN_Y],
        "size": [BOARD_W, BOARD_H],
        "density_pct": round(density, 2),
        "air_pwr": [[s[0], s[1], s[2], s[3]] for s in air_pwr],
        "air_sig": [[s[0], s[1], s[2], s[3]] for s in air_sig],
    }
    json.dump(meta, open(os.path.join(ROOT, "pcb_review", "MainBoard_F4_floorplan_meta.json"), "w", encoding="utf-8"))
    print(f"Saved {pcb_path}")


if __name__ == "__main__":
    build_f4_floorplan()
