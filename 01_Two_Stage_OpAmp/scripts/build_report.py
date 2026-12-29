import os
from PIL import Image
from docx import Document
from docx.shared import Inches, Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import nsdecls, qn

SCRATCH = r"C:\Users\Ngoc Thuong\.gemini\antigravity\brain\7ef4ae8d-14ed-4158-9548-ceb9d011fbe3\scratch"
OUT_DIR = r"C:\Users\Ngoc Thuong\Documents\Antigravity"
os.makedirs(OUT_DIR, exist_ok=True)
OUT_DOCX = os.path.join(OUT_DIR, "Bao_Cao_Two_Stage_OpAmp_90nm.docx")

# ------------------------------------------------------------------
# 1. Crop Virtuoso screenshots cleanly around the circuit canvas
#    (removes OS taskbar & excessive empty black area so details are sharp!)
# ------------------------------------------------------------------
def crop_img(src, dst, box_frac):
    im = Image.open(src)
    w, h = im.size
    l, t, r, b = box_frac
    cropped = im.crop((int(w * l), int(h * t), int(w * r), int(h * b)))
    cropped.save(dst, "PNG")
    return dst

img_sch     = crop_img(os.path.join(SCRATCH, "shot_sch.png"),     os.path.join(SCRATCH, "crop_sch.png"),     (0.115, 0.165, 0.96, 0.94))
img_sym     = crop_img(os.path.join(SCRATCH, "shot_sym.png"),     os.path.join(SCRATCH, "crop_sym.png"),     (0.14,  0.20,  0.52, 0.72))
img_tb      = crop_img(os.path.join(SCRATCH, "shot_tb.png"),      os.path.join(SCRATCH, "crop_tb.png"),      (0.15,  0.19,  0.52, 0.68))
img_tran_tb = crop_img(os.path.join(SCRATCH, "shot_tran_tb.png"), os.path.join(SCRATCH, "crop_tran_tb.png"), (0.22,  0.17,  0.86, 0.94))
img_lay     = crop_img(os.path.join(SCRATCH, "shot_lay.png"),     os.path.join(SCRATCH, "crop_lay.png"),     (0.11,  0.19,  0.54, 0.70))
img_bode    = os.path.join(SCRATCH, "plot_bode_ac.png")
img_tran    = os.path.join(SCRATCH, "plot_tran_step.png")

# ------------------------------------------------------------------
# 2. Helper functions for clean Word formatting
# ------------------------------------------------------------------
NAVY   = RGBColor(0x1B, 0x36, 0x5D)
ACCENT = RGBColor(0x15, 0x65, 0xC0)
GRAY   = RGBColor(0x55, 0x55, 0x55)
DARK   = RGBColor(0x22, 0x22, 0x22)

def set_cell_shading(cell, fill_hex):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)

