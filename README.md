# Two-Stage Miller Op-Amp (CMOS 90nm — Cadence Virtuoso)

Thiết kế, tính toán sizing, mô phỏng kiểm chứng toàn diện (Spectre) và layout kiểm chứng vật lý (Assura DRC/LVS) cho mạch khuếch đại thuật toán hai tầng bù tần số Miller (**Two-Stage Miller Op-Amp**) trên công nghệ **gpdk090 (CMOS 90nm)**.

## Thông số kỹ thuật chính (`VDD = 1.2 V`, `IBIAS = 20 µA`, `CL = 2 pF`, `L = 400 nm`)

| Thông số | Kết quả (NN, 27°C) | Dải biến thiên PVT (13 góc) |
|---|---|---|
| **Open-Loop DC Gain ($A_{v0}$)** | `59.62 dB` | `59.11 – 59.86 dB` |
| **Unity-Gain Bandwidth (UGBW)** | `42.71 MHz` | `28.60 – 63.82 MHz` |
| **Phase Margin (PM)** | `65.56°` | `56.24° – 72.75°` |
| **Gain Margin (GM)** | `-43.24 dB` | `-28.04` đến `-43.95 dB` |
| **Poles / Zero (Open-Loop PZ)** | $f_{p1}=-49.7\text{ kHz}$, $f_{p2}=-83.4\text{ MHz}$, $f_z=-482.9\text{ MHz}$ | LHP Zero ($R_z = 1.2\text{ k}\Omega$) |
| **Công suất tĩnh (Power)** | `196.25 µW` (`163.54 µA`) | `171.6 – 222.3 µW` |
| **Systematic Offset ($V_{OS}$)** | `-9.2 µV` | $(W/L)_6/(W/L)_4 = 2(W/L)_7/(W/L)_5 = 5$ |
| **ICMR (8/8 MOS Saturation)** | `0.16 – 0.75 V` | Unity-gain tracking ($\ge 0.99$): `0.185 – 1.185 V` |
| **Output Swing** | `0.213 – 1.008 V` (`-6 dB`) | `0.187 – 1.031 V` ($A_v \ge 50\text{ dB}$) |
| **CMRR (DC / 1 MHz / 10 MHz)** | `66.18 / 66.14 / 62.98 dB` | `61.42 – 67.33 dB` (DC) |
| **PSRR+ / PSRR− (DC)** | `83.34 dB` / `64.12 dB` | — |
| **Input-Referred Noise** | `159.9 nV/√Hz` (@ 1 kHz), `16.0 nV/√Hz` (@ 1 MHz) | `51.92 µVrms` (`10 Hz – 10 MHz`), $f_c \approx 91\text{ kHz}$ |
| **Slew Rate ($SR^+$ / $SR^-$)** | `27.20 / 33.25 V/µs` | `24.5–29.7` / `28.6–38.3 V/µs` |
| **Settling Time (1% / 0.1% rise)** | `26.6 ns` / `37.4 ns` | Overshoot: `8.12%` (NN), `5.0% – 12.0%` |
| **Layout & Assura DRC / LVS** | `92.0 × 62.5 µm` | **DRC: 0 lỗi** / **LVS: Match 100%** |

## Cấu trúc thư mục

- `Bao_Cao_Two_Stage_OpAmp_90nm.docx` — Báo cáo thiết kế hoàn chỉnh (14 trang A4: kiến trúc, schematic, layout DRC/LVS, phân tích sizing chi tiết, và kiểm chứng 4 testbench nâng cao).
- `scripts/` — Bộ script SKILL (`.il`), OCEAN (`.ocn`), Assura (`.sh`) và Python (`.py`) để tái lập toàn bộ schematic, testbench, mô phỏng Spectre, đồ thị và báo cáo Word.
- `data/` — Dữ liệu sóng xuất trực tiếp từ Cadence Spectre (`ocnPrint`) cho AC, Transient, ICMR, Output Swing, CMRR, PSRR+/PSRR−, Noise và quét tụ tải $C_L$.
- `figures/` — Ảnh chụp Virtuoso Schematic/Symbol/Layout/Testbench và các đồ thị phân tích chất lượng cao.
