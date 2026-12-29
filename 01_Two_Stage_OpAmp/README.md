# 01 — Two-Stage Miller Op-Amp (CMOS 90nm `gpdk090`)

Thiết kế đầy đủ bộ khuếch đại thuật toán 2 tầng bù Miller (`OpAmp_90nm/opamp_2stage`) trên công nghệ CMOS 90nm (`gpdk090`, `VDD = 1.2 V`, `IBIAS = 20 µA`, `CL = 2 pF`, `L = 400 nm`).

## Kết quả chính (`NN`, `27°C`, `VDD = 1.2 V`)
- **DC Operating Point:** 8/8 MOSFET trong vùng bão hòa (`region = 2`), `VOUT = 0.6000 V`, `IDD = 163.54 µA` (`P = 196.25 µW`), offset hệ thống `-9.2 µV`.
- **AC Open-Loop & Pole-Zero:** DC Gain `59.62 dB`, UGBW `42.71 MHz`, Phase Margin `65.56°`, Gain Margin `-43.24 dB` (`fp1 = -49.74 kHz`, `fp2 = -83.39 MHz`, `fz = -482.94 MHz` LHP).
- **Transient Unity-Gain (`0.4 ↔ 0.8 V`):** `SR+ = 27.20 V/µs`, `SR- = 33.25 V/µs`, Overshoot `8.12%`, `ts1% = 26.6 ns`.
- **ICMR / Output Swing / CMRR / PSRR / Noise:** ICMR bão hòa `[0.16, 0.75] V`, Swing (-6 dB) `[0.213, 1.008] V`, CMRR `66.18 dB`, PSRR+ `83.34 dB`, PSRR− `64.12 dB`, Noise tích phân `[10 Hz–10 MHz] = 51.92 µVrms`.
- **PVT 13 góc:** Gain `59.11–59.86 dB`, UGBW `28.60–63.82 MHz`, PM `56.24°–72.75°`.
- **Layout XL & Assura:** `92.0 × 62.5 µm`, **DRC 0 lỗi** (6.800 luật), **LVS Match 100%**.

## Tệp chính
- Báo cáo kỹ thuật: [Bao_Cao_Two_Stage_OpAmp_90nm.docx](./Bao_Cao_Two_Stage_OpAmp_90nm.docx)
- Dữ liệu Spectre: [`data/`](./data/) · Ảnh & Đồ thị: [`figures/`](./figures/) · Scripts: [`scripts/`](./scripts/)