def set_table_borders(table, color="D0D7DE"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(f'''
        <w:tblBorders {nsdecls("w")}>
            <w:top w:val="single" w:sz="6" w:space="0" w:color="1B365D"/>
            <w:bottom w:val="single" w:sz="6" w:space="0" w:color="1B365D"/>
            <w:insideH w:val="single" w:sz="4" w:space="0" w:color="{color}"/>
            <w:left w:val="none"/>
            <w:right w:val="none"/>
            <w:insideV w:val="none"/>
        </w:tblBorders>
    ''')
    tblPr.append(borders)

def add_heading_1(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    pPr = p._p.get_or_add_pPr()
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="6" w:space="3" w:color="1565C0"/></w:pBdr>')
    pPr.append(pBdr)
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(13)
    r.font.bold = True
    r.font.color.rgb = NAVY
    return p

def add_heading_2(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.color.rgb = ACCENT
    return p

def add_body(doc, text, bold_prefix=None, space_after=4):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.15
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.font.name = "Calibri"
        rb.font.size = Pt(10.5)
        rb.font.bold = True
        rb.font.color.rgb = DARK
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(10.5)
    r.font.color.rgb = DARK
    return p

def add_bullet(doc, bold_prefix, text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.12
    rb = p.add_run(bold_prefix)
    rb.font.name = "Calibri"
    rb.font.size = Pt(10)
    rb.font.bold = True
    rb.font.color.rgb = DARK
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(10)
    r.font.color.rgb = DARK
    return p

def add_figure(doc, img_path, caption, width_in=5.9):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(img_path, width=Inches(width_in))

    pc = doc.add_paragraph()
    pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pc.paragraph_format.space_before = Pt(0)
    pc.paragraph_format.space_after = Pt(6)
    rc = pc.add_run(caption)
    rc.font.name = "Calibri"
    rc.font.size = Pt(9.5)
    rc.font.italic = True
    rc.font.color.rgb = GRAY

def add_styled_table(doc, headers, rows, col_widths=None, align_center_from=1):
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(tbl)
    # Repeat header row & prevent row split across pages
    trPr = tbl.rows[0]._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
    # Header
    hdr_cells = tbl.rows[0].cells
    for i, h in enumerate(headers):
        set_cell_shading(hdr_cells[i], "1B365D")
        hdr_cells[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if i >= align_center_from else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(h)
        r.font.name = "Calibri"
        r.font.size = Pt(9.5)
        r.font.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    # Rows
    for r_idx, row in enumerate(rows):
        cells = tbl.rows[r_idx + 1].cells
        tbl.rows[r_idx + 1]._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        bg = "F4F7FA" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row):
            set_cell_shading(cells[c_idx], bg)
            cells[c_idx].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cells[c_idx].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx >= align_center_from else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(str(val))
            r.font.name = "Calibri"
            r.font.size = Pt(9.2)
            r.font.color.rgb = DARK
            if c_idx == 0:
                r.font.bold = True
    if col_widths:
        for row in tbl.rows:
            for i, w in enumerate(col_widths):
                row.cells[i].width = Inches(w)
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)
    return tbl

def add_page_number(run):
    fldChar1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls('w'))
    instrText = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls('w'))
    fldChar2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls('w'))
    fldChar3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls('w'))
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)

# ------------------------------------------------------------------
# 3. Assemble the concise technical report
# ------------------------------------------------------------------
doc = Document()

# Page margins (clean A4)
for sec in doc.sections:
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(1.4)
    sec.bottom_margin = Cm(1.4)
    sec.left_margin = Cm(1.8)
    sec.right_margin = Cm(1.8)
    # Header
    hdr = sec.header.paragraphs[0]
    hdr.alignment = WD_ALIGN_PARAGRAPH.RIGHT
    rh = hdr.add_run("Báo cáo Thiết kế Two-Stage Miller Op-Amp — Cadence Virtuoso (gpdk090 90nm)")
    rh.font.name = "Calibri"
    rh.font.size = Pt(8.5)
    rh.font.color.rgb = GRAY
    # Footer with page number
    ftr = sec.footer.paragraphs[0]
    ftr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    rf1 = ftr.add_run("Trang ")
    rf1.font.name = "Calibri"
    rf1.font.size = Pt(8.5)
    rf1.font.color.rgb = GRAY
    rf_num = ftr.add_run()
    rf_num.font.name = "Calibri"
    rf_num.font.size = Pt(8.5)
    rf_num.font.color.rgb = GRAY
    add_page_number(rf_num)

# Title Banner
pt = doc.add_paragraph()
pt.alignment = WD_ALIGN_PARAGRAPH.CENTER
pt.paragraph_format.space_before = Pt(2)
pt.paragraph_format.space_after = Pt(2)
rt = pt.add_run("BÁO CÁO THIẾT KẾ MẠCH KHUẾCH ĐẠI THUẬT TOÁN HAI TẦNG\n(TWO-STAGE MILLER OP-AMP)")
rt.font.name = "Calibri"
rt.font.size = Pt(16)
rt.font.bold = True
rt.font.color.rgb = NAVY

psub = doc.add_paragraph()
psub.alignment = WD_ALIGN_PARAGRAPH.CENTER
psub.paragraph_format.space_before = Pt(0)
psub.paragraph_format.space_after = Pt(10)
rsub = psub.add_run("Công nghệ: CMOS 90nm (gpdk090_v4.6)  |  Công cụ: Cadence Virtuoso IC615, Spectre, Assura\nThư viện thiết kế: OpAmp_90nm  |  Cell chính: opamp_2stage")
rsub.font.name = "Calibri"
rsub.font.size = Pt(10)
rsub.font.color.rgb = GRAY

