# 载板 PCB v2（立创 EDA 专业版）

## 工程文件与图纸预览

- [`MindPaw_v2_EasyEDA_Pro.epro2`](MindPaw_v2_EasyEDA_Pro.epro2)：立创 EDA 专业版完整工程（含原理图与 PCB，DRC 0 违规）
- [`schematic_v2.png`](schematic_v2.png)：载板原理图（1920×1360）
- [`pcb_layout_v2.png`](pcb_layout_v2.png)：载板双层 PCB 布局与走线图（1920×1360）

### 原理图预览

![载板原理图 v2](schematic_v2.png)

### PCB 布局与走线预览

![载板 PCB v2 布局走线](pcb_layout_v2.png)

## 核心规格

- **外形尺寸**：`50.70 × 80.98 × 1.60 mm`（2 层 FR-4 常规工艺即可，嘉立创免费/标准打样适用）
- **器件规模**：18 个器件 / 143 条走线
- **主控适配**：专为 **NodeMCU V3 加宽版（排距 `27.94 mm` / `1100 mil`）** 设计，切勿购买 `22.86 mm` 窄版
- **语音适配**：`SU-03T`（`2.0 mm` 双排、中心距 `13.00 mm`），板内铜线将 `SU-03T B7 (UART1_TX)` 直连至 `ESP8266 D3 (GPIO0)`
- **电源与保护**：`J1 (XH2.54-2P)` 输入经 `D1 (SS34)` 防反接 + `C1 (470 µF)` 储能与 `C2 (100 nF)` 去耦供电
- **扩展与音频**：`J2 (1×6P 2.0 mm)` 集中引出 `SPK+ / SPK- / MIC+ / MIC- / SU_B0 / SU_B1`

## 焊接必读注意事项

1. **`U3 / U4`（`SU-03T` 接口）务必焊排母，不要直接焊死模块**，否则后续无法拔下来接 `B6/B7` 烧录语音固件，也无法拔下来给 `ESP8266` 刷固件。
2. **`R1 (10 KΩ)`（`D8/GPIO15` 下拉电阻）必须焊接**，漏焊会导致 `NodeMCU` 上电无法从 Flash 启动。
3. **`U5`（OLED 接口）** 使用塑高 `8.5 mm` 的 `1×4P 2.54 mm` 弯排母朝板前缘（`+Y` 方向）焊出，以便与底壳 `box11` / 顶壳 `top_v10` 的狗脸视窗精准齐平。
4. 完整元器件清单见根目录 [BOM.md](../../BOM.md)，接线定义见 [docs/wiring_and_power.md](../../docs/wiring_and_power.md)。
