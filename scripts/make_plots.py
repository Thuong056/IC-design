import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

SCRATCH = r"C:\Users\Ngoc Thuong\.gemini\antigravity\brain\7ef4ae8d-14ed-4158-9548-ceb9d011fbe3\scratch"

def load_ocn_table(path):
    rows = []
    with open(path, "r", encoding="utf-8", errors="ignore") as f:
        for line in f:
            parts = line.strip().split()
            if len(parts) >= 3:
                try:
                    rows.append([float(p) for p in parts[:3]])
                except ValueError:
                    continue
    arr = np.array(rows)
    return arr[:, 0], arr[:, 1], arr[:, 2]

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 9.5,
    "axes.titlesize": 10.5,
    "axes.labelsize": 9.5,
    "legend.fontsize": 8.5,
})

# 1. Polished AC Bode Plot
fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(7.2, 5.2), sharex=True, dpi=240)
fig.patch.set_facecolor("white")

styles = {
    "NN": ("#1565C0", "-",  2.2, "NN (27°C): Gain = 59.62 dB, UGBW = 42.71 MHz, PM = 65.56°"),
    "SS": ("#C62828", "--", 1.7, "SS (27°C): Gain = 59.83 dB, UGBW = 33.14 MHz, PM = 65.20°"),
    "FF": ("#2E7D32", "-.", 1.7, "FF (27°C): Gain = 59.50 dB, UGBW = 52.45 MHz, PM = 64.31°"),
}

for crn in ["NN", "SS", "FF"]:
    freq, gain, phase = load_ocn_table(os.path.join(SCRATCH, f"ac_{crn}.txt"))
    c, ls, lw, lbl = styles[crn]
    ax1.semilogx(freq, gain, color=c, linestyle=ls, linewidth=lw, label=lbl)
    ax2.semilogx(freq, phase, color=c, linestyle=ls, linewidth=lw, label=crn)

ax1.axhline(0, color="#555555", linestyle=":", linewidth=1.0)
ax1.axvline(42.71e6, color="#1565C0", linestyle=":", linewidth=1.0, alpha=0.8)
ax1.scatter([42.71e6], [0.0], color="#1565C0", zorder=5, s=32)
ax1.annotate("UGBW = 42.71 MHz", xy=(42.71e6, 0.0), xytext=(2.2e8, 30),
             arrowprops=dict(arrowstyle="->", color="#1565C0", lw=1.1),
             fontsize=9, fontweight="bold", color="#1565C0",
             bbox=dict(boxstyle="round,pad=0.25", fc="#E3F2FD", ec="#1565C0", alpha=0.95))
ax1.set_ylabel("Độ lợi hở vòng |Av| (dB)")
ax1.set_title("Đáp ứng tần số AC Open-Loop (Bode Plot) — Góc NN / SS / FF ($V_{DD}=1.2\\,V,\\; C_L=2\\,pF$)")
ax1.set_ylim(-45, 72)
ax1.grid(True, which="both", linestyle=":", alpha=0.5)
ax1.legend(loc="lower left", framealpha=0.96)

ax2.axhline(-180, color="#555555", linestyle=":", linewidth=1.0)
ax2.axvline(42.71e6, color="#1565C0", linestyle=":", linewidth=1.0, alpha=0.8)
ax2.scatter([42.71e6], [-114.44], color="#1565C0", zorder=5, s=32)
ax2.annotate("PM = 65.56°", xy=(42.71e6, -114.44), xytext=(2.0e5, -162),
             arrowprops=dict(arrowstyle="->", color="#1565C0", lw=1.1),
             fontsize=9, fontweight="bold", color="#1565C0",
             bbox=dict(boxstyle="round,pad=0.25", fc="#E3F2FD", ec="#1565C0", alpha=0.95))
ax2.set_xlabel("Tần số (Hz)")
ax2.set_ylabel("Pha (độ)")
ax2.set_xlim(1, 1e10)
ax2.set_ylim(-210, 12)
ax2.grid(True, which="both", linestyle=":", alpha=0.5)

plt.tight_layout()
plt.savefig(os.path.join(SCRATCH, "plot_bode_ac.png"), dpi=240)
plt.close(fig)

# 2. Polished Transient Step Response Plot
t, vinp, vout = load_ocn_table(os.path.join(SCRATCH, "tran_nn.txt"))
t_us = t * 1e6
t_ns = t * 1e9

fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(7.2, 3.2), dpi=240)
fig.patch.set_facecolor("white")

ax1.plot(t_us, vinp, color="#546E7A", linestyle="--", linewidth=1.6, label="VINP (0.4 V ↔ 0.8 V)")
ax1.plot(t_us, vout, color="#1565C0", linewidth=2.0, label="VOUT (Unity-Gain)")
ax1.set_title("Đáp ứng quá độ toàn chu kỳ (0 – 2 µs)")
ax1.set_xlabel("Thời gian (µs)")
ax1.set_ylabel("Điện áp (V)")
ax1.set_ylim(0.32, 0.94)
ax1.grid(True, linestyle=":", alpha=0.6)
ax1.legend(loc="upper right", fontsize=8.5)

mask = (t_ns >= 190) & (t_ns <= 275)
ax2.plot(t_ns[mask], vinp[mask], color="#546E7A", linestyle="--", linewidth=1.6, label="VINP")
ax2.plot(t_ns[mask], vout[mask], color="#1565C0", linewidth=2.0, label="VOUT")
ax2.axhline(0.8, color="#2E7D32", linestyle=":", linewidth=1.0, alpha=0.8)
ax2.annotate("Overshoot 8.12%\n(Vmax = 0.8325 V)", xy=(218.5, 0.8325), xytext=(233, 0.855),
             arrowprops=dict(arrowstyle="->", color="#C62828", lw=1.1),
             fontsize=8.2, fontweight="bold", color="#C62828")
ax2.text(207, 0.50, "SR+ = 27.20 V/µs\nSR− = 33.25 V/µs",
         fontsize=8.3, bbox=dict(boxstyle="round,pad=0.3", fc="#E3F2FD", ec="#1565C0", alpha=0.95))
ax2.set_title("Phóng to sườn lên (190 – 275 ns)")
ax2.set_xlabel("Thời gian (ns)")
ax2.set_ylabel("Điện áp (V)")
ax2.set_ylim(0.35, 0.95)
ax2.grid(True, linestyle=":", alpha=0.6)

plt.tight_layout()
plt.savefig(os.path.join(SCRATCH, "plot_tran_step.png"), dpi=240)
plt.close(fig)
print("POLISHED_PLOTS_OK")
