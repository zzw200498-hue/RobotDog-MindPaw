#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_top_v10.py —— 机器狗顶壳 v10（开源定稿候选：按 2026-12-20 实拍图优化尾壁三窗 + 内置 Type-C 绿板顶贴台阶与后挡墙）

在 top_v9（方案A：无底边 7 个合盖卡扣、全平底边 Z=23.40 直接贴双面胶）基础上精修尾壁 3 处：
1. 内置绿板 Type-C 顶贴台阶 + 后抵挡墙（彻底不用塞纸巾垫高！）：
   - 顶贴平台 X 3.50~20.50, Y -1.70~15.20, Z 47.80~50.00（低于 Z51.00 顶圆角不穿模，下表面 Z47.80 直贴绿板）；
   - 后抵挡墙 X 4.50~19.50, Y 13.80~15.20, Z 42.80~53.30（直连顶板加强，插充电线时抵住不后退，留足 15.50 mm 槽深）；
   - 绿板 Type-C 窗收紧至 11.50 × 5.80 mm（X 6.25~17.75, Z 42.00~47.80）。
2. 收紧 MH-CD42 KEY 按键窗：8.0 × 5.4 mm → 5.0 × 4.0 mm（X 39.00~44.00, Z 43.30~47.30，面积缩小约 47% 更精致）。
3. 收紧 NodeMCU (ESP) Type-C 窗：14.0 × 8.0 mm → 11.5 × 5.6 mm（X 19.05~30.55, Z 30.80~36.40，底边抬高 2.5 mm 消除下方空缝）。
4. 尾壁上方合并让位槽分区匹配左右平台高度（左 X 3.50~20.80 至 Z 47.80；右 X 20.80~47.20 至 Z 48.30），外留 1.00 mm 实体墙。
"""

import os
import math
import numpy as np
import trimesh

OUT_DIR = os.path.dirname(os.path.abspath(__file__))

# ---------- 底座外廓（与已打印 box10 完全同步齐平）----------
TX0, TX1 = -2.70, 53.40                       # 宽 56.10
TY0, TY1 = -2.70, 96.50                       # 长 99.20
Z0, Z1 = 23.40, 55.00                         # 顶壳高度 31.60，整机高 55.00
R_SIDE, R_TOP = 6.00, 4.00

WALL = 2.40
PLATE_T = 2.00
IX0, IX1 = TX0 + WALL, TX1 - WALL             # -0.30 ~ 51.00
IY0, IY1 = TY0 + WALL, TY1 - WALL             # -0.30 ~ 94.10
PLATE_BOT = Z1 - PLATE_T                      # 53.00
R_SIDE_IN = R_SIDE - WALL                     # 3.60
R_TOP_IN = max(0.80, R_TOP - WALL)            # 1.60

# ---------- 正面 OLED 窗口 & 内部 PCB/FPC 嵌槽（U5 中心 X = 25.35）----------
OLED_CX = 25.35
GLASS_WIN_W = 25.50
OLED_POCKET_W = 29.00                         # X 10.85 ~ 39.85
OLED_Z0, OLED_Z1 = Z0, 42.80                  # 19.40 高三面开口视窗（下面完全开口至 Z23.40）
OLED_POCKET_Z1 = 48.80
OLED_FRONT_SKIN = 1.00                        # 外侧前皮肤 Y 95.50 ~ 96.50（1.00 mm）

# ---------- 尾端 / 右侧开孔（2026-12-20 实拍精修）----------
J1_X0, J1_X1, J1_Z1 = 40.50, 47.50, 27.50
USB_X0, USB_X1, USB_Z0, USB_Z1 = 19.05, 30.55, 30.80, 36.40    # 11.50 × 5.60（收紧且抬高底边消除空缝）
CHG_X0, CHG_X1, CHG_Z0, CHG_Z1 = 6.25, 17.75, 42.00, 47.80     # 11.50 × 5.80（配顶贴台阶 Z47.80）
KEY_X0, KEY_X1, KEY_Z0, KEY_Z1 = 39.00, 44.00, 43.30, 47.30    # 5.00 × 4.00（精致按键小窗）
J2_Y0, J2_Y1, J2_Z1 = 61.50, 77.00, 29.00

# ---------- 顶壳前段 φ40 mm 大喇叭位（内径 φ41.80 放宽）----------
SPK_CX, SPK_CY = 25.35, 66.50
SPK_R_IN, SPK_R_OUT = 20.90, 22.40
SPK_Z0 = 47.00
SPK_HOLE_R = 1.20                             # 19 个 φ2.40 顶部透音孔


def box(x0, x1, y0, y1, z0, z1):
    m = trimesh.creation.box(extents=[abs(x1 - x0), abs(y1 - y0), abs(z1 - z0)])
    m.apply_translation([(x0 + x1) / 2.0, (y0 + y1) / 2.0, (z0 + z1) / 2.0])
    return m


def cyl_z(cx, cy, z0, z1, r, sec=48):
    m = trimesh.creation.cylinder(radius=r, height=abs(z1 - z0), sections=sec)
    m.apply_translation([cx, cy, (z0 + z1) / 2.0])
    return m


def ring_points(x0, x1, y0, y1, r_xy, z, corner_sec=16):
    """生成逆时针圆角矩形单圈顶点（4*corner_sec 个点）"""
    pts = []
    corners = [
        (x1 - r_xy, y0 + r_xy, -math.pi / 2.0, 0.0),
        (x1 - r_xy, y1 - r_xy, 0.0, math.pi / 2.0),
        (x0 + r_xy, y1 - r_xy, math.pi / 2.0, math.pi),
        (x0 + r_xy, y0 + r_xy, math.pi, 1.5 * math.pi),
    ]
    for cx, cy, a0, a1 in corners:
        for a in np.linspace(a0, a1, corner_sec):
            pts.append((cx + r_xy * math.cos(a), cy + r_xy * math.sin(a), z))
    return pts


def rounded_dome_box(x0, x1, y0, y1, z0, z1, r_side, r_top, corner_sec=16, dome_sec=12):
    """生成侧面 R=r_side、顶部边缘 R=r_top 圆角的封闭实体"""
    rings = [ring_points(x0, x1, y0, y1, r_side, z0, corner_sec)]
    z_arc0 = z1 - r_top
    for k in range(dome_sec + 1):
        theta = (k / float(dome_sec)) * (math.pi / 2.0)
        z = z_arc0 + r_top * math.sin(theta)
        inset = r_top * (1.0 - math.cos(theta))
        r_xy = r_side - inset
        assert r_xy > 0.05, f'r_xy too small: {r_xy}'
        rings.append(ring_points(x0 + inset, x1 - inset, y0 + inset, y1 - inset, r_xy, z, corner_sec))

    n = len(rings[0])
    verts = []
    for r in rings:
        verts.extend(r)
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    bot_idx = len(verts)
    verts.append((cx, cy, z0))
    top_idx = len(verts)
    verts.append((cx, cy, z1))

    faces = []
    for ri in range(len(rings) - 1):
        b0 = ri * n
        b1 = (ri + 1) * n
        for j in range(n):
            jn = (j + 1) % n
            faces.append((b0 + j, b0 + jn, b1 + jn))
            faces.append((b0 + j, b1 + jn, b1 + j))
    for j in range(n):
        jn = (j + 1) % n
        faces.append((bot_idx, jn, j))
    top_b = (len(rings) - 1) * n
    for j in range(n):
        jn = (j + 1) % n
        faces.append((top_idx, top_b + j, top_b + jn))

    m = trimesh.Trimesh(vertices=np.array(verts), faces=np.array(faces), process=True)
    m.merge_vertices()
    trimesh.repair.fix_normals(m)
    if m.volume < 0:
        m.invert()
    assert m.is_watertight, 'rounded_dome_box must be watertight'
    return m


def diff(a, bs):
    return trimesh.boolean.difference([a] + list(bs), engine='manifold')


def union(alist):
    return trimesh.boolean.union(list(alist), engine='manifold')


def make_oled_cradle():
    """正面 OLED 两侧导墙 + 顶部限位唇（无底边合盖卡扣）"""
    left_guide = box(8.85, 10.85, 90.00, IY1 + 0.30, Z0, 50.30)
    right_guide = box(39.85, 41.85, 90.00, IY1 + 0.30, Z0, 50.30)
    top_lip = box(8.85, 41.85, 91.50, IY1 + 0.30, OLED_POCKET_Z1, 50.30)
    return [left_guide, right_guide, top_lip]


def make_battery_ribs():
    """内顶 802035 (40×20×8 mm) 电池宽裕限位筋"""
    rear_rib = box(12.00, 38.70, 18.20, 19.60, 47.00, PLATE_BOT + 0.30)
    front_rib = box(12.00, 38.70, 42.00, 43.40, 47.00, PLATE_BOT + 0.30)
    return [rear_rib, front_rib]


def make_typec_mount():
    """绿板 Type-C 内置顶贴台阶（Z47.80 下表面直贴绿板免塞纸巾）+ 连顶板后抵挡墙（插线防退缩）"""
    top_shelf = box(3.50, 20.50, -1.70, 15.20, 47.80, 50.00)
    back_stop = box(4.50, 19.50, 13.80, 15.20, 42.80, PLATE_BOT + 0.30)
    return [top_shelf, back_stop]


def make_mh_cd42_mount():
    """MH-CD42 标准版 顶贴支架 + 后抵挡墙"""
    top_shelf = box(21.50, 46.50, -1.70, 16.60, 48.30, 50.00)
    back_stop = box(23.00, 45.00, 15.20, 16.60, 43.20, PLATE_BOT + 0.30)
    return [top_shelf, back_stop]


def build():
    print('顶壳 v10 [开源定稿候选·尾壁精修+内置Type-C顶贴台阶] %.2f x %.2f x %.2f (Z %.2f~%.2f)' % (
        TX1 - TX0, TY1 - TY0, Z1 - Z0, Z0, Z1))
    outer = rounded_dome_box(TX0, TX1, TY0, TY1, Z0, Z1, R_SIDE, R_TOP)
    cavity = rounded_dome_box(IX0, IX1, IY0, IY1, Z0 - 0.50, PLATE_BOT, R_SIDE_IN, R_TOP_IN)
    shell = diff(outer, [cavity])

    spk_ring = diff(
        cyl_z(SPK_CX, SPK_CY, SPK_Z0, PLATE_BOT + 0.30, SPK_R_OUT, sec=64),
        [
            cyl_z(SPK_CX, SPK_CY, SPK_Z0 - 0.50, PLATE_BOT + 0.50, SPK_R_IN, sec=64),
            box(SPK_CX - 7.50, SPK_CX + 7.50, SPK_CY - 25.0, SPK_CY + 25.0, SPK_Z0 - 0.50, PLATE_BOT + 0.50),
            box(SPK_CX - 25.0, SPK_CX + 25.0, SPK_CY - 7.50, SPK_CY + 7.50, SPK_Z0 - 0.50, PLATE_BOT + 0.50),
        ]
    )
    shell = union(
        [shell]
        + make_oled_cradle()
        + [spk_ring]
        + make_battery_ribs()
        + make_typec_mount()
        + make_mh_cd42_mount()
    )

    # 19 孔同心透音网：中心 1 + R6 6 孔 + R12 12 孔
    spk_holes = [cyl_z(SPK_CX, SPK_CY, PLATE_BOT - 1.00, Z1 + 1.00, SPK_HOLE_R, sec=32)]
    for k in range(6):
        a = k * math.pi / 3.0
        spk_holes.append(cyl_z(SPK_CX + 6.0 * math.cos(a), SPK_CY + 6.0 * math.sin(a),
                               PLATE_BOT - 1.00, Z1 + 1.00, SPK_HOLE_R, sec=32))
    for k in range(12):
        a = k * math.pi / 6.0
        spk_holes.append(cyl_z(SPK_CX + 12.0 * math.cos(a), SPK_CY + 12.0 * math.sin(a),
                               PLATE_BOT - 1.00, Z1 + 1.00, SPK_HOLE_R, sec=32))

    cuts = [
        # 1. 正面 OLED 三面开口穿透视窗（X 12.60~38.10, Z 23.35~42.80）
        box(OLED_CX - GLASS_WIN_W / 2.0, OLED_CX + GLASS_WIN_W / 2.0,
            92.80, TY1 + 1.00, Z0 - 0.05, OLED_Z1),
        # 1b. 正面 OLED 内部 PCB + 顶部金排线让位嵌槽（29.00 × 5.70 × 25.45 mm，外侧留 1.00 mm 前皮肤 Y 95.50~96.50）
        box(OLED_CX - OLED_POCKET_W / 2.0, OLED_CX + OLED_POCKET_W / 2.0,
            89.80, TY1 - OLED_FRONT_SKIN, Z0 - 0.05, OLED_POCKET_Z1),
        # 2. 右侧壁 J2 + SU 烧录口（Z 23.35~29.00，前移放宽至 Y 77.00）
        box(IX1 - 0.10, TX1 + 1.00, J2_Y0, J2_Y1, Z0 - 0.05, J2_Z1),
        # 3. 左右侧壁舵机排线/右侧咪头让位拱窗（Y 34.00~47.00, Z 23.35~27.00）
        box(TX0 - 1.00, IX0 + 0.15, 34.00, 47.00, Z0 - 0.05, 27.00),
        box(IX1 - 0.15, TX1 + 1.00, 34.00, 47.00, Z0 - 0.05, 27.00),
        # 4. 尾壁 NodeMCU Type-C 口（11.5×5.6 mm 精修）+ NodeMCU 后突局部让位 + J1 电源线缺口
        box(USB_X0, USB_X1, TY0 - 1.00, IY0 + 0.20, USB_Z0, USB_Z1),
        box(8.50, 41.00, -1.70, IY0 + 0.10, 28.00, 34.80),
        box(J1_X0, J1_X1, TY0 - 1.00, IY0 + 0.20, Z0 - 0.05, J1_Z1),
        # 5. 尾壁上方双窗（收紧绿板 Type-C 11.5×5.8 mm & 按键 5.0×4.0 mm）+ 分区让位槽（保左平台 Z47.80 / 右平台 Z48.30 完整）
        box(CHG_X0, CHG_X1, TY0 - 1.00, IY0 + 0.20, CHG_Z0, CHG_Z1),
        box(KEY_X0, KEY_X1, TY0 - 1.00, IY0 + 0.20, KEY_Z0, KEY_Z1),
        box(3.50, 20.80, -1.70, IY0 + 0.15, 41.50, 47.80),
        box(20.80, 47.20, -1.70, IY0 + 0.15, 41.50, 48.30),
    ] + spk_holes
    shell = diff(shell, cuts)
    return shell


def main():
    print('=' * 66)
    print('机器狗顶壳 top_v10（内置 Type-C 顶贴台阶 + 精修尾壁按键/ESP 开口）')
    print('=' * 66)
    shell = build()
    shell.merge_vertices()
    trimesh.repair.fill_holes(shell)
    trimesh.repair.fix_normals(shell)

    comps = len(shell.split(only_watertight=False))
    b = shell.bounds
    print('  bbox X %.2f~%.2f (%.2f)  Y %.2f~%.2f (%.2f)  Z %.2f~%.2f (%.2f)' % (
        b[0][0], b[1][0], b[1][0] - b[0][0],
        b[0][1], b[1][1], b[1][1] - b[0][1],
        b[0][2], b[1][2], b[1][2] - b[0][2]))
    print('  体积 %.0f mm3   PLA %.1f g   面 %d   连通域 %d   水密 %s   is_volume %s' % (
        shell.volume, shell.volume * 1.24 / 1000, len(shell.faces),
        comps, shell.is_watertight, shell.is_volume))

    out_p = os.path.join(OUT_DIR, 'shell_top_v10.stl')
    shell.export(out_p)
    chk = trimesh.load(out_p)
    chk.merge_vertices()
    print('  已写出 %s（水密 %s，连通域 %d，大小 %d 字节）' % (
        out_p, chk.is_watertight, len(chk.split(only_watertight=False)), os.path.getsize(out_p)))


if __name__ == '__main__':
    main()
