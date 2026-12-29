# IC-design — Analog & Mixed-Signal CMOS 90nm Projects (`gpdk090`)

Kho lưu trữ tổng hợp các dự án thiết kế vi mạch tương tự (Analog IC Design) thực hiện trọn chu trình trên **Cadence Virtuoso IC6.1.5**, **Spectre (MMSIM 12.1)** và **Assura 4.1 (DRC / LVS)** với PDK **CMOS 90nm (`gpdk090_v4.6`)**.

---

## Cấu trúc kho dự án

```text
IC-design/
├── 01_Two_Stage_OpAmp/                         # Dự án 1: Khuếch đại thuật toán 2 tầng bù Miller (1.2 V)
│   ├── README.md
│   ├── Bao_Cao_Two_Stage_OpAmp_90nm.docx       # Báo cáo kỹ thuật hoàn chỉnh (20 trang A4)
│   ├── data/                                   # 20 tệp dữ liệu mô phỏng Spectre gốc
│   ├── figures/                                # 15 ảnh chụp Virtuoso & biểu đồ 300 DPI
│   └── scripts/                                # SKILL, OCEAN, Assura & Python tái lập thiết kế
│
├── 02_LDO_Regulator/                           # Dự án 2: Mạch ổn áp LDO 0.9 V / 10 mA (tái sử dụng opamp_2stage)
│   ├── README.md
│   ├── Bao_Cao_LDO_90nm.docx                   # Báo cáo kỹ thuật hoàn chỉnh (20 trang A4)
│   ├── data/                                   # 26 tệp dữ liệu Spectre, log PVT 13 góc & Assura DRC/LVS
│   ├── figures/                                # 13 ảnh chụp Virtuoso & biểu đồ 300 DPI
│   └── scripts/                                # SKILL, OCEAN, Assura & Python tái lập thiết kế
│
├── docs/                                       # Tài liệu hướng dẫn Cadence Virtuoso dùng chung
│   ├── Hướng dẫn sử dụng phần mềm Cadence Virtuoso.docx
│   └── Quy_Trinh_Thiet_Ke_OpAmp_Cadence_Virtuoso.docx   # Quy trình thiết kế từng bước (21 trang A4)
│
├── PROJECT_CONTEXT.md                          # Thông tin môi trường Cadence Virtuoso 90nm
└── README.md
```

---

## Tổng quan 2 dự án đã hoàn thiện

| Hạng mục | [01 — Two-Stage Miller Op-Amp](./01_Two_Stage_OpAmp/) | [02 — Low-Dropout Regulator (LDO)](./02_LDO_Regulator/) |
| :--- | :--- | :--- |
| **Cell trong Cadence (`OpAmp_90nm`)** | `opamp_2stage` (+ 6 testbench) | `ldo_90nm` (tái sử dụng phân cấp `opamp_2stage` + 5 testbench) |
| **Nguồn & Công nghệ** | `VDD = 1.2 V`, `IBIAS = 20 µA`, `gpdk090` | `VIN = 1.10–1.32 V` (1.2 V), `VREF = 0.6 V`, `VOUT = 0.9 V`, `gpdk090` |
| **Thông số cốt lõi (`NN, 27°C`)** | Gain `59.62 dB`, UGBW `42.71 MHz`, PM `65.56°`, Power `196.25 µW` | `VOUT = 0.90006 V`, `VDO = 79.7 mV` (@10 mA), `IQ = 183.8–193.0 µA` (`ηI = 98.11%`) |
| **Ổn định & Quá độ** | `SR+ = 27.2 V/µs`, `SR- = 33.3 V/µs`, `OS = 8.12%`, 13 góc PVT đạt | `STB PM = 67.7°–87.0°` (0–10 mA), Load Tran `-8.90/+6.13 mV`, 13 góc PVT `PM ≥ 76.3°` |
| **PSRR / CMRR / Noise** | CMRR `66.18 dB`, PSRR+ `83.34 dB`, Noise `51.92 µVrms` | PSRR `54.66 dB` (@1 kHz) / `48.13 dB` (@100 kHz), Noise `51.49 µVrms` |
| **Layout XL & Assura** | `92.0 × 62.5 µm` · **DRC 0 lỗi** · **LVS Match 100%** | `128.0 × 70.0 µm` (phân cấp) · **DRC 0 lỗi** · **LVS Match 100%** |
| **Báo cáo kỹ thuật** | [Bao_Cao_Two_Stage_OpAmp_90nm.docx](./01_Two_Stage_OpAmp/Bao_Cao_Two_Stage_OpAmp_90nm.docx) | [Bao_Cao_LDO_90nm.docx](./02_LDO_Regulator/Bao_Cao_LDO_90nm.docx) |

---

## Tài liệu hướng dẫn kèm theo
- [Quy_Trinh_Thiet_Ke_OpAmp_Cadence_Virtuoso.docx](./docs/Quy_Trinh_Thiet_Ke_OpAmp_Cadence_Virtuoso.docx) — Tài liệu hướng dẫn thực hành từng bước trên Cadence Virtuoso từ lúc mở phần mềm đến Schematic, Symbol, ADE L/Spectre, Layout XL và Assura DRC/LVS.
- [Hướng dẫn sử dụng phần mềm Cadence Virtuoso.docx](./docs/H%C6%B0%E1%BB%9Bng%20d%E1%BA%ABn%20s%E1%BB%AD%20d%E1%BB%A5ng%20ph%E1%BA%A7n%20m%E1%BB%81m%20Cadence%20Virtuoso.docx) — Tài liệu tham khảo giao diện Cadence cơ bản.
