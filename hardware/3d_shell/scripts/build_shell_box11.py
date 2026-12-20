#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_shell_box11.py —— 机器狗载板 v2 扩口优化底壳（box11：舵机出轴窗放宽至 23.5×13.3 mm，内夹槽 23.4 mm）

基于已到货焊接实物（2026-12-09 实拍图 1~4）在 box9 基础上校准三项细节：
1. 前端（+Y 狗脸端）加长至 OUT_Y1 = 96.30 mm（较板边 Y=80.98 伸出 15.32 mm，整壳 56.10 × 99.00 × 23.40 mm）：
   - 适配弯折出板边的 8.5 mm 排母（81.0~89.5）+ OLED 自带 4P 排针黑塑胶座（89.5~92.0）+ OLED 板与玻璃（92.0~95.3）
2. OLED 4 针前凸焊脚避让凹腔：
   - 实拍中 OLED 玻璃下沿 4 根焊针尖向前凸出至 Y ~ 95.1~95.4 mm；
   - 在前挡唇内侧（X 19.5~31.2, Y 94.69~95.50, Z 19.5~23.4）挖出 0.80 mm 深内部避让槽（外表面仍留 0.80 mm 封闭前唇）。
3. 右侧 J2 接口避让缺口：
   - J2 白色排插坐在板顶（Z ~ 21 mm）且向 +X 伸出主板右边缘约 2 mm，
   - 在右侧壁 Y 61.50~75.50、Z 20.20~23.40 开到顶缺口（下方保留 Z 15.4~20.2 共 4.8 mm 厚实上梁承重），方便插着 J2 直接落入 PCB。
