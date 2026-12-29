# Two-Stage Miller Op-Amp (Cadence Virtuoso 90nm) — Project Context & Handoff

Tài liệu này nén toàn bộ trạng thái dự án từ hội thoại trước để tiếp tục làm việc liền mạch trong workspace `C:\Documents\Antigravity\Two_Stage_OpAmp`.

---

## 1. Môi trường VMware & Cadence Virtuoso
- **VMware Workstation**: `C:\Program Files (x86)\VMware\VMware Workstation\vmware.exe` (CLI: `vmrun.exe`)
- **File máy ảo**: `C:\Software\Cadence_90nm\Cadence\Cadence.vmx` (CentOS 6, 32-bit Virtuoso IC6.1.5.500.15, MMSIM121 Spectre, Assura 4.1)
- **Tài khoản Guest OS (`vmrun`)**: user `buet` (đăng nhập cục bộ trên máy ảo lab)
- **Thư mục làm việc Cadence trong VM**: `/home/buet/Desktop/AT` (`cds.lib`)
- **PDK**: `/home/buet/cadence/gpdk090_v4.6` (`gpdk090`, models: `models/spectre/gpdk090.scs` với các corner `NN`, `SS`, `FF`; Assura rules: `assura/`)
- **Thư mục script backup trong VM**: `/home/buet/Desktop/AT/OpAmp_90nm_scripts/`
- **Python 3 trên Windows host**: `C:\Users\Ngoc Thuong\AppData\Local\Python\bin\python.exe` (đã cài `python-docx`, `matplotlib`, `pillow`).

### Lưu ý kỹ thuật khi tự động hóa VM/Cadence
1. Luôn đẩy file `.sh` bằng `vmrun copyFileFromHostToGuest` thay vì chuỗi bash inline trong PowerShell 5.1.
2. Mở GUI Virtuoso trên màn hình VM qua `vmrun`: thiết lập `export DISPLAY=:0.0` và `export XAUTHORITY=$(ls -t /var/run/gdm/auth-for-buet-*/database 2>/dev/null | head -n 1)`.
3. Chụp màn hình VM dùng `vmrun captureScreen <vmx> <host.png>`. Không dùng `sh("sleep ...")` trong SKILL (sẽ treo Qt/X11 tạo ảnh đen); dùng `hiRegTimer(...)` và `w->stopLevel = 32` cho layout.
4. Khi sửa thông số `gpdk090` bằng SKILL, ghi trực tiếp `l`, `fw`, `fingers`, `w`, `m`, `ad`, `as`, `pd`, `ps`, `editAreaPerim` qua `dbReplaceProp` (tránh `gpdk090_mosCB` / `cdfUpdateInstParam` gây reset kích thước).
5. Đóng GUI trước khi chạy `virtuoso -nograph` để tránh xung đột `.cdslck`.

---

## 2. Cấu trúc thiết kế trong Cadence (`/home/buet/Desktop/AT/OpAmp_90nm`)
- `opamp_2stage` (`schematic`, `symbol`, `layout`) — dây nối trực giao chuẩn, 0 lỗi `schCheck`.
- `opamp_2stage_tb` (`schematic`) — Testbench AC/DC vòng hở (`VDD=1.2V`, `IBIAS=20uA`, `VINP=0.6V DC / 1V AC`, `L0=1G`, `C0=1G`, `CL=2pF`).
- `opamp_2stage_tran_tb` (`schematic`) — Testbench Transient Unity-Gain Buffer (`VOUT` nối `VINN`, `V0=1.2V` không có `acm`, `V1=vpulse 0.4V<->0.8V, td=200n, tr=tf=1n, pw=1u, per=2u`, `CL=2pF`).

### Kích thước linh kiện đã chốt (`L = 400 nm`, `editAreaPerim = t`)
| Linh kiện | Model (`gpdk090`) | Vai trò | W / fw / fingers | ad = as / pd = ps |
|---|---|---|---|---|
| `M8` | `pmos1v` | Diode gương dòng bias | `4u` / `2u` / `2` | `560f` / `4.56u` |
| `M5` | `pmos1v` | Nguồn dòng đuôi tầng 1 | `8u` / `2u` / `4` | `560f` / `4.56u` |
| `M1, M2` | `pmos1v` | Cặp vi sai ngõ vào | `12u` / `2u` / `6` | `560f` / `4.56u` |
| `M3, M4` | `nmos1v` | Tải chủ động gương dòng | `2u` / `1u` / `2` | `280f` / `2.56u` |
| `M7` | `pmos1v` | Tải dòng tầng 2 | `20u` / `2u` / `10` | `560f` / `4.56u` |
| `M6` | `nmos1v` | Khuếch đại CS tầng 2 | `10u` / `1u` / `10` | `280f` / `2.56u` |
| `Cc` | `mimcap` | Tụ bù Miller | `w=31.6u, l=31.6u` (`~1.01 pF`) | — |
| `Rz` | `resnsnpoly` | Điện trở khử điểm không | `segW=1.5u, segL=18u` (`1.2 kΩ`, bulk `B` nối `VSS`) | — |

