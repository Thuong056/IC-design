import os
import shutil
from PIL import Image
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

BASE = r"c:\Documents\Antigravity\Two_Stage_OpAmp"
FIGS = os.path.join(BASE, "figures")
SCRATCH = r"C:\Users\Ngoc Thuong\.gemini\antigravity\brain\21094be6-72c8-4c42-91dc-8caa36784b5d\scratch"
DOCX_PATH = os.path.join(BASE, "Bao_Cao_Two_Stage_OpAmp_90nm.docx")
BACKUP_PATH = os.path.join(SCRATCH, "Bao_Cao_Two_Stage_OpAmp_90nm_BACKUP_BEFORE_APPEND.docx")

# Backup original file first (never overwrite backup if already exists)
if not os.path.exists(BACKUP_PATH):
    shutil.copy2(DOCX_PATH, BACKUP_PATH)
    print("BACKUP_CREATED:", BACKUP_PATH)

# ------------------------------------------------------------------
# 1. Crop the 4 new Virtuoso testbench screenshots cleanly around canvas
# ------------------------------------------------------------------
def crop_img(src, dst, box_frac):
    im = Image.open(src)
    w, h = im.size
    l, t, r, b = box_frac
    cropped = im.crop((int(w * l), int(h * t), int(w * r), int(h * b)))
    cropped.save(dst, "PNG")
    return dst

c_icmr  = crop_img(os.path.join(FIGS, "shot_icmr_tb.png"),  os.path.join(SCRATCH, "crop_icmr_tb.png"),  (0.18, 0.21, 0.50, 0.66))
c_swing = crop_img(os.path.join(FIGS, "shot_swing_tb.png"), os.path.join(SCRATCH, "crop_swing_tb.png"), (0.18, 0.22, 0.50, 0.66))
c_cmrr  = crop_img(os.path.join(FIGS, "shot_cmrr_tb.png"),  os.path.join(SCRATCH, "crop_cmrr_tb.png"),  (0.30, 0.19, 0.84, 0.84))
c_psrr  = crop_img(os.path.join(FIGS, "shot_psrr_tb.png"),  os.path.join(SCRATCH, "crop_psrr_tb.png"),  (0.34, 0.19, 0.81, 0.84))

p_icmr_sw   = os.path.join(FIGS, "plot_icmr_swing.png")
p_cmrr_psrr = os.path.join(FIGS, "plot_cmrr_psrr.png")
p_noise_cl  = os.path.join(FIGS, "plot_noise_cl.png")
p_pvt_tran  = os.path.join(FIGS, "plot_pvt_tran_corners.png")

# ------------------------------------------------------------------
# 2. Match EXACT visual style of Sections 1-6 (strictly APPEND ONLY!)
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
    p.paragraph_format.space_before = Pt(7)
    p.paragraph_format.space_after = Pt(2.5)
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
        rb.font.size = Pt(10.2)
        rb.font.bold = True
        rb.font.color.rgb = DARK
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(10.2)
    r.font.color.rgb = DARK
    return p

