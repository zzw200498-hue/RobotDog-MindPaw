# 机器狗-基于MindPaw (`RobotDog-MindPaw`)

基于开源桌面四足机器狗项目 [MindPaw](https://github.com/ace-trump-tech/MindPaw) 二次开发与整机重构的 **紧凑型四足桌面机器狗**。  
本仓库完整开源了从 **自制载板 PCB v2、内置锂电充放电系统、参数化 3D 打印外壳（`box11` + `top_v10`）、SU-03T 离线语音配置与烧录教程、修复版 ESP8266 固件** 到 **完整物料清单（BOM）与实装踩坑指南** 的全部工程资料。

> **致谢**：软件基础框架与动作/表情/Web 控制体系源自开源项目 [`ace-trump-tech/MindPaw`](https://github.com/ace-trump-tech/MindPaw)，本仓库在此基础上完成了紧凑双层载板设计、离线语音驱动修复、舵机映射校准、内置 `5V/2A` 锂电供电方案以及全套参数化外壳建模与实装验证。

---

## 实物展示与定稿外壳

<table>
  <tr>
    <td align="center"><img src="docs/images/photo_01_front_oled.jpg" width="320" alt="正面 OLED 效果"><br><b>正面：0.96 寸 OLED 三面开口直贴</b></td>
    <td align="center"><img src="docs/images/photo_02_rear_ports.jpg" width="320" alt="背面尾壁接口实拍"><br><b>背面（top_v9 原型）：充电口 / ESP 口 / KEY 键</b></td>
  </tr>
  <tr>
    <td align="center"><img src="docs/images/photo_03_right_j2.jpg" width="320" alt="右侧 J2 与排线窗"><br><b>右侧：SG90 排线拱窗 + J2 接口窗口</b></td>
    <td align="center"><img src="docs/images/photo_04_left_side.jpg" width="320" alt="左侧与顶部扬声器出音孔"><br><b>左侧：紧凑整机 + 顶盖 19 孔扬声器出音</b></td>
  </tr>
</table>

### 定稿顶壳 `top_v10` 精修说明（基于上方 `top_v9` 实物反馈优化）

![top_v10 尾壁三窗收紧与内置 Type-C 台阶预览](docs/images/top10_rear_preview.png)

相比实物拍摄时的 `top_v9` 原型，本仓库提供的定稿顶壳 **`shell_top_v10.stl`** 重点修复了 3 处结构细节并通过全量干涉检测（0 碰撞）：
1. **内置绿板 `Type-C` 顶贴台阶 + 后抵挡墙**：顶贴平台下表面 `Z = 47.80 mm`，绿板可直接用双面胶/热熔胶粘平对齐，**彻底告别垫纸巾垫高**；后挡墙直连顶板，插拔充电线不后退。
2. **收紧 `MH-CD42 KEY` 按键窗**：由 `8.0 × 5.4 mm` 缩减至 **`5.0 × 4.0 mm`**（面积缩小约 47%）。
3. **收紧 `NodeMCU (ESP)` 尾部 `Type-C` 窗**：由 `14.0 × 8.0 mm` 缩减至 **`11.5 × 5.6 mm`**，底边抬高 `2.5 mm` 消除口下空缝。

---

## 原理图与 PCB v2 预览

<table>
  <tr>
    <td align="center"><img src="hardware/pcb/schematic_v2.png" width="420" alt="载板原理图 v2"><br><b>原理图（<code>schematic_v2.png</code>）</b></td>
    <td align="center"><img src="hardware/pcb/pcb_layout_v2.png" width="420" alt="载板 PCB v2 布局"><br><b>双层 PCB 布局与走线（<code>pcb_layout_v2.png</code>）</b></td>
  </tr>
</table>

---

## 硬件特性一览

- **整机尺寸**：`56.10 × 99.20 × 55.00 mm`（底壳高 `23.40 mm` + 顶壳高 `31.60 mm`）
- **自制双层载板 PCB v2**：`50.70 × 80.98 × 1.60 mm`，立创 EDA 专业版工程源文件（DRC 0 违规）
- **主控与显示**：加宽版 `NodeMCU V3 (ESP8266, 27.94 mm 排距)` + `0.96 寸 I2C OLED (SSD1306)`
- **离线语音交互**：`SU-03T (HLK-V20)` 21 条中文离线命令词 + 顶置 `φ40 mm` 大扬声器 + `φ4.2 mm` 驻极体咪头
- **四足执行机构**：`4 × SG90` 舵机，内置上电回中、`/center` 网页接口与串口 `center`/`90` 回中指令
- **内置高倍率锂电**：`25C 802035 550mAh` 航模电池 + `MH-CD42 标准版 (5V/2A)` 充放电管理 + 独立 `Type-C` 充电口

---

## 仓库目录结构

```text
RobotDog-MindPaw/
├── README.md                                  # 项目总览与快速上手
├── BOM.md                                     # 完整物料清单与采购避坑指南
├── docs/
│   ├── images/                                # 4 张实物装配图 + top_v10 渲染图
│   ├── wiring_and_power.md                    # 载板引脚映射、供电焊接、安全规范与排障总表
│   └── su03t_guide.md                         # 智能公元配置、21 条指令表与 B6/B7 烧录教程
├── firmware/                                  # ESP8266 PlatformIO 工程（含已修复舵机与语音驱动）
│   ├── platformio.ini
│   ├── data/                                  # Web 控制页面（LittleFS）
│   ├── lib/ArduCAM/                           # 本地依赖库
│   └── src/                                   # 主程序与驱动源码
└── hardware/
    ├── pcb/
    │   ├── MindPaw_v2_EasyEDA_Pro.epro2       # 立创 EDA 专业版工程源文件
    │   ├── schematic_v2.png                   # 载板原理图预览（1920×1360）
    │   ├── pcb_layout_v2.png                  # 载板 PCB 布局与走线预览（1920×1360）
    │   └── README.md                          # 打板与焊接注意事项
    └── 3d_shell/
        ├── README.md                          # 外壳参数、打印参数与组装指南
        ├── scripts/                           # Python (trimesh) 参数化生成脚本
        │   ├── build_shell_box11.py           # 底座（扩宽 SG90 槽版）
        │   └── build_top_v10.py               # 顶壳（精修尾壁 + 内置 Type-C 台阶定稿版）
        └── stl/                               # 直接可提交 3D 打印的 STL 文件
            ├── shell_bottom_box11.stl
            └── shell_top_v10.stl
```

---

## 快速复刻流程

1. **采购物料与打板**：查看 [BOM.md](BOM.md) 采购器件（重点核对 **NodeMCU `27.94 mm` 加宽版**、**`25C` 高倍率电池**、**`MH-CD42` 标准版**）；用立创 EDA 专业版打开 [MindPaw_v2_EasyEDA_Pro.epro2](hardware/pcb/MindPaw_v2_EasyEDA_Pro.epro2) 导出 Gerber 打板。
2. **打印外壳**：直接将 [`shell_bottom_box11.stl`](hardware/3d_shell/stl/shell_bottom_box11.stl) 与 [`shell_top_v10.stl`](hardware/3d_shell/stl/shell_top_v10.stl) 提交 3D 打印（推荐嘉立创 X 树脂或 `0.2 mm` 层高 PLA/PETG），详见 [3D 外壳说明](hardware/3d_shell/README.md)。
3. **烧录 ESP8266 固件**：
   - ⚠️ **烧录前务必拔下 `SU-03T` 并断开 `J1` 电源**（防止 `B7` 拉住 `D3/GPIO0` 导致下载超时，且避免 USB 与电池双路 `5V` 倒灌）。
   - 使用 PlatformIO 编译并上传 `firmware/`：
     ```powershell
     pio run -d firmware
     pio run -d firmware -t upload
     pio run -d firmware -t uploadfs
     ```
   - 装舵机摆臂前，可通过上电自动回中、访问 `/center` 或串口发送 `center` / `90` 将四路舵机归中至 `90°`。
4. **配置并烧录 `SU-03T` 离线语音模块**：详见 [docs/su03t_guide.md](docs/su03t_guide.md)。
   - ⚠️ **核心避坑**：`SU-03T` 必须拔下来接 **`B6/B7` (`UART1`)** 烧录，且在 `UniOneUpdateTool.exe` 中**务必选择带 `_update` 后缀的 `jx_su_03t_release_update.bin`**，否则工具虽提示成功但模块上电不响。
5. **焊接供电与整机装配**：按 [docs/wiring_and_power.md](docs/wiring_and_power.md) 焊接 `MH-CD42` 6 个焊盘并做好焊点绝缘，装入外壳后用 `6~8 mm` 双面胶沿平底合盖即可完成整机装配。

---

## 详细文档导航

- [完整物料清单（BOM.md）](BOM.md)
- [载板接口映射、供电系统焊接规范与踩坑排障（docs/wiring_and_power.md）](docs/wiring_and_power.md)
- [SU-03T 离线语音配置表与串口烧录避坑教程（docs/su03t_guide.md）](docs/su03t_guide.md)
- [载板 PCB v2 说明（hardware/pcb/README.md）](hardware/pcb/README.md)
- [3D 打印外壳说明与参数化脚本（hardware/3d_shell/README.md）](hardware/3d_shell/README.md)