# Summary KPI Banner Table
add_styled_table(
    doc,
    ["DC Gain (NN)", "UGBW (NN)", "Phase Margin", "Gain Margin", "Công suất (1.2 V)", "DRC / LVS"],
    [["59.62 dB", "42.71 MHz", "65.56°", "-43.24 dB", "196.25 µW", "0 lỗi / Match"]],
    col_widths=[1.1, 1.1, 1.1, 1.1, 1.2, 1.1],
    align_center_from=0
)

# ---------------- SECTION 1 ----------------
add_heading_1(doc, "1. Tổng quan kiến trúc & Thông số linh kiện")
add_body(
    doc,
    "Mạch khuếch đại thuật toán hai tầng bù tần số Miller (Two-Stage Miller Op-Amp) được thiết kế trên công nghệ gpdk090 (90nm) "
    "với nguồn cấp VDD = 1.2 V, VSS = 0 V, dòng phân cực ngoài IBIAS = 20 µA và tụ tải CL = 2 pF. "
    "Cấu trúc gồm: nhánh gương dòng phân cực (M8–M5–M7), tầng vi sai đầu vào PMOS với tải gương dòng NMOS (M1–M4), "
    "tầng khuếch đại thứ hai mắc nguồn chung (M6–M7), cùng nhánh bù Miller kết hợp điện trở triệt điểm không RHP (Cc = 1 pF, Rz = 1.2 kΩ). "
    "Toàn bộ MOSFET sử dụng chiều dài kênh L = 400 nm để tăng trở kháng ra ro và cải thiện độ lợi DC."
)

add_styled_table(
    doc,
    ["Linh kiện", "Loại (gpdk090)", "Chức năng", "W / L (Fingers)", "Thông số ký sinh / Giá trị"],
    [
        ["M8", "pmos1v", "Bias diode",       "4 µm / 400 nm (2×2 µm)",   "ad=as=560 f, pd=ps=4.56 µ"],
        ["M5", "pmos1v", "Nguồn dòng đuôi",  "8 µm / 400 nm (4×2 µm)",   "ad=as=560 f, pd=ps=4.56 µ"],
        ["M1, M2", "pmos1v", "Cặp vi sai vào", "12 µm / 400 nm (6×2 µm)", "ad=as=560 f, pd=ps=4.56 µ"],
        ["M3, M4", "nmos1v", "Gương dòng tải", "2 µm / 400 nm (2×1 µm)",  "ad=as=280 f, pd=ps=2.56 µ"],
        ["M7", "pmos1v", "Tải tầng 2",       "20 µm / 400 nm (10×2 µm)", "ad=as=560 f, pd=ps=4.56 µ"],
        ["M6", "nmos1v", "Khuếch đại CS tầng 2", "10 µm / 400 nm (10×1 µm)", "ad=as=280 f, pd=ps=2.56 µ"],
        ["Cc", "mimcap", "Tụ bù Miller",     "31.6 µm × 31.6 µm",        "C ≈ 1.0 pF"],
        ["Rz", "resnsnpoly", "Điện trở triệt Zero", "segW=1.5 µm, segL=18 µm", "R = 1.2 kΩ (B → VSS)"],
    ],
    col_widths=[0.8, 1.05, 1.45, 1.7, 1.7],
    align_center_from=1
)

