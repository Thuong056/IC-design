# 02 — Low-Dropout Regulator (LDO 0.9 V / 10 mA, CMOS 90nm `gpdk090`)

Thiết kế mạch ổn áp tuyến tính sụt áp thấp (`OpAmp_90nm/ldo_90nm`) trên công nghệ CMOS 90nm (`gpdk090`), tái sử dụng trực tiếp khối `OpAmp_90nm/opamp_2stage` làm tầng khuếch đại sai số (Error Amplifier) kết hợp transistor công suất PMOS 40 ngón (`MPASS`, `320 µm / 200 nm`) và cầu phân áp đối xứng 3 điện trở đơn vị `resnsppoly` (`10 kΩ × 3`).

## Kết quả chính (`NN`, `27°C`, `VIN = 1.2 V`, `VREF = 0.6 V`, `CL = 1 µF`, `RESR = 1.0 Ω`)
- **Độ chính xác & Dropout:** `VOUT = 0.90006 V` (@ 10 mA), `VDO (-1%) = 79.7 mV` (`SS`: `123.3 mV`, `FF`: `57.0 mV`).
- **Dòng tĩnh & Hiệu suất:** `IQ = 183.76 µA` (0 mA) đến `193.03 µA` (10 mA) → Hiệu suất dòng `ηI = 98.11%`, hiệu suất công suất `ηP = 73.58%`.
- **Line & Load Regulation:** Line Reg `2.02 mV/V` (`1.10–1.32 V`), Load Reg `0.0568 mV/mA` (`0.1–10 mA`, `ΔV = 0.562 mV`).
- **Độ ổn định vòng kín (Spectre `stb` via `iprobe`):** DC Loop Gain `74.45 dB`, UGBW `1.653 MHz`, Phase Margin `85.07°` (@ 10 mA) và `67.73°–86.96°` trên toàn dải tải `0–10 mA`.
- **Quá độ tải & nguồn:** Load Transient (`0.1 ↔ 10 mA`, `100 ns`, 5 góc) `-8.90 mV / +6.13 mV` (NN); Line Transient (`1.10 ↔ 1.32 V`, `1 µs`) `+1.13 mV / -1.41 mV`.
- **PSRR & Output Noise:** PSRR `54.66 dB` (@ 1 kHz) / `48.13 dB` (@ 100 kHz); Output Noise `51.49 µVrms` (`10 Hz – 10 MHz`).
- **Ma trận PVT 13 góc (`10 mA`):** `VOUT ∈ [0.89900, 0.90047] V`, `IQ < 200 µA`, `PM ∈ [76.33°, 86.87°]`.
- **Layout XL phân cấp & Assura:** `128.0 × 70.0 µm` (`0.00896 mm²`, mảng via `2×2` cho dây nguồn công suất), **DRC 0 lỗi** (6.800 luật), **LVS Match 100%** ở cả 2 cấp (`opamp_2stage` và `ldo_90nm`).

## Tệp chính
- Báo cáo kỹ thuật: [Bao_Cao_LDO_90nm.docx](./Bao_Cao_LDO_90nm.docx)
- Dữ liệu Spectre & Assura: [`data/`](./data/) · Ảnh & Đồ thị: [`figures/`](./figures/) · Scripts: [`scripts/`](./scripts/)