def add_formula(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(3)
    pPr = p._p.get_or_add_pPr()
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="F4F7FA"/>')
    pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:left w:val="single" w:sz="12" w:space="6" w:color="1565C0"/></w:pBdr>')
    pPr.append(shd)
    pPr.append(pBdr)
    r = p.add_run(text)
    r.font.name = "Cambria Math"
    r.font.size = Pt(9.8)
    r.font.bold = True
    r.font.color.rgb = NAVY
    return p

def add_bullet(doc, bold_prefix, text):
    p = doc.add_paragraph(style="List Bullet")
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.line_spacing = 1.13
    rb = p.add_run(bold_prefix)
    rb.font.name = "Calibri"
    rb.font.size = Pt(10.0)
    rb.font.bold = True
    rb.font.color.rgb = DARK
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(10.0)
    r.font.color.rgb = DARK
    return p

def add_figure(doc, img_path, caption, width_in=6.5):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    p.add_run().add_picture(img_path, width=Inches(width_in))

    pc = doc.add_paragraph()
    pc.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pc.paragraph_format.space_before = Pt(0)
    pc.paragraph_format.space_after = Pt(5)
    rc = pc.add_run(caption)
    rc.font.name = "Calibri"
    rc.font.size = Pt(9.2)
    rc.font.italic = True
    rc.font.color.rgb = GRAY

def add_two_figures_side_by_side(doc, img1, cap1, w1, img2, cap2, w2):
    tbl = doc.add_table(rows=2, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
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
        r.font.size = Pt(8.8)
        r.font.italic = True
        r.font.color.rgb = GRAY

def add_styled_table(doc, headers, rows, col_widths=None, align_center_from=1, font_size=8.8):
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_table_borders(tbl)
    if col_widths:
        tbl._tbl.tblPr.append(parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>'))
    trPr = tbl.rows[0]._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
    hdr_cells = tbl.rows[0].cells
    for i, h in enumerate(headers):
        set_cell_shading(hdr_cells[i], "1B365D")
        hdr_cells[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER if i >= align_center_from else WD_ALIGN_PARAGRAPH.LEFT
        p.paragraph_format.space_before = Pt(2.5)
        p.paragraph_format.space_after = Pt(2.5)
        r = p.add_run(h)
        r.font.name = "Calibri"
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)
    for r_idx, row in enumerate(rows):
        cells = tbl.rows[r_idx + 1].cells
        tbl.rows[r_idx + 1]._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        bg = "F4F7FA" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row):
            set_cell_shading(cells[c_idx], bg)
            cells[c_idx].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cells[c_idx].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx >= align_center_from else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(1.8)
            p.paragraph_format.space_after = Pt(1.8)
            r = p.add_run(str(val))
            r.font.name = "Calibri"
            r.font.size = Pt(font_size - 0.2)
            r.font.color.rgb = DARK
            if c_idx == 0:
                r.font.bold = True
    if col_widths:
        for row in tbl.rows:
            for i, w in enumerate(col_widths):
                row.cells[i].width = Inches(w)
                tcPr = row.cells[i]._tc.get_or_add_tcPr()
                for child in list(tcPr):
                    if child.tag.endswith('tcW'):
                        tcPr.remove(child)
                tcPr.append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{int(w * 1440)}" w:type="dxa"/>'))
    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(3)
    return tbl

# ------------------------------------------------------------------
# 3. Open EXISTING Word document and APPEND ONLY (zero edits to Sections 1-6!)
# ------------------------------------------------------------------
doc = Document(BACKUP_PATH)
orig_p_count = len(doc.paragraphs)
orig_t_count = len(doc.tables)
print(f"LOADED ORIGINAL: {orig_p_count} paragraphs, {orig_t_count} tables (UNTOUCHED)")

# Start appended detailed report cleanly on a new page
doc.add_page_break()

# ==============================================================================
# SECTION 7: PHÂN TÍCH CHI TIẾT QUY TRÌNH TÍNH TOÁN SIZING
# ==============================================================================
add_heading_1(doc, "7. Phân tích chi tiết quy trình tính toán Sizing (Thiết kế kích thước linh kiện)")

add_heading_2(doc, "7.1. Lựa chọn kiến trúc & Lý do chọn chiều dài kênh L = 400 nm")
add_body(
    doc,
    "Với điện áp nguồn thấp VDD = 1.2 V trên công nghệ CMOS 90nm (gpdk090), cấu trúc Op-Amp hai tầng đầu vào PMOS "
    "(M1–M2) kết hợp tầng khuếch đại thứ hai nguồn chung NMOS (M6–M7) và nhánh bù Miller kèm điện trở triệt điểm không "
    "(Cc–Rz) được lựa chọn dựa trên ba nguyên lý cơ bản của thiết kế tương tự:"
)
add_bullet(doc, "Tối ưu cực không chính nhờ ưu thế độ linh động NMOS ở tầng 2: ",
           "Trên gpdk090 (L = 400 nm), độ linh động hiệu dụng của NMOS (μnCox ≈ 325.5 µA/V²) cao gấp 1.92 lần PMOS (μpCox ≈ 169.8 µA/V²). "
           "Đặt NMOS làm transistor khuếch đại chính tầng 2 (M6) tạo ra hỗ dẫn gm6 lớn hơn đáng kể tại cùng dòng phân cực và diện tích, "
           "giúp đẩy cực không chính fp2 ≈ gm6/(2πCL) lên cao và cải thiện trực tiếp biên pha (Phase Margin).")
add_bullet(doc, "Cải thiện nhiễu 1/f và dải đồng pha thấp ở tầng vào PMOS: ",
           "Cặp vi sai PMOS (M1, M2) sở hữu mật độ nhiễu flicker (1/f) nội tại thấp hơn NMOS cùng diện tích cổng, đồng thời cho phép "
           "điện áp đồng pha ngõ vào VIC,min hạ xuống rất gần VSS (~0.12–0.16 V).")
add_bullet(doc, "Chọn L = 400 nm (≈ 4× Lmin) để đạt độ lợi ~60 dB không cần Cascode: ",
           "Chiều dài kênh nhỏ nhất của gpdk090 (100 nm) chịu hiệu ứng kênh ngắn (DIBL, điều chế chiều dài kênh λ lớn) khiến độ lợi nội tại gm·ro thấp (< 15 V/V). "
           "Tăng L lên 400 nm làm giảm mạnh gds (ro tăng lên 42–274 kΩ), đạt độ lợi nội tại gm·ro từ 42.6 đến 75.9 V/V cho từng MOSFET, "
           "nhờ đó chỉ cần 2 tầng khuếch đại đơn giản đã đạt Av0 ≈ 59.6 dB mà vẫn bảo toàn biên độ dao động ngõ ra ở nguồn 1.2 V.")

add_heading_2(doc, "7.2. Tham số công nghệ & Tín hiệu nhỏ trích xuất trực tiếp từ Spectre (NN, 27°C)")
add_body(
    doc,
    "Bảng dưới đây tổng hợp đầy đủ các tham số công nghệ và mô hình tín hiệu nhỏ (BSIM3v3) của 8 MOSFET được trích xuất trực tiếp "
    "từ lệnh dcOpInfo trong Spectre tại điểm cân bằng (VDD = 1.2 V, VCM = 0.6 V, IBIAS = 20 µA, góc NN, 27°C). "
    "Đáng chú ý, do cực nguồn của cặp vi sai M1/M2 nằm tại VTAIL = 0.910 V trong khi thân (Body) nối VDD = 1.2 V (VSB = 0.29 V), "
    "hiệu ứng thân (Body Effect) làm tăng ngưỡng |Vth| của M1/M2 từ 0.197 V lên 0.2345 V."
)

add_styled_table(
    doc,
    ["MOS", "W/L", "ID (µA)", "Vth (V)", "VDSAT (V)", "gm (µS)", "gds (µS)", "ro (kΩ)", "gm·ro", "gm/ID (V⁻¹)", "μCox (µA/V²)", "Cgs / Cgd / Cdb (fF)"],
    [
        ["M8", "10", "-20.00",  "-0.1972", "-0.1525", "207.4",  "3.646",  "274.3", "56.9", "10.37", "169.7", "21.3 / 2.0 / 1.1"],
        ["M5", "20", "-39.45",  "-0.1977", "-0.1522", "409.4",  "8.598",  "116.3", "47.6", "10.38", "169.7", "42.6 / 4.1 / 2.3"],
        ["M1", "30", "-19.73",  "-0.2345", "-0.0991", "329.9",  "4.348",  "230.0", "75.9", "16.73", "171.5", "58.4 / 5.8 / 3.1"],
        ["M2", "30", "-19.72",  "-0.2345", "-0.0991", "329.9",  "4.347",  "230.0", "75.9", "16.73", "171.5", "58.4 / 5.8 / 3.0"],
        ["M3", "5",  "+19.73",  "+0.2020", "+0.1544", "215.4",  "5.054",  "197.9", "42.6", "10.92", "325.5", "10.8 / 0.9 / 0.6"],
        ["M4", "5",  "+19.72",  "+0.2020", "+0.1544", "215.4",  "5.055",  "197.8", "42.6", "10.92", "325.5", "10.8 / 0.9 / 0.6"],
        ["M7", "50", "-104.09", "-0.1957", "-0.1536", "1069.1", "16.655", "60.0",  "64.2", "10.27", "169.8", "106.5 / 9.7 / 5.3"],
        ["M6", "25", "+104.09", "+0.1996", "+0.1559", "1120.5", "23.943", "41.8",  "46.8", "10.76", "325.6", "53.7 / 4.4 / 2.9"],
    ],
    col_widths=[0.42, 0.38, 0.56, 0.56, 0.60, 0.52, 0.54, 0.50, 0.44, 0.60, 0.68, 1.05],
    align_center_from=1,
    font_size=7.6
)

add_heading_2(doc, "7.3. Trình tự tính toán Sizing từng bước theo phương pháp giải tích & gm/ID")

add_body(doc, "Để đạt mục tiêu Av0 ≈ 60 dB, UGBW ≥ 40 MHz, PM > 60°, SR > 25 V/µs và công suất P < 250 µW với CL = 2 pF, quá trình định kích thước được thực hiện tuần tự qua 7 bước kiểm chứng chặt chẽ:", space_after=3)

add_body(doc, "Để cực không chính fp2 cách đủ xa tần số cắt đơn vị (fp2 ≥ 2.2 × UGBW nhằm đảm bảo PM > 60°), tụ bù Miller cần thỏa Cc ≥ 0.22·CL. Chọn Cc ≈ 0.5·CL = 1.0 pF (tụ mimcap 31.6 µm × 31.6 µm, mật độ ~1.0 fF/µm², Cthực ≈ 1.01 pF) nhằm tạo độ dự trữ ổn định cao qua mọi góc PVT. Với điểm không RHP do nhánh truyền thẳng qua Cc, điện trở nối tiếp Rz làm dịch điểm không theo biểu thức:", bold_prefix="Bước 1 — Định kích thước tụ bù Miller (Cc) và điện trở triệt điểm không (Rz): ")
add_formula(doc, "fz = 1 / [ 2π · Cc · (1/gm6 − Rz) ]   |   1/gm6 = 892.4 Ω,  Rz = 1.2 kΩ  ⇒  fz ≈ −512.4 MHz (LHP)")
add_body(doc, "Việc chọn Rz = 1.2 kΩ > 1/gm6 (điện trở resnsnpoly segW = 1.5 µm, segL = 18 µm, cực thân B nối VSS) không chỉ triệt tiêu hoàn toàn điểm không RHP mà còn chuyển nó thành điểm không bán mặt phẳng trái (LHP), đóng góp thêm +arctan(42.7/512.4) ≈ +4.8° biên pha tại UGBW.")

add_body(doc, "Dòng đuôi tầng 1 quyết định tốc độ nạp tụ bù Cc khi có xung bước lớn theo quan hệ I5 ≥ SR · Cc. Với nguồn phân cực ngoài IBIAS = 20 µA qua diode M8 (W/L = 4 µm / 0.4 µm = 10), chọn tỉ số gương dòng M5 : M8 = 2 : 1 (W5 = 8 µm, W/L = 20) để tạo I5 ≈ 40 µA (thực tế đo được 39.45 µA do điều chế chiều dài kênh vì |VDS5| = 0.290 V < |VDS8| = 0.360 V).", bold_prefix="Bước 2 — Định dòng đuôi tầng 1 (I5) và nhánh gương dòng phân cực (M8, M5): ")
add_formula(doc, "SR_ideal = I5 / Cc = 39.45 µA / 1.01 pF ≈ 39.1 V/µs   |   I7 / (CL + Cc) = 104.1 µA / 3.01 pF ≈ 34.6 V/µs")
add_body(doc, "Trong thực tế mô phỏng, sườn lên đạt SR+ = 27.20 V/µs (giới hạn bởi tổ hợp tụ ký sinh bản cực đáy mimcap + tốc độ đóng mở nhánh dòng M7) và sườn xuống đạt SR− = 33.25 V/µs (M6 xả mạnh hơn M7 nạp), đều vượt yêu cầu > 25 V/µs.")

add_body(doc, "Hỗ dẫn tầng 1 được xác định trực tiếp từ băng thông đơn vị UGBW = gm1 / (2πCc). Với dòng mỗi nhánh ID1 = ID2 = I5/2 = 19.73 µA, chọn W1 = W2 = 12 µm (W/L = 30, 6 ngón × 2 µm) đưa M1/M2 vào vùng đảo trung bình (Moderate Inversion) có hiệu suất chuyển dẫn cao gm/ID = 16.73 V⁻¹ và điện áp bão hòa nhỏ |VDSAT1,2| = 99.1 mV, cho gm1 = gm2 = 329.9 µS:", bold_prefix="Bước 3 — Định kích thước cặp vi sai ngõ vào (M1, M2): ")
add_formula(doc, "UGBW_ideal = gm1 / (2π · Cc) = 329.9 µS / (2π · 1.01 pF) = 52.0 MHz   (Spectre: 42.71 MHz do fp2 & Cpar)")

add_body(doc, "Cặp gương dòng NMOS M3, M4 nhận dòng ID3 = ID4 = 19.73 µA. Chọn W3 = W4 = 2 µm (W/L = 5, 2 ngón × 1 µm) tạo điện áp cực cổng–nguồn VGS3,4 = 0.3586 V và VDSAT3,4 = 154.4 mV, đủ dư địa cho tầng 1 đồng thời giữ điện dung tại nút gương N1 rất nhỏ (CN1 ≈ Cgs3 + Cgs4 + Cdb1 + Cdb3 + Cgd1 ≈ 31 fF). Nhờ đó cực gương dòng fp,mirror nằm rất xa băng thông làm việc:", bold_prefix="Bước 4 — Định kích thước tải gương dòng chủ động (M3, M4): ")
add_formula(doc, "fp,mirror ≈ gm3 / (2π · CN1) = 215.4 µS / (2π · 31 fF) ≈ 1.11 GHz  ≫  UGBW  (Spectre PZ: 1.072 GHz)")

add_body(doc, "Để triệt tiêu điện áp lệch DC hệ thống (Systematic Input Offset VOS → 0), điện áp nút ra tầng 1 (VN2 = VGS6) phải bằng chính xác điện áp nút gương (VN1 = VGS3 = VDS4). Điều kiện này buộc tỉ lệ kích thước giữa tầng 2 và tầng 1 phải thỏa mãn đồng thời:", bold_prefix="Bước 5 — Định kích thước tầng 2 (M6, M7) theo điều kiện triệt Offset hệ thống & cực fp2: ")
add_formula(doc, "(W/L)6 / (W/L)4 = I6 / I4 = 2 · (W/L)7 / (W/L)5   ⇒   25 / 5 = 2 · (50 / 20) = 5.0  (Khớp chính xác 100%)")
add_body(doc, "Chọn M7 có W7 = 20 µm (W/L = 50, tỉ số 5× so với M8 → I7 = 104.09 µA) và M6 có W6 = 10 µm (W/L = 25). Kết quả là VN1 = 0.3586 V, VN2 = 0.3583 V (chênh lệch chỉ 0.3 mV, tương đương VOS quy đổi ngõ vào chỉ −9.2 µV!). Đồng thời gm6 = 1120.5 µS đẩy cực không chính fp2 lên cao (với C1 ≈ 64.1 fF, C2 ≈ CL + Cdb6 + Cdb7 + Cgd7 ≈ 2.02 pF):")
add_formula(doc, "fp2 ≈ (gm6 · Cc) / [ 2π · (C1·C2 + Cc·C1 + Cc·C2) ] ≈ 80.7 MHz   ⇒   PM ≈ 90° − atan(42.7/80.7) + atan(42.7/512.4) = 66.9°")

add_body(doc, "Kiểm tra phân bổ điện áp bão hòa tại VDD = 1.2 V cho thấy toàn bộ mạch có biên độ làm việc rộng và dự phòng bão hòa an toàn:", bold_prefix="Bước 6 — Phân tích dự phòng điện áp (Headroom), ICMR và Output Swing lý thuyết: ")
add_formula(doc, "VIC,min(M1,2) = VGS3 − |Vthp1| = 0.124 V  (M6 unity-gain: ≥ 0.156 V)  |  VIC,max(M5) = VDD − |VDSAT5| − |VSG1| = 0.738 V")
add_formula(doc, "Output Swing lý thuyết:  VOL ≥ VDSAT6 = 0.156 V  ;  VOH ≤ VDD − |VDSAT7| = 1.046 V  (Độ rộng lý thuyết ≈ 0.89 V)")

add_body(doc, "Toàn bộ MOSFET được chia nhiều ngón song song (PMOS: fw = 2 µm với 2, 4, 6, 10 ngón; NMOS: fw = 1 µm với 2, 10 ngón) nhằm giảm điện trở cực cổng poly Rg, thu nhỏ điện dung khuếch tán cực máng/nguồn và đồng nhất hình học cho layout. Trên gpdk090, với chiều dài vùng khuếch tán chuẩn Ldiff = 0.28 µm, các tham số tiếp giáp được tính chính xác và khai báo tường minh (editAreaPerim = t): PMOS có ad = as = 2 µm × 0.28 µm = 0.56 µm² = 560×10⁻¹⁵ m² (560 f), pd = ps = 2×(2 + 0.28) = 4.56 µm; NMOS có ad = as = 1 µm × 0.28 µm = 0.28 µm² = 280×10⁻¹⁵ m² (280 f), pd = ps = 2×(1 + 0.28) = 2.56 µm.", bold_prefix="Bước 7 — Chia ngón (Multi-Finger) và tính tham số tiếp giáp khuếch tán (ad, as, pd, ps): ")

add_heading_2(doc, "7.4. Đối chiếu Giải tích lý thuyết (Hand Calculation) với Mô phỏng Cadence Spectre")
add_body(
    doc,
    "Từ bảng tham số tín hiệu nhỏ mục 7.2, độ lợi từng tầng tính được là: Rout1 = ro2 ∥ ro4 = 106.36 kΩ → Av1 = gm1·Rout1 = 35.09 V/V (30.90 dB); "
    "Rout2 = ro6 ∥ ro7 = 24.63 kΩ → Av2 = gm6·Rout2 = 27.60 V/V (28.82 dB); tổng độ lợi hở vòng Av0 = Av1·Av2 = 968.5 V/V (59.72 dB). "
    "Hệ số nén đồng pha ước lượng CMRR ≈ 2·gm1·gm3·ro5·Rout1 = 1759 V/V (64.91 dB). Bảng dưới đây đối chiếu toàn bộ giá trị giải tích với Spectre:"
)

add_styled_table(
    doc,
    ["Thông số thiết kế", "Công thức giải tích", "Tính tay (Lý thuyết)", "Spectre (NN, 27°C)", "Sai lệch / Nhận xét"],
    [
        ["Độ lợi DC hở vòng (Av0)", "gm1(ro2∥ro4) · gm6(ro6∥ro7)", "59.72 dB (968.5×)", "59.62 dB (957.2×)", "0.10 dB (~1.1%) — Rất khớp"],
        ["Cực chính (fp1)", "1 / [2π·Rout1·Cc·(1+Av2)]", "51.8 kHz", "49.74 kHz (PZ)", "4.1% (ảnh hưởng Cgd6, Cpar)"],
        ["Cực không chính (fp2)", "gm6Cc / [2π(C1C2+CcC1+CcC2)]", "80.7 MHz", "83.39 MHz (PZ)", "3.2% — Rất khớp"],
        ["Điểm không bù (fz)", "1 / [2π·Cc·(1/gm6 − Rz)]", "−512.4 MHz (LHP)", "−482.94 MHz (PZ)", "5.8% — Đã chuyển sang LHP"],
        ["Cực gương dòng (fp,mirror)", "gm3 / (2π · CN1)", "1.11 GHz", "1.072 GHz (PZ)", "3.5% — Xa hơn 25× UGBW"],
        ["Băng thông đơn vị (UGBW)", "gm1 / (2π · Cc)", "52.0 MHz (1 cực)", "42.71 MHz", "Suy hao nhẹ do fp2 & Cmim"],
        ["Biên pha (Phase Margin)", "90° − atan(fu/fp2) + atan(fu/|fz|)", "66.9°", "65.56°", "1.34° — Rất khớp"],
        ["CMRR tại DC", "2 · gm1 · gm3 · ro5 · Rout1", "64.91 dB", "66.18 dB", "1.27 dB — Rất khớp"],
        ["ICMR (8/8 MOS bão hòa)", "[VDSAT6 ; VDD−|VDSAT5|−|VSG1|]", "0.156 – 0.738 V", "0.160 – 0.750 V", "Lệch < 15 mV"],
        ["Output Swing (tuyến tính)", "[VDSAT6 ; VDD − |VDSAT7|]", "0.156 – 1.046 V", "0.187 – 1.031 V (≥50dB)", "Khớp biên bão hòa M6/M7"],
        ["Dòng tĩnh tổng (IDD)", "I8 + I5 + I7 = 20 + 40 + 100 µA", "160.0 µA", "163.54 µA", "2.2% (CLM tăng nhẹ I7)"],
        ["Điện áp lệch hệ thống (VOS)", "(W/L)6/(W/L)4 = 2(W/L)7/(W/L)5", "≈ 0 mV", "−0.0092 mV (−9.2 µV)", "Triệt offset xuất sắc"],
    ],
    col_widths=[1.45, 1.75, 1.15, 1.25, 1.25],
    align_center_from=2,
    font_size=8.2
)

# ==============================================================================
# SECTION 8: THIẾT KẾ & MÔ PHỎNG CHI TIẾT HỆ THỐNG TESTBENCH TRONG CADENCE
# ==============================================================================
doc.add_page_break()
add_heading_1(doc, "8. Thiết kế & Chạy hệ thống Testbench chi tiết trong Cadence Virtuoso")
add_body(
    doc,
    "Để đánh giá toàn diện mạch opamp_2stage theo đúng chuẩn kiểm chứng vi mạch tương tự công nghiệp, 4 testbench chuyên biệt mới "
    "đã được xây dựng bổ sung bằng dây nối trực giao chuẩn (0 lỗi schCheck) trong thư viện OpAmp_90nm (giữ nguyên toàn bộ 3 cell "
    "ban đầu opamp_2stage, opamp_2stage_tb, opamp_2stage_tran_tb): opamp_2stage_icmr_tb (đo ICMR & VOS), opamp_2stage_swing_tb "
    "(đo Output Swing & Pole-Zero vòng hở thực), opamp_2stage_cmrr_tb (đo CMRR theo tần số) và opamp_2stage_psrr_tb "
    "(đo PSRR+, PSRR−, quét tụ tải CL và ma trận PVT 13 góc)."
)

add_two_figures_side_by_side(
    doc,
    c_icmr,  "Hình 8: Testbench đo ICMR & Offset (opamp_2stage_icmr_tb)", 2.95,
    c_swing, "Hình 9: Testbench đo Output Swing & PZ vòng hở (opamp_2stage_swing_tb)", 2.95
)
add_two_figures_side_by_side(
    doc,
    c_cmrr, "Hình 10: Testbench đo CMRR dùng Ccm=1GF, L0=1GH (opamp_2stage_cmrr_tb)", 2.95,
    c_psrr, "Hình 11: Testbench đa năng đo PSRR+/PSRR−, CL & PVT (opamp_2stage_psrr_tb)", 2.95
)

add_heading_2(doc, "8.1. Phân tích Điểm cực – Điểm không (Pole-Zero) vòng hở thực")
add_body(
    doc,
    "Trên testbench opamp_2stage_tb cũ, cuộn cảm L0 = 1 GH và tụ C0 = 1 GF tạo ra các cực phụ cực thấp (< 15 Hz) làm che khuất "
    "phân tích pz của Spectre. Khi chuyển sang opamp_2stage_swing_tb (không dùng L0/C0) và đặt điện áp bù cân bằng chính xác "
    "vid = +9.2 µV để VOUT = 0.6000 V, mô phỏng AC hở vòng cho kết quả trùng khớp 100% (59.62 dB / 42.71 MHz / 65.56°), "
    "đồng thời lệnh pz trích xuất chính xác toàn bộ phổ cực – không nội tại của Op-Amp:"
)

add_styled_table(
    doc,
    ["Cực / Không (Spectre PZ)", "Tần số thực (Hz)", "Vị trí mặt phẳng s", "Ý nghĩa vật lý trong mạch"],
    [
        ["Pole_1 (Cực chính fp1)", "−49.74 kHz", "LHP (Thực)", "Nút ra tầng 1 (N2) nhân hệ số Miller Cc·(1 + Av2)"],
        ["Pole_2 (Cực không chính fp2)", "−83.39 MHz", "LHP (Thực)", "Nút ra tầng 2 (VOUT) mang tải CL = 2 pF (~1.95× UGBW)"],
        ["Pole_3 / Zero_1 (Doublet)", "−180.74 / −166.30 MHz", "LHP (Thực)", "Cặp cực–không ký sinh do nhánh RC phân bố của mimcap & Rz"],
        ["Zero_2 (Điểm không bù fz)", "−482.94 MHz", "LHP (Thực)", "Điểm không đã chuyển từ RHP sang LHP nhờ Rz = 1.2 kΩ > 1/gm6"],
        ["Pole_5 (Cực gương fp,mirror)", "−1.072 GHz", "LHP (Thực)", "Nút gương dòng N1 (M3/M4) — cao hơn 25× UGBW"],
    ],
    col_widths=[1.65, 1.35, 1.15, 2.70],
    align_center_from=1,
    font_size=8.3
)

add_heading_2(doc, "8.2. Khảo sát ICMR, Điện áp lệch DC (VOS) và Biên độ dao động ngõ ra (Output Swing)")
add_body(
    doc,
    "Sử dụng opamp_2stage_icmr_tb quét VCM từ 0 V đến 1.2 V (bước 5 mV) ở chế độ bộ đệm hệ số 1 và kiểm tra trực tiếp trạng thái "
    "vùng làm việc (region) của từng MOSFET tại mỗi mức VCM, kết hợp quét vi sai vòng hở vid ∈ [−5 mV, +5 mV] trên opamp_2stage_swing_tb:"
)
add_bullet(doc, "Dải điện áp đồng pha ngõ vào (ICMR — NN, 27°C): ",
           "Trong khoảng VCM ∈ [0.16 V, 0.75 V] (độ rộng 0.59 V), toàn bộ 8/8 MOSFET hoạt động chặt chẽ trong vùng bão hòa (region = 2). "
           "Dưới 0.16 V, M6 đi vào vùng triode (do VOUT < VDSAT6 = 0.156 V) và dưới 0.10 V cặp M1/M2 bắt đầu triode. "
           "Trên 0.75 V, nguồn dòng đuôi M5 đi vào vùng triode nhẹ (do |VDS5| < |VDSAT5| = 0.152 V), tuy nhiên mạch vẫn duy trì độ bám tuyến tính "
           "dVOUT/dVIN ≥ 0.99 kéo dài tới 1.185 V (tổng dải bám unity-gain: 0.185 V – 1.185 V, đạt 1.000 V = 83.3% VDD).")
add_bullet(doc, "Điện áp lệch hệ thống (Systematic Offset): ",
           "Tại VCM = 0.600 V, sai lệch ngõ ra chỉ −9.2 µV (VOUT = 0.599991 V), khẳng định độ chính xác tuyệt đối của tỷ lệ sizing M6/M4 = 2·M7/M5 = 5.0.")
add_bullet(doc, "Biên độ dao động ngõ ra (Output Swing — vòng hở): ",
           "Ngõ ra quét cực đại từ 0.0507 V đến 1.1914 V. Dải tuyến tính độ lợi cao giữ Av ≥ 53.6 dB (−6 dB so với đỉnh 59.64 dB) đạt "
           "[0.2133 V, 1.0079 V] (độ rộng 0.7946 Vpp = 66.2% VDD); và dải giữ Av ≥ 50 dB đạt [0.1872 V, 1.0312 V] (0.8440 Vpp = 70.3% VDD).")

add_styled_table(
    doc,
    ["VCM (V)", "VOUT (V)", "M8", "M5", "M1", "M2", "M3", "M4", "M7", "M6", "Nhận xét trạng thái mạch"],
    [
        ["0.05", "0.0916", "Sat", "Sat", "Tri", "Tri", "Sat", "Sat", "Sat", "Tri", "Dưới ngưỡng — M1, M2, M6 vào triode"],
        ["0.15", "0.1513", "Sat", "Sat", "Sat", "Sat", "Sat", "Sat", "Sat", "Tri", "Biên dưới — M6 vừa chạm VDSAT6 (0.156 V)"],
        ["0.20", "0.2004", "Sat", "Sat", "Sat", "Sat", "Sat", "Sat", "Sat", "Sat", "8/8 MOSFET bão hòa hoàn toàn"],
        ["0.60", "0.6000", "Sat", "Sat", "Sat", "Sat", "Sat", "Sat", "Sat", "Sat", "Điểm làm việc danh định (VOS = −9.2 µV)"],
        ["0.75", "0.7500", "Sat", "Sat", "Sat", "Sat", "Sat", "Sat", "Sat", "Sat", "Biên trên 8/8 bão hòa (khớp lý thuyết 0.738 V)"],
        ["0.80", "0.8001", "Sat", "Tri", "Sat", "Sat", "Sat", "Sat", "Sat", "Sat", "M5 vào triode nhẹ; VOUT vẫn bám dVOUT/dVIN > 0.99"],
    ],
    col_widths=[0.55, 0.65, 0.36, 0.36, 0.36, 0.36, 0.36, 0.36, 0.36, 0.36, 2.65],
    align_center_from=0,
    font_size=8.0
)

add_figure(doc, p_icmr_sw, "Hình 12: Đường đặc tuyến ICMR Unity-Gain (trái) và Biên độ ngõ ra cùng độ lợi vi sai vòng hở (phải) tại góc NN, 27°C", width_in=6.55)

add_heading_2(doc, "8.3. Khảo sát hệ số nén đồng pha (CMRR) và nén nhiễu nguồn (PSRR+ / PSRR−)")
add_body(
    doc,
    "Trong opamp_2stage_cmrr_tb, tụ Ccm = 1 GF nối ngắn mạch AC giữa VINP và VINN (tạo tín hiệu đồng pha thuần túy vinp = vinn = 1 VAC), "
    "trong khi cuộn cảm L0 = 1 GH duy trì hồi tiếp DC để thiết lập chính xác điểm cân bằng VOUT = 0.6 V, cho phép đo trực tiếp độ lợi đồng pha Acm(f) "
    "và tính CMRR(f) = |Adm(f)/Acm(f)|. Tương tự, opamp_2stage_psrr_tb cấp lần lượt gợn AC 1 V vào nguồn VDD (V_VDD) và VSS (V_VSS) để đo Avdd(f), Avss(f) "
    "và suy ra PSRR+(f) = |Adm/Avdd|, PSRR−(f) = |Adm/Avss| (với nguồn dòng bias lý tưởng I1 = 20 µA)."
)

add_styled_table(
    doc,
    ["Thông số (dB)", "1 Hz (DC)", "1 kHz", "100 kHz", "1 MHz", "10 MHz", "Góc SS (DC / 100k)", "Góc FF (DC / 100k)"],
    [
        ["CMRR (|Adm/Acm|)",  "66.18", "66.18", "66.18", "66.14", "62.98", "61.42 / 61.42", "67.33 / 67.33"],
        ["PSRR+ (Nhiễu VDD)", "83.34", "83.34", "82.56", "70.15", "49.85", "67.05 / 67.01", "114.39 / 92.50"],
        ["PSRR− (Nhiễu VSS)", "64.12", "64.12", "53.43", "33.81", "13.82", "64.22 / 51.34", "64.00 / 55.09"],
    ],
    col_widths=[1.35, 0.72, 0.65, 0.72, 0.68, 0.68, 1.05, 1.05],
    align_center_from=1,
    font_size=8.2
)
add_body(
    doc,
    "Nhận xét cơ chế vật lý: CMRR giữ phẳng xuất sắc ở mức 66.18 dB từ DC đến trên 1 MHz (còn 62.98 dB tại 10 MHz) nhờ trở kháng ra lớn ro5 = 116.3 kΩ của M5. "
    "Đối với nhiễu nguồn, PSRR+ đạt rất cao (83.34 dB tại DC, 70.15 dB tại 1 MHz) do cực nguồn của M8/M5/M7 cùng bám theo VDD tạo hiệu ứng triệt tiêu đồng pha một phần. "
    "Ngược lại, PSRR− đạt 64.12 dB ở DC nhưng suy giảm với độ dốc −20 dB/decade ngay sau cực chính fp1 ≈ 50 kHz — đây là đặc trưng kinh điển của Op-Amp Miller đầu vào PMOS "
    "vì ở tần số cao tụ Cc nối tắt cực cổng và cực máng của M6, biến M6 thành diode nối xuống VSS nên nhiễu trên VSS truyền thẳng ra VOUT với độ lợi xấp xỉ 1 (0 dB)."
)
add_figure(doc, p_cmrr_psrr, "Hình 13: Đáp ứng tần số của CMRR (trái) và PSRR+ / PSRR− (phải) từ 1 Hz đến 1 GHz (Spectre, NN, 27°C)", width_in=6.55)

add_heading_2(doc, "8.4. Phân tích Nhiễu quy đổi ngõ vào (Noise) và Độ nhạy ổn định theo tụ tải CL")
add_body(
    doc,
    "Mô phỏng Spectre noise từ 1 Hz đến 100 MHz (NN, 27°C) cho mật độ phổ nhiễu quy đổi ngõ vào: 1675.6 nV/√Hz (10 Hz), 515.5 nV/√Hz (100 Hz), "
    "159.9 nV/√Hz (1 kHz), 51.68 nV/√Hz (10 kHz), 21.67 nV/√Hz (100 kHz), 16.01 nV/√Hz (1 MHz) và nền nhiễu nhiệt 15.56 nV/√Hz (10 MHz). "
    "Tần số góc nhiễu 1/f nằm tại fc ≈ 91 kHz và tổng nhiễu tích phân quy đổi ngõ vào trên băng [10 Hz – 10 MHz] đạt 51.92 µVrms."
)

add_styled_table(
    doc,
    ["Linh kiện", "Cơ chế nhiễu", "Tỉ trọng @ 1 kHz", "Tỉ trọng @ 1 MHz", "Tỉ trọng tích phân [10Hz–10MHz]", "Giải thích vật lý"],
    [
        ["M4, M3 (NMOS)", "Flicker (1/f)", "80.77% (42.1 + 38.6)", "8.05%",  "74.37% (38.8 + 35.6)", "Diện tích W·L nhỏ (2×0.4 µm²) & Kf NMOS lớn"],
        ["M2, M1 (PMOS)", "Flicker (1/f)", "18.28% (9.14 + 9.14)", "0.92%",  "17.90% (8.95 + 8.95)", "PMOS có hệ số nhiễu 1/f thấp & W lớn (12 µm)"],
        ["M2, M1 (PMOS)", "Nhiệt (id)",    "0.62%",                "61.41%", "5.18%",                "Chi phối nền nhiễu nhiệt tần số cao (~4kTγ/gm1)"],
        ["M4, M3 (NMOS)", "Nhiệt (id)",    "0.29%",                "29.56%", "2.49%",                "Tỉ lệ theo hệ số gm3/gm1 = 0.653"],
        ["M6, M7, M5, M8","Tổng hợp",      "< 0.04%",              "< 0.06%","< 0.04%",             "Suy giảm mạnh bởi Av1² ≈ 1230× khi quy đổi vào"],
    ],
    col_widths=[1.05, 0.90, 1.15, 0.85, 1.35, 1.55],
    align_center_from=2,
    font_size=8.0
)

add_body(
    doc,
    "Song song đó, khảo sát độ nhạy ổn định khi thay đổi tụ tải CL từ 0.5 pF đến 10 pF (bảng dưới) cho thấy tụ bù Cc = 1 pF duy trì "
    "biên pha cực tốt (65.6°–83.5°) cho mọi tải CL ≤ 2 pF và vẫn bảo toàn độ ổn định (PM > 48°) tới CL = 5 pF. Khi tải tăng lên 10 pF, "
    "cực fp2 dịch xuống thấp làm PM giảm còn 36.85° (nếu ứng dụng yêu cầu tải nặng 10 pF cần tăng Cc lên ~2–2.5 pF hoặc tăng dòng tầng 2)."
)

add_styled_table(
    doc,
    ["Tụ tải CL", "DC Gain (dB)", "UGBW (MHz)", "Phase Margin (°)", "Gain Margin (dB)", "Đánh giá ổn định"],
    [
        ["0.5 pF", "59.62", "47.73", "83.53°", "−35.59", "Rất ổn định (overdamped)"],
        ["1.0 pF", "59.62", "46.34", "76.54°", "−39.03", "Rất ổn định, ít vọt lố"],
        ["2.0 pF (Danh định)", "59.62", "42.71", "65.56°", "−43.24", "Tối ưu tốc độ – ổn định (PM > 60°)"],
        ["5.0 pF", "59.62", "33.83", "48.21°", "−49.74", "Ổn định chấp nhận được (vọt lố tăng)"],
        ["10.0 pF", "59.62", "26.09", "36.85°", "−55.15", "Biên pha thấp — cần tăng Cc nếu tải ≥ 10 pF"],
    ],
    col_widths=[1.25, 0.90, 0.95, 1.05, 1.05, 1.65],
    align_center_from=1,
    font_size=8.2
)
add_figure(doc, p_noise_cl, "Hình 14: Mật độ phổ nhiễu quy đổi ngõ vào (trái) và độ nhạy Phase Margin / UGBW theo tụ tải CL (phải)", width_in=6.55)

add_heading_2(doc, "8.5. Đáp ứng quá độ 5 góc quy trình & Ma trận khảo sát PVT mở rộng (13 góc)")
add_body(
    doc,
    "Để kiểm chứng độ bền vững trước sai lệch chế tạo, biến thiên điện áp nguồn (±10%: 1.08 V – 1.32 V) và dải nhiệt độ công nghiệp "
    "(−40°C đến +85°C), mạch được mô phỏng trên cả 5 góc quy trình (NN, SS, FF, SF, FS) cho Transient bước lớn (0.4 V ↔ 0.8 V) "
    "và đầy đủ 13 tổ hợp PVT cho AC/DC:"
)

add_styled_table(
    doc,
    ["Góc quy trình (27°C)", "SR+ (V/µs)", "SR− (V/µs)", "Overshoot+", "Undershoot−", "ts 1% lên (ns)", "ts 0.1% lên (ns)", "ts 1% xuống (ns)"],
    [
        ["NN (Typical)",   "27.20", "33.25", "8.12%",  "1.23%", "26.6", "37.4", "21.2"],
        ["SS (Slow-Slow)", "24.50", "28.56", "7.35%",  "1.58%", "32.6", "36.3", "26.1"],
        ["FF (Fast-Fast)", "29.69", "38.29", "9.65%",  "1.21%", "23.1", "32.3", "18.4"],
        ["SF (SlowN-FastP)","27.24","34.10", "12.02%", "3.61%", "33.5", "46.9", "23.2"],
        ["FS (FastN-SlowP)","26.79","31.05", "4.97%",  "0.24%", "27.6", "34.3", "17.8"],
    ],
    col_widths=[1.35, 0.78, 0.78, 0.80, 0.85, 0.78, 0.82, 0.80],
    align_center_from=1,
    font_size=8.0
)

add_styled_table(
    doc,
    ["Tổ hợp PVT (Góc / VDD / Nhiệt độ)", "DC Gain (dB)", "UGBW (MHz)", "PM (°)", "GM (dB)", "IDD (µA)", "Công suất (µW)", "Bão hòa"],
    [
        ["NN  / 1.20 V /  27°C (Danh định)", "59.62", "42.71", "65.56", "−43.24", "163.54", "196.25", "8/8"],
        ["SS  / 1.20 V /  27°C",             "59.83", "33.14", "65.20", "−42.06", "161.31", "193.58", "8/8"],
        ["FF  / 1.20 V /  27°C",             "59.50", "52.45", "64.31", "−42.30", "165.50", "198.60", "8/8"],
        ["SF  / 1.20 V /  27°C (PM min)",    "59.44", "44.07", "56.24", "−29.11", "165.49", "198.59", "8/8"],
        ["FS  / 1.20 V /  27°C (PM max)",    "59.38", "38.46", "72.75", "−43.95", "161.32", "193.59", "8/8"],
        ["NN  / 1.20 V / −40°C",             "59.26", "51.92", "70.69", "−42.31", "164.28", "197.14", "8/8"],
        ["NN  / 1.20 V / +85°C",             "59.77", "38.01", "62.07", "−34.79", "163.14", "195.77", "8/8"],
        ["NN  / 1.08 V /  27°C (−10% VDD)",  "59.49", "42.21", "65.53", "−43.01", "162.00", "174.96", "8/8"],
        ["NN  / 1.32 V /  27°C (+10% VDD)",  "59.71", "43.15", "65.62", "−43.37", "164.97", "217.75", "8/8"],
        ["SS  / 1.08 V / +85°C (Worst Slow)","59.60", "28.60", "61.77", "−28.04", "158.91", "171.63", "7/8*"],
        ["SS  / 1.08 V / −40°C",             "59.46", "39.89", "70.72", "−43.38", "160.06", "172.86", "8/8"],
        ["FF  / 1.32 V / −40°C (Worst Fast)","59.11", "63.82", "69.05", "−41.88", "168.42", "222.32", "8/8"],
        ["FF  / 1.32 V / +85°C",             "59.86", "47.61", "61.17", "−35.37", "166.37", "219.61", "8/8"],
    ],
    col_widths=[1.90, 0.72, 0.72, 0.62, 0.68, 0.68, 0.85, 0.62],
    align_center_from=1,
    font_size=7.9
)
add_body(
    doc,
    "Phân tích góc cực trị (*): Qua toàn bộ 13 góc PVT, độ lợi DC cực kỳ bền vững (59.11 – 59.86 dB, biến thiên < 0.75 dB), "
    "UGBW nằm trong khoảng 28.60 – 63.82 MHz và công suất tiêu thụ 171.6 – 222.3 µW. Tại góc chéo SF (NMOS chậm, PMOS nhanh), "
    "gm6 giảm trong khi gm1 tăng làm tỉ số fp2/UGBW hạ nhẹ nên PM thấp nhất đạt 56.24° (tương ứng vọt lố Transient 12.02%, vẫn ổn định an toàn); "
    "ngược lại góc FS đạt PM cao nhất 72.75° (vọt lố chỉ 4.97%). Đáng chú ý, tại góc khắc nghiệt nhất SS / 1.08 V / +85°C với VCM = 0.54 V, "
    "do |VDSAT5| tăng lên 216.2 mV nên M5 vừa chạm mép triode nhẹ khoảng 5.1 mV (|VDS5| = 211.1 mV, ký hiệu 7/8*), song toàn mạch vẫn giữ "
    "độ lợi 59.60 dB, UGBW 28.60 MHz và biên pha 61.77° không hề suy giảm tính ổn định."
)
add_figure(doc, p_pvt_tran, "Hình 15: So sánh đáp ứng sườn lên 5 góc quy trình (trái) và tổng hợp UGBW / Phase Margin trên 13 góc PVT (phải)", width_in=6.55)

# ==============================================================================
# SECTION 9: BẢNG TỔNG HỢP TOÀN DIỆN THÔNG SỐ KỸ THUẬT & KHUYẾN NGHỊ
# ==============================================================================
add_heading_1(doc, "9. Tổng hợp đối chiếu toàn diện thông số thiết kế & Hướng tối ưu")
add_body(
    doc,
    "Bảng tổng kết dưới đây thống kê đầy đủ 16 thông số kỹ thuật đã được kiểm chứng thực tế bằng Cadence Spectre và Assura cho mạch "
    "opamp_2stage (gpdk090 90nm, VDD = 1.2 V, CL = 2 pF, IBIAS = 20 µA):"
)

add_styled_table(
    doc,
    ["Hạng mục thông số", "Điều kiện đo", "Giá trị đo (NN, 27°C)", "Dải biến thiên PVT", "Đánh giá"],
    [
        ["Độ lợi DC vòng hở (Av0)", "AC / Open-Loop", "59.62 dB", "59.11 – 59.86 dB", "Đạt (ổn định < 0.75 dB)"],
        ["Băng thông đơn vị (UGBW)", "AC, CL = 2 pF", "42.71 MHz", "28.60 – 63.82 MHz", "Đạt tốt"],
        ["Biên pha (Phase Margin)", "AC, CL = 2 pF", "65.56°", "56.24° – 72.75°", "Đạt (> 55° mọi PVT)"],
        ["Biên độ lợi (Gain Margin)", "AC, CL = 2 pF", "−43.24 dB", "−28.04 đến −43.95 dB", "Đạt xuất sắc"],
        ["Cực chính / Cực 2 / Điểm không", "Open-Loop PZ", "−49.7 kHz / −83.4 MHz / −482.9 MHz", "—", "Khớp giải tích (< 6%)"],
        ["Công suất tĩnh (Power)", "VDD = 1.2 V, IBIAS = 20 µA", "196.25 µW (163.54 µA)", "171.6 – 222.3 µW", "Công suất thấp"],
        ["Điện áp lệch hệ thống (VOS)", "Unity-Gain, VCM = 0.6 V", "−9.2 µV", "—", "Triệt offset xuất sắc"],
        ["ICMR (8/8 MOS bão hòa)", "DC Sweep Unity-Gain", "0.16 – 0.75 V (Tracking: 0.185–1.185 V)", "—", "Phù hợp VDD = 1.2 V"],
        ["Output Swing (Av ≥ 50 dB / −6 dB)", "Open-Loop DC Sweep", "0.187–1.031 V / 0.213–1.008 V", "—", "Đạt 66–70% VDD"],
        ["CMRR (DC / 1 MHz / 10 MHz)", "AC Common-Mode TB", "66.18 / 66.14 / 62.98 dB", "61.42 – 67.33 dB (DC)", "Bền tần số rộng"],
        ["PSRR+ (DC / 100 kHz / 1 MHz)", "AC VDD Ripple TB", "83.34 / 82.56 / 70.15 dB", "67.05 – 114.39 dB (DC)", "Nén nhiễu VDD tốt"],
        ["PSRR− (DC / 100 kHz / 1 MHz)", "AC VSS Ripple TB", "64.12 / 53.43 / 33.81 dB", "64.00 – 64.22 dB (DC)", "Đặc trưng Miller PMOS"],
        ["Nhiễu quy đổi ngõ vào", "1 kHz / 1 MHz / Tích phân", "159.9 / 16.01 nV/√Hz ; 51.92 µVrms", "fc ≈ 91 kHz", "M3/M4 1/f chiếm 74%"],
        ["Slew Rate (SR+ / SR−)", "Step 0.4 ↔ 0.8 V, CL = 2 pF", "27.20 / 33.25 V/µs", "24.5–29.7 / 28.6–38.3", "Đạt tốt mọi góc"],
        ["Overshoot & Settling (1% / 0.1%)", "Step 0.4 ↔ 0.8 V (lên)", "8.12% ; 26.6 ns / 37.4 ns", "OS: 5.0–12.0% ; ts1%: 23–34 ns", "Nhanh & ổn định"],
        ["Kiểm chứng vật lý Layout", "Assura DRC / LVS", "DRC: 0 lỗi / LVS: Match 100%", "Diện tích 92.0 × 62.5 µm", "Hoàn thiện chuẩn xác"],
    ],
    col_widths=[1.60, 1.35, 1.65, 1.25, 1.00],
    align_center_from=2,
    font_size=7.9
)

add_body(doc, "Từ kết quả phân tích sizing và kiểm chứng 13 góc PVT, ba hướng nâng cấp trực tiếp cho phiên bản kế tiếp (nếu yêu cầu thông số khắt khe hơn) được rút ra cụ thể:", bold_prefix="Khuyến nghị tối ưu cho phiên bản nâng cấp: ", space_after=2)
add_bullet(doc, "Mở rộng dự phòng bão hòa tại góc khắc nghiệt SS/1.08V/85°C: ",
           "Tăng nhẹ bề rộng M8/M5 (ví dụ lên 6 µm / 12 µm giữ nguyên tỉ số 1:2) để giảm |VDSAT5| xuống ~125 mV, đảm bảo 8/8 MOSFET bão hòa tuyệt đối ngay cả ở VDD = 1.08 V, +85°C.")
add_bullet(doc, "Giảm nhiễu 1/f băng thấp (nếu dùng cho cảm biến/âm thanh): ",
           "Tăng chiều dài kênh L của cặp gương tải M3/M4 (từ 400 nm lên 800 nm–1 µm, đồng thời tăng W3,4 tương ứng để giữ nguyên W/L = 5) sẽ giảm đáng kể thành phần nhiễu flicker 74.4% đang chi phối bởi M3/M4.")
add_bullet(doc, "Mô phỏng hậu layout (Post-Layout RCX/QRC) & Layout Common-Centroid: ",
           "Thực hiện trích xuất ký sinh RC (Assura QRC) và áp dụng bố trí đối xứng Common-Centroid kèm dummy fingers cho M1/M2 và M3/M4 nhằm triệt tiêu điện áp lệch ngẫu nhiên (Random Offset) do gradient công nghệ.")

# Save back directly to DOCX_PATH (or fallback if Word holds exclusive write lock)
try:
    doc.save(DOCX_PATH)
    print("APPENDED_SUCCESS:", DOCX_PATH, "NEW_SIZE:", os.path.getsize(DOCX_PATH))
    print(f"PARAGRAPHS: {orig_p_count} -> {len(doc.paragraphs)} | TABLES: {orig_t_count} -> {len(doc.tables)}")
except PermissionError:
    alt_path = os.path.join(BASE, "Bao_Cao_Two_Stage_OpAmp_90nm_UPDATED.docx")
    doc.save(alt_path)
    print("LOCKED_BY_WORD_SAVED_ALT:", alt_path, "NEW_SIZE:", os.path.getsize(alt_path))
    print(f"PARAGRAPHS: {orig_p_count} -> {len(doc.paragraphs)} | TABLES: {orig_t_count} -> {len(doc.tables)}")