def add_two_figures_side_by_side(doc, img1, cap1, w1, img2, cap2, w2):
    tbl = doc.add_table(rows=2, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    # Borderless
    tblPr = tbl._tbl.tblPr
    tblPr.append(parse_xml(f'''
        <w:tblBorders {nsdecls("w")}>
            <w:top w:val="none"/><w:bottom w:val="none"/>
            <w:left w:val="none"/><w:right w:val="none"/>
            <w:insideH w:val="none"/><w:insideV w:val="none"/>
        </w:tblBorders>
    '''))
    for row in tbl.rows:
        row._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
    c00, c01 = tbl.rows[0].cells
    c10, c11 = tbl.rows[1].cells
    for c, img, w in [(c00, img1, w1), (c01, img2, w2)]:
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        p.add_run().add_picture(img, width=Inches(w))
    for c, cap in [(c10, cap1), (c11, cap2)]:
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(4)
        r = p.add_run(cap)
        r.font.name = "Calibri"
        r.font.size = Pt(9.0)
        r.font.italic = True
        r.font.color.rgb = GRAY

# ---------------- SECTION 2 ----------------
doc.add_page_break()
add_heading_1(doc, "2. Thiết kế Schematic & Symbol")
add_body(
    doc,
    "Sơ đồ nguyên lý opamp_2stage được vẽ bằng đường dây nối trực tiếp rõ ràng (không lỗi schCheck), "
    "tích hợp đủ 6 chân vào/ra: VINP, VINN, IBIAS, VOUT, VDD và VSS. Các thông số tiếp giáp (ad, as, pd, ps) "
    "được khai báo đồng bộ với hình học Oxide thực tế của gpdk090."
)
add_two_figures_side_by_side(
    doc,
    img_sch, "Hình 1: Schematic mạch opamp_2stage", 4.15,
    img_sym, "Hình 2: Symbol chuẩn 6 chân", 2.15
)

# ---------------- SECTION 3 ----------------
add_heading_1(doc, "3. Thiết kế Testbench mô phỏng")
add_bullet(doc, "opamp_2stage_tb (AC & DC Open-Loop): ", "Sử dụng vòng hồi tiếp DC qua cuộn cảm lý tưởng L0 = 1 GH (ngắn mạch ở DC để tự động thiết lập điểm làm việc cân bằng, hở mạch ở AC) và tụ thoát C0 = 1 GF, nguồn kích AC = 1 V tại VINP (Vcm = 0.6 V), tải CL = 2 pF.")
add_bullet(doc, "opamp_2stage_tran_tb (Transient Unity-Gain): ", "Cấu hình bộ đệm hệ số khuếch đại bằng 1 (nối trực tiếp VOUT về VINN), cấp xung vuông biên độ 0.4 V ↔ 0.8 V (tr = tf = 1 ns, chu kỳ 2 µs) tại VINP với tải CL = 2 pF để đo độ vọt lố và tốc độ tăng/giảm (Slew Rate).")

add_two_figures_side_by_side(
    doc,
    img_tb, "Hình 3: Testbench DC/AC Open-Loop (opamp_2stage_tb)", 3.1,
    img_tran_tb, "Hình 4: Testbench Transient Unity-Gain (opamp_2stage_tran_tb)", 3.2
)

# ---------------- SECTION 4 ----------------
doc.add_page_break()
add_heading_1(doc, "4. Kết quả mô phỏng Spectre")

add_heading_2(doc, "4.1. Điểm làm việc DC Operating Point (NN, 27°C, VDD = 1.2 V)")
add_body(
    doc,
    "Tại chế độ cân bằng (VINP = VINN = 0.6 V), điện áp các nút đo được: VOUT = 0.6000 V, VN1 = 0.3586 V, VN2 = 0.3583 V "
    "(độ lệch hệ thống < 1 mV), VTAIL = 0.9100 V, VIBIAS = 0.8400 V. Tổng dòng tiêu thụ IDD = 163.54 µA, tương ứng công suất P = 196.25 µW. "
    "Cả 8 transistor đều làm việc ổn định trong vùng bão hòa (Region = 2)."
)

add_styled_table(
    doc,
    ["Transistor", "Region", "ID (µA)", "VGS (V)", "VDS (V)", "VDSAT (V)", "gm (µS)"],
    [
        ["M8", "2 (Sat)", "-20.00",  "-0.360", "-0.360", "-0.152", "207.4"],
        ["M5", "2 (Sat)", "-39.45",  "-0.360", "-0.290", "-0.152", "409.4"],
        ["M1", "2 (Sat)", "-19.73",  "-0.310", "-0.551", "-0.099", "329.9"],
        ["M2", "2 (Sat)", "-19.72",  "-0.310", "-0.552", "-0.099", "329.9"],
        ["M3", "2 (Sat)", "+19.73",  "+0.359", "+0.359", "+0.154", "215.4"],
        ["M4", "2 (Sat)", "+19.72",  "+0.359", "+0.358", "+0.154", "215.4"],
        ["M7", "2 (Sat)", "-104.09", "-0.360", "-0.600", "-0.154", "1069.1"],
        ["M6", "2 (Sat)", "+104.09", "+0.358", "+0.600", "+0.156", "1120.5"],
    ],
    col_widths=[0.9, 0.95, 0.95, 0.95, 0.95, 1.0, 1.0],
    align_center_from=1
)

add_heading_2(doc, "4.2. Đáp ứng tần số AC Open-Loop qua các góc PVT (NN, SS, FF)")
add_styled_table(
    doc,
    ["Góc quy trình (27°C)", "DC Gain (dB)", "UGBW (MHz)", "Phase Margin (°)", "Gain Margin (dB)"],
    [
        ["NN (Typical)", "59.62", "42.71", "65.56", "-43.24"],
        ["SS (Slow-Slow)", "59.83", "33.14", "65.20", "-42.06"],
        ["FF (Fast-Fast)", "59.50", "52.45", "64.31", "-42.30"],
    ],
    col_widths=[1.7, 1.25, 1.25, 1.25, 1.25],
    align_center_from=1
)
add_figure(doc, img_bode, "Hình 5: Biểu đồ Bode (Độ lợi & Pha) hở vòng từ dữ liệu mô phỏng Spectre ở 3 góc NN, SS, FF", width_in=5.5)

add_heading_2(doc, "4.3. Đáp ứng quá độ (Transient Unity-Gain Step Response)")
add_body(
    doc,
    "Với xung vào 0.4 V ↔ 0.8 V (tải 2 pF, góc NN): điện áp ngõ ra xác lập chính xác tại 0.4001 V và 0.8001 V; "
    "biên độ dao động từ 0.3951 V đến 0.8325 V (độ vọt lố Overshoot = 8.12%, phù hợp với biên pha 65.56°); "
    "tốc độ tăng/giảm đạt SR+ = 27.20 V/µs và SR− = 33.25 V/µs."
)
add_figure(doc, img_tran, "Hình 6: Đáp ứng quá độ Unity-Gain toàn chu kỳ (trái) và phóng to sườn lên (phải)", width_in=4.3)

# ---------------- SECTION 5 ----------------
add_heading_1(doc, "5. Thiết kế Layout & Kiểm chứng vật lý (Assura DRC / LVS)")
add_body(
    doc,
    "Layout của opamp_2stage được bố trí gọn trong khung prBoundary kích thước 92.0 µm × 62.5 µm "
    "(tọa độ x ∈ [-2.5, 89.5] µm, y ∈ [-53.5, 9.0] µm) với định tuyến 3 lớp kim loại chuẩn mực: "
    "hàng PMOS (M8, M5, M1, M2, M7) đặt chung một giếng N-well kèm 5 tiếp điểm N-well tap nối VDD; "
    "hàng NMOS (M3, M4, M6) đặt phía dưới kèm 4 P-sub tap nối VSS; điện trở Rz (resnsnpoly) đặt phía trên bên phải; "
    "tụ Miller Cc (mimcap 31.6 × 31.6 µm) bố trí tách biệt hoàn toàn phía dưới bên phải để tránh xuyên nhiễu và ngắn mạch với các bus Metal3."
)
add_figure(doc, img_lay, "Hình 7: Layout hoàn chỉnh của mạch opamp_2stage trong Virtuoso Layout Suite (hiển thị đầy đủ các lớp)", width_in=3.15)

add_styled_table(
    doc,
    ["Hạng mục kiểm chứng (Assura)", "Bộ luật / Tham chiếu", "Kết quả", "Chi tiết"],
    [
        ["Assura DRC", "gpdk090/assura/drc.rul", "PASS (0 lỗi)", "6.800 luật được kiểm tra, opamp_drc.err = 0 byte"],
        ["Assura LVS", "extract.rul + compare.rul", "MATCH", "0 lỗi Net, 0 lỗi Device, 0 lỗi Pin, 0 lỗi Parameter"],
    ],
    col_widths=[1.7, 1.6, 1.1, 2.3],
    align_center_from=2
)

# ---------------- SECTION 6 ----------------
add_heading_1(doc, "6. Kết luận")
add_body(
    doc,
    "Thiết kế mạch Two-Stage Miller Op-Amp trên công nghệ 90nm (gpdk090) đã hoàn thiện đầy đủ quy trình từ "
    "Schematic, Symbol, Testbench (DC/AC/Transient), mô phỏng Spectre (cả góc NN/SS/FF) đến Layout và kiểm chứng vật lý Assura. "
    "Mạch đạt độ lợi DC 59.62 dB, băng thông đơn vị 42.71 MHz, biên pha ổn định > 64° trên mọi góc khảo sát, công suất thấp 196.25 µW, "
    "đồng thời vượt qua hoàn toàn kiểm tra Assura DRC (0 lỗi) và Assura LVS (Schematic and Layout Match)."
)

doc.save(OUT_DOCX)
print("DOCX_SAVED:", OUT_DOCX, "SIZE:", os.path.getsize(OUT_DOCX))