---

## 3. Kết quả mô phỏng Spectre & Kiểm tra vật lý Assura (Đã xác minh)
- **DC Operating Point (`NN`, `27°C`, `VDD = 1.2 V`, `CL = 2 pF`)**:
  - Toàn bộ 8/8 MOSFET hoạt động trong vùng bão hòa (`region = 2`).
  - Điện áp nút: `VOUT = 0.6000 V`, `N1 = 0.3586 V`, `N2 = 0.3583 V`, `VTAIL = 0.9100 V`, `IBIAS = 0.8400 V`.
  - Dòng tiêu thụ tổng: `IDD = 163.54 µA` → Công suất tĩnh `P = 196.25 µW`.
- **AC Open-Loop (3 Corners)**:
  - **NN**: DC Gain = `59.62 dB`, UGBW = `42.71 MHz`, Phase Margin = `65.56°`, Gain Margin = `-43.24 dB`.
  - **SS**: DC Gain = `59.83 dB`, UGBW = `33.14 MHz`, Phase Margin = `65.20°`, Gain Margin = `-42.06 dB`.
  - **FF**: DC Gain = `59.50 dB`, UGBW = `52.45 MHz`, Phase Margin = `64.31°`, Gain Margin = `-42.30 dB`.
- **Transient Unity-Gain Step (`0.4 V ↔ 0.8 V`, `NN`)**:
  - Mức ổn định: `0.4001 V` / `0.8001 V` (biên độ đỉnh `0.3951 V – 0.8325 V`), Overshoot = `8.12%`.
  - Slew Rate: `SR+ = 27.20 V/µs`, `SR- = 33.25 V/µs`.
- **Layout & Assura Verification**:
  - Định tuyến 3 lớp kim loại (`Metal1`–`Metal3`), `Nwell` chung có 5 tap `M1_NWELL` lên `VDD`, 4 tap `M1_PSUB` xuống `VSS`, `prBoundary` gọn `92.0 × 62.5 µm`.
  - **Assura DRC**: **0 lỗi** (`opamp_drc.err = 0 bytes`, 6.800 luật kiểm tra).
  - **Assura LVS**: **Match 100%** (0 Net / 0 Device / 0 Pin / 0 Parameter mismatches).

---

## 4. Cấu trúc thư mục dự án trên Windows (`C:\Documents\Antigravity\Two_Stage_OpAmp`)
- `Bao_Cao_Two_Stage_OpAmp_90nm.docx` — Báo cáo Word hoàn chỉnh (4 trang A4, kèm ảnh chụp Virtuoso và đồ thị).
- `PROJECT_CONTEXT.md` — Tài liệu tóm tắt ngữ cảnh dự án này.
- `scripts/` — Bộ script SKILL, OCEAN, Assura và Python tái lập toàn bộ thiết kế & báo cáo.
- `data/` — Dữ liệu xuất từ Spectre (`ac_NN.txt`, `ac_SS.txt`, `ac_FF.txt`, `tran_nn.txt`).
- `figures/` — 5 ảnh chụp Virtuoso (`shot_*.png`) và 2 đồ thị chất lượng cao (`plot_bode_ac.png`, `plot_tran_step.png`).

---

## 5. Hướng phát triển tiếp theo (Gợi ý cho hội thoại mới)
1. **Post-Layout Simulation (RCX / QRC)**: Trích xuất ký sinh `av_extracted` bằng Assura QRC và so sánh AC/Transient sau layout với trước layout.
2. **Đo bổ sung thông số tương tự**: CMRR, PSRR+, PSRR−, ICMR, Output Swing, Input-Referred Noise, và quét nhiệt độ (`-40°C / 27°C / 85°C`) hoặc Monte Carlo.
3. **Nâng cấp Layout**: Bố trí đối xứng common-centroid + dummy fingers cho cặp vi sai `M1/M2` và gương dòng `M3/M4`, mở rộng thanh nguồn `VDD/VSS`.