"""

import os
import numpy as np
import trimesh
from trimesh.creation import box as tbox, cylinder as tcyl

OUT_DIR = os.path.dirname(os.path.abspath(__file__))

# ============================================================
# 参数
# ============================================================
PCB_W, PCB_L, PCB_T = 50.70, 80.98, 1.60

WALL, GAP, FLOOR_T, CORNER_R = 2.40, 0.30, 3.00, 6.00
WALL_FRONT = 3.00                              # 前端加厚至 3.00，使焊脚凹腔外仍留 1.00 mm 过审壁厚

IN_X0, IN_X1 = -GAP, PCB_W + GAP               # -0.30 ~ 51.00
IN_Y0 = -GAP                                   # -0.30（USB 后尾侧）
PCB_IN_Y1 = PCB_L + GAP                        # 81.28（PCB 板边位置）
OLED_EXT_Y = 12.22                             # 实测 8.5母座 + 2.45排针胶座 + 3.25 OLED 所需内腔伸长量
IN_Y1 = PCB_IN_Y1 + OLED_EXT_Y                 # 93.50（前端内壁）
OUT_X0, OUT_X1 = IN_X0 - WALL, IN_X1 + WALL    # -2.70 ~ 53.40
OUT_Y0, OUT_Y1 = IN_Y0 - WALL, IN_Y1 + WALL_FRONT  # -2.70 ~ 96.50（全长 99.20 mm）

# OLED 内嵌槽（U5 中心 X 25.35，屏 27×27 mm，有效玻璃宽约 25.5 mm）
OLED_CX = 25.35
OLED_POCKET_W = 28.00                          # X 11.35 ~ 39.35（27.0 + 每边 0.50）
OLED_POCKET_Z0 = 16.00                         # 底沿低于 PCB 3mm，兼容弯针高度误差
OLED_FRONT_LIP = 1.80                          # 外侧留 1.80 mm 前挡唇（Y 94.70 ~ 96.50）
OLED_LIP_Y0 = OUT_Y1 - OLED_FRONT_LIP          # 94.70（允许 OLED 蓝板正面最前到 94.5+）
OLED_GLASS_W = 25.50                           # 玻璃窗宽度（X 12.60 ~ 38.10）
OLED_GLASS_Z0 = 22.00                          # 玻璃窗下沿（Z 0~22.00 遮住底部 4 针焊点）

# OLED 下方 4 根前凸焊脚内部避让凹腔（留出外侧 1.00 mm 实体墙面过嘉立创审单）
PIN_RELIEF_W = 11.70                           # X 19.50 ~ 31.20
PIN_RELIEF_Y1 = OUT_Y1 - 1.00                  # 95.50
PIN_RELIEF_Z0 = 19.50

# 尾端内置 φ13.9×3mm 喇叭竖插卡槽（紧贴 -Y 屁股尾壁 Y -0.30~3.90，彻底让开舵机中间走廊）
SPK_CX = 25.35
SPK_SLOT_W = 14.50                             # X 18.10 ~ 32.60（每侧留 0.30 给 φ13.9 喇叭）
SPK_SLOT_Y1 = IN_Y0 + 4.20                     # Y -0.30 ~ 3.90（4.20 槽深：3.0 喇叭 + 1.2 背焊点/双面胶余量）
SPK_FRONT_T = 1.80                             # 前档壁 Y 3.90 ~ 5.70（距舵机出线端 Y27.3 足足隔 21.6mm）
SPK_WALL_Z1 = 14.00                            # 卡槽高 11mm（Z 3.0~14.0，兜住圆盘下部，顶部留空出线且距板底 5mm）
SPK_WIRE_W = 5.00                              # 前档壁正中 Z 8.0~14.0 留 5mm 出线槽

# SG90（耳片贴外壁 OUT_X0/OUT_X1，壳内段 15.9 mm）
SERVO_L, SERVO_W = 22.20, 11.80
SERVO_IN_DEPTH = 15.90
Z_SERVO = FLOOR_T                              # 3.00
Z_SERVO_TOP = Z_SERVO + SERVO_W                # 14.80
Z_SERVO_MID = (Z_SERVO + Z_SERVO_TOP) / 2.0    # 8.90

SERVO_Y = {
    'S1': (64.90, 23.40),
    'S3': (16.00, 23.40),
    'S2': (64.90, 23.40),
    'S4': (16.00, 23.40),
}
SERVO_IN_LEFT = (IN_X0, OUT_X0 + SERVO_IN_DEPTH)    # -0.30 ~ 13.20
SERVO_IN_RIGHT = (OUT_X1 - SERVO_IN_DEPTH, IN_X1)   # 37.50 ~ 51.00

# 侧壁固定孔（耳片在壳外，M2.3×6 自攻入 4.0mm PLA 底孔；加粗至 R2.00 保壁厚 >= 1.10mm）
EAR_DY = 13.70
SIDE_PILOT_R = 0.90
SIDE_BOSS_R = 2.00
SIDE_BOSS_INSET = 1.60
SIDE_HOLE_Z = Z_SERVO_MID

# 出轴窗
WIN_HALF_Y = 11.75
WIN_Z0, WIN_Z1 = 2.40, 15.70

# 舵机夹壁（高度 14.50 避让 S1/S2 引脚；靠排线口一侧中间 Z 5.5~12.3 挖空）
CLAMP_T = 1.20
CLAMP_Z0 = Z_SERVO
CLAMP_Z1 = 14.50
CLAMP_WIRE_Z0 = 5.50
CLAMP_WIRE_Z1 = 12.30
CLAMP_POST_W = 1.40
CLAMP_GAP_BACK = 1.00

# 侧壁排线与上板通道 ×2
SLOT_Y = (32.50, 48.80)
SLOT_Z = (14.50, 23.40)

Z_PCB_BOT = 19.00
Z_PCB_TOP = Z_PCB_BOT + PCB_T
Z_WALL_TOP = Z_PCB_TOP + 2.80   # 23.40

# 尾壁（Y=-2.70..-0.30）J1 电源线缺口
J1_NOTCH_X = (41.00, 47.00)
J1_NOTCH_Z0 = 19.00

# 右侧壁（X=51.00..53.40）J2 白色排插让位缺口（保留 Z 15.4..20.2 上梁）
J2_NOTCH_Y = (61.50, 75.50)
J2_NOTCH_Z0 = 20.20

BOSS_H = 3.00
CYL_SEC = 64


def box(x0, x1, y0, y1, z0, z1):
    m = tbox(extents=[abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)])
    m.apply_translation([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0])
    return m


def cyl_z(cx, cy, z0, z1, r, sec=CYL_SEC):
    m = tcyl(radius=r, height=abs(z1 - z0), sections=sec)
    m.apply_translation([cx, cy, (z0 + z1) / 2.0])
    return m


def cyl_x(cx0, cx1, cy, cz, r, sec=CYL_SEC):
    m = tcyl(radius=r, height=abs(cx1 - cx0), sections=sec)
    m.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [0, 1, 0]))
    m.apply_translation([(cx0 + cx1) / 2.0, cy, cz])
    return m


def prism_x_tri(p1, p2, p3, x0, x1):
    """YZ 平面三角形沿 X 挤出"""
    verts = [
        (x0, p1[0], p1[1]), (x0, p2[0], p2[1]), (x0, p3[0], p3[1]),
        (x1, p1[0], p1[1]), (x1, p2[0], p2[1]), (x1, p3[0], p3[1]),
    ]
    faces = [(0, 1, 2), (3, 5, 4),
             (0, 3, 4), (0, 4, 1),
             (1, 4, 5), (1, 5, 2),
             (2, 5, 3), (2, 3, 0)]
    m = trimesh.Trimesh(vertices=verts, faces=faces, process=True)
    trimesh.repair.fix_normals(m)
    if m.volume < 0:
        m.invert()
    return m


def diff(a, blist):
    return trimesh.boolean.difference([a] + list(blist), engine='manifold')


def union(alist):
    return trimesh.boolean.union(list(alist), engine='manifold')


def build():
    # 1. 底板 + 四壁（前端加长到 OUT_Y1 = 96.30）
    parts = [
        box(OUT_X0, OUT_X1, OUT_Y0, OUT_Y1, 0.0, FLOOR_T),
        box(OUT_X0, IN_X0, OUT_Y0, OUT_Y1, FLOOR_T, Z_WALL_TOP),
        box(IN_X1, OUT_X1, OUT_Y0, OUT_Y1, FLOOR_T, Z_WALL_TOP),
        box(IN_X0, IN_X1, OUT_Y0, IN_Y0, FLOOR_T, Z_WALL_TOP),
        box(IN_X0, IN_X1, IN_Y1, OUT_Y1, FLOOR_T, Z_WALL_TOP),
    ]
    print('  底板 + 四壁（+Y 端加长到 %.2f）...' % OUT_Y1)
    shell = union(parts)

    # 2. 外圆角
    R = CORNER_R
    rounded = union([
        box(OUT_X0 + R, OUT_X1 - R, OUT_Y0 + R, OUT_Y1 - R, 0, Z_WALL_TOP),
        box(OUT_X0, OUT_X0 + R, OUT_Y0 + R, OUT_Y1 - R, 0, Z_WALL_TOP),
        box(OUT_X1 - R, OUT_X1, OUT_Y0 + R, OUT_Y1 - R, 0, Z_WALL_TOP),
        box(OUT_X0 + R, OUT_X1 - R, OUT_Y0, OUT_Y0 + R, 0, Z_WALL_TOP),
        box(OUT_X0 + R, OUT_X1 - R, OUT_Y1 - R, OUT_Y1, 0, Z_WALL_TOP),
        cyl_z(OUT_X0 + R, OUT_Y0 + R, 0, Z_WALL_TOP, R),
        cyl_z(OUT_X1 - R, OUT_Y0 + R, 0, Z_WALL_TOP, R),
        cyl_z(OUT_X0 + R, OUT_Y1 - R, 0, Z_WALL_TOP, R),
        cyl_z(OUT_X1 - R, OUT_Y1 - R, 0, Z_WALL_TOP, R),
    ])
    print('  外圆角 ...')
    shell = trimesh.boolean.intersection([shell, rounded], engine='manifold')

    # 3. 侧壁出轴窗 ×4
    wins = []
    for key, left in [('S1', True), ('S3', True), ('S2', False), ('S4', False)]:
        yc, _ = SERVO_Y[key]
        if left:
            wins.append(box(OUT_X0 - 1, IN_X0 + 0.01,
                            yc - WIN_HALF_Y, yc + WIN_HALF_Y, WIN_Z0, WIN_Z1))
        else:
            wins.append(box(IN_X1 - 0.01, OUT_X1 + 1,
                            yc - WIN_HALF_Y, yc + WIN_HALF_Y, WIN_Z0, WIN_Z1))
    print('  出轴窗口 x4 ...')
    shell = diff(shell, wins)

    # 4. 侧壁排线与上板通道 ×2
    slots = [
        box(OUT_X0 - 1, IN_X0 + 0.01, SLOT_Y[0], SLOT_Y[1], SLOT_Z[0], SLOT_Z[1]),
        box(IN_X1 - 0.01, OUT_X1 + 1, SLOT_Y[0], SLOT_Y[1], SLOT_Z[0], SLOT_Z[1]),
    ]
    print('  侧壁排线+上板通道 x2 ...')
    shell = diff(shell, slots)

    # 5. 尾壁（Y=-2.7）J1 电源线缺口 + 右壁（X=53.4）J2 排插让位缺口
    j1_notch = box(J1_NOTCH_X[0], J1_NOTCH_X[1],
                   OUT_Y0 - 1, IN_Y0 + 0.01, J1_NOTCH_Z0, Z_WALL_TOP + 1)
    j2_notch = box(IN_X1 - 0.01, OUT_X1 + 1,
                   J2_NOTCH_Y[0], J2_NOTCH_Y[1], J2_NOTCH_Z0, Z_WALL_TOP + 1)
    print('  J1 电源线缺口 + J2 右侧缺口 ...')
    shell = diff(shell, [j1_notch, j2_notch])

    # 6. 狗脸前端 OLED 内嵌槽 + 4针焊尖内部避让槽 + 玻璃窗下沿
    oled_pocket = box(OLED_CX - OLED_POCKET_W / 2.0, OLED_CX + OLED_POCKET_W / 2.0,
                      IN_Y1 - 0.01, OLED_LIP_Y0, OLED_POCKET_Z0, Z_WALL_TOP + 1)
    oled_pin_relief = box(OLED_CX - PIN_RELIEF_W / 2.0, OLED_CX + PIN_RELIEF_W / 2.0,
                          OLED_LIP_Y0 - 0.05, PIN_RELIEF_Y1, PIN_RELIEF_Z0, Z_WALL_TOP + 1)
    oled_glass = box(OLED_CX - OLED_GLASS_W / 2.0, OLED_CX + OLED_GLASS_W / 2.0,
                     OLED_LIP_Y0 - 0.1, OUT_Y1 + 1, OLED_GLASS_Z0, Z_WALL_TOP + 1)
    print('  OLED 内嵌槽 (28.0 x Z 16~23.4) + 前凸焊脚凹腔 (Y 95.5) + 玻璃窗下沿 (25.5 x Z 22~23.4) ...')
    shell = diff(shell, [oled_pocket, oled_pin_relief, oled_glass])

    # 7. 舵机夹壁 ×4
    clamps = []
    for key, left in [('S1', True), ('S3', True), ('S2', False), ('S4', False)]:
        yc, yw = SERVO_Y[key]
        y_lo, y_hi = yc - yw / 2.0, yc + yw / 2.0
        wire_on_hi = key in ('S3', 'S4')
        if left:
            x0, x1 = SERVO_IN_LEFT[0], SERVO_IN_LEFT[1]
            post_x0 = x1 + CLAMP_GAP_BACK
            post_x1 = post_x0 + CLAMP_POST_W
            span_x0, span_x1 = x0, post_x1
        else:
            x0, x1 = SERVO_IN_RIGHT[0], SERVO_IN_RIGHT[1]
            post_x1 = x0 - CLAMP_GAP_BACK
            post_x0 = post_x1 - CLAMP_POST_W
            span_x0, span_x1 = post_x0, x1

        if wire_on_hi:
            clamps.append(box(x0, x1, y_lo - CLAMP_T, y_lo, CLAMP_Z0, CLAMP_Z1))
            wy0, wy1 = y_hi, y_hi + CLAMP_T
        else:
            clamps.append(box(x0, x1, y_hi, y_hi + CLAMP_T, CLAMP_Z0, CLAMP_Z1))
            wy0, wy1 = y_lo - CLAMP_T, y_lo

        clamps.append(box(span_x0, span_x1, wy0, wy1, CLAMP_Z0, CLAMP_WIRE_Z0))
        clamps.append(box(span_x0, span_x1, wy0, wy1, CLAMP_WIRE_Z1, CLAMP_Z1))
        clamps.append(box(post_x0, post_x1, wy0, wy1, CLAMP_WIRE_Z0, CLAMP_WIRE_Z1))

    print('  舵机夹壁 x4 ...')
    shell = union([shell] + clamps)

    # 8. PCB 支撑平台（分尾端左右 2 条避开正中喇叭槽 + OLED 侧 2 条，均带 45° 斜坡免支撑）
    bosses = [
        # 尾端左托台（X 2.0~15.0 托住 U1 左排）+ 右托台（X 35.7~40.5 托住 U2 右排）
        box(2.0, 15.0, IN_Y0, 4.40, Z_PCB_BOT - BOSS_H, Z_PCB_BOT),
        prism_x_tri((IN_Y0, Z_PCB_BOT - BOSS_H), (4.40, Z_PCB_BOT - BOSS_H),
                    (IN_Y0, Z_PCB_BOT - BOSS_H - 4.70), 2.0, 15.0),
        box(35.7, 40.5, IN_Y0, 4.40, Z_PCB_BOT - BOSS_H, Z_PCB_BOT),
        prism_x_tri((IN_Y0, Z_PCB_BOT - BOSS_H), (4.40, Z_PCB_BOT - BOSS_H),
                    (IN_Y0, Z_PCB_BOT - BOSS_H - 4.70), 35.7, 40.5),
        # OLED 侧左平台 + 锚固柱
        box(IN_X0, 19.5, 76.80, PCB_IN_Y1, Z_PCB_BOT - BOSS_H, Z_PCB_BOT),
        prism_x_tri((76.80, Z_PCB_BOT - BOSS_H), (PCB_IN_Y1, Z_PCB_BOT - BOSS_H),
                    (PCB_IN_Y1, Z_PCB_BOT - BOSS_H - 4.48), IN_X0, 19.5),
        box(IN_X0, 10.8, 76.80, IN_Y1, FLOOR_T, Z_PCB_BOT - BOSS_H),
        # OLED 侧右平台 + 锚固柱
        box(31.0, IN_X1, 76.80, PCB_IN_Y1, Z_PCB_BOT - BOSS_H, Z_PCB_BOT),
        prism_x_tri((76.80, Z_PCB_BOT - BOSS_H), (PCB_IN_Y1, Z_PCB_BOT - BOSS_H),
                    (PCB_IN_Y1, Z_PCB_BOT - BOSS_H - 4.48), 31.0, IN_X1),
        box(39.9, IN_X1, 76.80, IN_Y1, FLOOR_T, Z_PCB_BOT - BOSS_H),
    ]
    print('  PCB 支撑平台 x4（尾端左右分立让出屁股喇叭槽，全免支撑）...')
    shell = union([shell] + bosses)

    # 9. 侧壁螺丝内凸台 + φ1.80 自攻底孔 ×8
    side_bosses, side_holes, wire_clears = [], [], []
    for cx_left, key in [(True, 'S1'), (True, 'S3'), (False, 'S2'), (False, 'S4')]:
        yc, yw = SERVO_Y[key]
        y_lo, y_hi = yc - yw / 2.0, yc + yw / 2.0
        wy0, wy1 = (y_hi, y_hi + CLAMP_T) if key in ('S3', 'S4') else (y_lo - CLAMP_T, y_lo)
        if cx_left:
            wire_clears.append(box(IN_X0 - 0.1, SERVO_IN_LEFT[1] + CLAMP_GAP_BACK, wy0, wy1, CLAMP_WIRE_Z0, CLAMP_WIRE_Z1))
        else:
            wire_clears.append(box(SERVO_IN_RIGHT[0] - CLAMP_GAP_BACK, IN_X1 + 0.1, wy0, wy1, CLAMP_WIRE_Z0, CLAMP_WIRE_Z1))
        for hy in (yc - EAR_DY, yc + EAR_DY):
            if cx_left:
                bx0, bx1 = IN_X0 - 0.1, IN_X0 + SIDE_BOSS_INSET
                hx0, hx1 = OUT_X0 - 1.0, IN_X0 + SIDE_BOSS_INSET + 1.0
            else:
                bx0, bx1 = IN_X1 - SIDE_BOSS_INSET, IN_X1 + 0.1
                hx0, hx1 = IN_X1 - SIDE_BOSS_INSET - 1.0, OUT_X1 + 1.0
            side_bosses.append(cyl_x(bx0, bx1, hy, SIDE_HOLE_Z, SIDE_BOSS_R, sec=32))
            side_holes.append(cyl_x(hx0, hx1, hy, SIDE_HOLE_Z, SIDE_PILOT_R, sec=32))

    print('  侧壁内凸台 + φ1.80 自攻底孔 x8 ...')
    shell = union([shell] + side_bosses)
    shell = diff(shell, side_holes + wire_clears)

    # 10. 尾端屁股尾壁内置 φ13.9×3mm 喇叭竖插卡槽 + 尾壁 5 孔梅花出音口
    sx0, sx1 = SPK_CX - SPK_SLOT_W / 2.0, SPK_CX + SPK_SLOT_W / 2.0
    sy_front = SPK_SLOT_Y1 + SPK_FRONT_T
    spk_walls = [
        # 左右侧翼贴尾壁，壁厚 2.00 mm（距舵机 X13.2/37.5 留 2.9mm 宽敞间隙）
        box(sx0 - 2.00, sx0, IN_Y0 - 0.1, sy_front, FLOOR_T - 0.05, SPK_WALL_Z1),
        box(sx1, sx1 + 2.00, IN_Y0 - 0.1, sy_front, FLOOR_T - 0.05, SPK_WALL_Z1),
        # 前挡壁（Y 3.90~5.70），Z 8.0 以上正中留 5 mm 出线槽直通中廊
        box(sx0 - 0.05, sx1 + 0.05, SPK_SLOT_Y1, sy_front, FLOOR_T - 0.05, 8.00),
        box(sx0 - 0.05, SPK_CX - SPK_WIRE_W / 2.0, SPK_SLOT_Y1, sy_front, 8.00, SPK_WALL_Z1),
        box(SPK_CX + SPK_WIRE_W / 2.0, sx1 + 0.05, SPK_SLOT_Y1, sy_front, 8.00, SPK_WALL_Z1),
    ]
    spk_cz = 3.00 + 6.95   # 9.95
    sound_holes = []
    for dx, dz in [(0.0, 0.0), (-3.0, -3.0), (3.0, -3.0), (-3.0, 3.0), (3.0, 3.0)]:
        h = tcyl(radius=1.10, height=WALL + 1.0, sections=32)
        h.apply_transform(trimesh.transformations.rotation_matrix(np.pi / 2, [1, 0, 0]))
        h.apply_translation([SPK_CX + dx, (OUT_Y0 + IN_Y0) / 2.0, spk_cz + dz])
        sound_holes.append(h)
    print('  屁股尾壁 φ13.9×3mm 喇叭竖插槽 (Y-0.3~5.7) + 尾壁 5 孔出音口 ...')
    shell = union([shell] + spk_walls)
    shell = diff(shell, sound_holes)

    shell = trimesh.boolean.intersection([shell, rounded], engine='manifold')
    return shell


def main():
    print('=' * 62)
    print('机器狗底壳 box11（舵机扩口优化版）（实测 OLED 14.5mm + 焊脚避让 + J2 缺口）')
    print('=' * 62)
    shell = build()
    shell.merge_vertices()
    trimesh.repair.fill_holes(shell)
    trimesh.repair.fix_normals(shell)

    b = shell.bounds
    print()
    print('  bbox X %.2f~%.2f (%.2f)  Y %.2f~%.2f (%.2f)  Z %.2f~%.2f (%.2f)' % (
        b[0][0], b[1][0], b[1][0] - b[0][0],
        b[0][1], b[1][1], b[1][1] - b[0][1],
        b[0][2], b[1][2], b[1][2] - b[0][2]))
    print('  体积 %.0f mm3   PLA %.1f g   面 %d   水密 %s' % (
        shell.volume, shell.volume * 1.24 / 1000, len(shell.faces), shell.is_watertight))

    stl_path = os.path.join(OUT_DIR, 'shell_bottom_box11.stl')
    shell.export(stl_path)
    chk = trimesh.load(stl_path)
    chk.merge_vertices()
    print('  已写出 %s（水密 %s，体积 %.0f）' % (stl_path, chk.is_watertight, chk.volume))


if __name__ == '__main__':
    main()
