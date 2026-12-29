import os
import sys
from PIL import Image
from docx import Document
from docx.shared import Inches, Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FIGS = os.path.join(BASE, "figures")
SCRATCH = os.path.join(BASE, ".tmp_crops")
os.makedirs(SCRATCH, exist_ok=True)
OUT_DOCX = sys.argv[1] if len(sys.argv) > 1 else os.path.join(BASE, "Bao_Cao_Two_Stage_OpAmp_90nm.docx")

# ------------------------------------------------------------------
# 1. Crop Virtuoso screenshots cleanly around circuit canvases
# ------------------------------------------------------------------
def crop_img(src, dst, box_frac):
    im = Image.open(src)
    w, h = im.size
    l, t, r, b = box_frac
    cropped = im.crop((int(w * l), int(h * t), int(w * r), int(h * b)))
    cropped.save(dst, "PNG")
    return dst

c_sch     = crop_img(os.path.join(FIGS, "shot_sch.png"),      os.path.join(SCRATCH, "mr_sch.png"),      (0.115, 0.165, 0.96, 0.94))
c_sym     = crop_img(os.path.join(FIGS, "shot_sym.png"),      os.path.join(SCRATCH, "mr_sym.png"),      (0.14,  0.20,  0.52, 0.72))
c_tb      = crop_img(os.path.join(FIGS, "shot_tb.png"),       os.path.join(SCRATCH, "mr_tb.png"),       (0.15,  0.19,  0.52, 0.68))
c_tran_tb = crop_img(os.path.join(FIGS, "shot_tran_tb.png"),  os.path.join(SCRATCH, "mr_tran_tb.png"),  (0.22,  0.17,  0.86, 0.94))
c_icmr_tb = crop_img(os.path.join(FIGS, "shot_icmr_tb.png"),  os.path.join(SCRATCH, "mr_icmr_tb.png"),  (0.18,  0.21,  0.50, 0.66))
c_sw_tb   = crop_img(os.path.join(FIGS, "shot_swing_tb.png"), os.path.join(SCRATCH, "mr_swing_tb.png"), (0.18,  0.22,  0.50, 0.66))
c_cmrr_tb = crop_img(os.path.join(FIGS, "shot_cmrr_tb.png"),  os.path.join(SCRATCH, "mr_cmrr_tb.png"),  (0.30,  0.19,  0.84, 0.84))
c_psrr_tb = crop_img(os.path.join(FIGS, "shot_psrr_tb.png"),  os.path.join(SCRATCH, "mr_psrr_tb.png"),  (0.34,  0.19,  0.81, 0.84))
c_lay     = crop_img(os.path.join(FIGS, "shot_lay.png"),      os.path.join(SCRATCH, "mr_lay.png"),      (0.11,  0.19,  0.54, 0.70))

p_bode      = os.path.join(FIGS, "plot_bode_ac.png")
p_tran      = os.path.join(FIGS, "plot_tran_step.png")
p_icmr_sw   = os.path.join(FIGS, "plot_icmr_swing.png")
p_cmrr_psrr = os.path.join(FIGS, "plot_cmrr_psrr.png")
p_noise_cl  = os.path.join(FIGS, "plot_noise_cl.png")
p_pvt_tran  = os.path.join(FIGS, "plot_pvt_tran_corners.png")

# ------------------------------------------------------------------
# 2. Formatting helpers following `my-report-word` skill EXACTLY
#    - H1: UPPERCASE, Bold, Centered, Dark Teal #0E4D64
#    - H2: Bold, Left-aligned, Black #000000
#    - H3: Bold, Left-aligned, Black #000000
#    - Body: Calibri 11pt, Justify, line_spacing 1.3, first-line indent 0.8cm
#    - Figures: Centered, continuous Hình 1..N with caption directly below
#    - Tables: Clean grid borders, centered headers, cantSplit + tblHeader
#    - Footer: Centered page number
#    - NO cover page, NO acknowledgements, NO declaration!
# ------------------------------------------------------------------
TEAL_HEX = "0E4D64"
TEAL     = RGBColor(0x0E, 0x4D, 0x64)
BLACK    = RGBColor(0x00, 0x00, 0x00)
DARK     = RGBColor(0x1A, 0x1A, 0x1A)
GRAY     = RGBColor(0x4A, 0x4A, 0x4A)

def set_cell_shading(cell, fill_hex):
    shading = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    cell._tc.get_or_add_tcPr().append(shading)

def set_table_borders(table, border_color="B8C9D0"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(f'''
        <w:tblBorders {nsdecls("w")}>
            <w:top w:val="single" w:sz="6" w:space="0" w:color="{TEAL_HEX}"/>
            <w:bottom w:val="single" w:sz="6" w:space="0" w:color="{TEAL_HEX}"/>
            <w:left w:val="single" w:sz="4" w:space="0" w:color="{border_color}"/>
            <w:right w:val="single" w:sz="4" w:space="0" w:color="{border_color}"/>
            <w:insideH w:val="single" w:sz="4" w:space="0" w:color="{border_color}"/>
            <w:insideV w:val="single" w:sz="4" w:space="0" w:color="{border_color}"/>
        </w:tblBorders>
    ''')
    tblPr.append(borders)

def add_page_number(run):
    fld1 = parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls('w'))
    instr = parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls('w'))
    fld2 = parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls('w'))
    fld3 = parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls('w'))
    run._r.append(fld1)
    run._r.append(instr)
    run._r.append(fld2)
    run._r.append(fld3)

def add_h1(doc, text, page_break=False):
    if page_break:
        doc.add_page_break()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(12 if not page_break else 4)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text.upper())
    r.font.name = "Calibri"
    r.font.size = Pt(14)
    r.font.bold = True
    r.font.color.rgb = TEAL
    return p

def add_h2(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(9)
    p.paragraph_format.space_after = Pt(4)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(12)
    r.font.bold = True
    r.font.color.rgb = BLACK
    return p

def add_h3(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.color.rgb = BLACK
    return p

def add_h4(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.left_indent = Cm(0.4)
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(11)
    r.font.bold = True
    r.font.italic = True
    r.font.color.rgb = BLACK
    return p

def add_body(doc, text, bold_prefix=None, indent=True, space_after=4):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    if indent:
        p.paragraph_format.first_line_indent = Cm(0.8)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    p.paragraph_format.line_spacing = 1.3
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.font.name = "Calibri"
        rb.font.size = Pt(11)
        rb.font.bold = True
        rb.font.color.rgb = DARK
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(11)
    r.font.color.rgb = DARK
    return p

def add_bullet(doc, text, bold_prefix=None, level=0):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Cm(1.0 + level * 0.5)
    p.paragraph_format.first_line_indent = Cm(-0.35)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2.5)
    p.paragraph_format.line_spacing = 1.3
    rd = p.add_run("- ")
    rd.font.name = "Calibri"
    rd.font.size = Pt(11)
    rd.font.color.rgb = DARK
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.font.name = "Calibri"
        rb.font.size = Pt(11)
        rb.font.bold = True
        rb.font.color.rgb = DARK
    r = p.add_run(text)
    r.font.name = "Calibri"
    r.font.size = Pt(11)
    r.font.color.rgb = DARK
    return p

def add_cmd(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(4)
    pPr = p._p.get_or_add_pPr()
    pPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="EDF4F7"/>'))
    pPr.append(parse_xml(f'<w:pBdr {nsdecls("w")}><w:left w:val="single" w:sz="12" w:space="6" w:color="{TEAL_HEX}"/></w:pBdr>'))
    r = p.add_run(text)
    r.font.name = "Consolas"
    r.font.size = Pt(10)
    r.font.bold = True
    r.font.color.rgb = TEAL
    return p

def add_formula(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after = Pt(4)
    pPr = p._p.get_or_add_pPr()
    pPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="F2F7F9"/>'))
    pPr.append(parse_xml(f'<w:pBdr {nsdecls("w")}><w:left w:val="single" w:sz="12" w:space="6" w:color="{TEAL_HEX}"/></w:pBdr>'))
    r = p.add_run(text)
    r.font.name = "Cambria Math"
    r.font.size = Pt(10.2)
    r.font.bold = True
    r.font.color.rgb = TEAL
    return p

def add_figure(doc, img_path, fig_num, caption_text, width_in=5.8):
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
    rb = pc.add_run(f"Hình {fig_num}: ")
    rb.font.name = "Calibri"
    rb.font.size = Pt(10)
    rb.font.bold = True
    rb.font.italic = True
    rb.font.color.rgb = DARK
    rc = pc.add_run(caption_text)
    rc.font.name = "Calibri"
    rc.font.size = Pt(10)
    rc.font.italic = True
    rc.font.color.rgb = GRAY

def add_two_figures(doc, img1, n1, cap1, w1, img2, n2, cap2, w2):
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
        c.width = Inches(w + 0.15)
        tcPr = c._tc.get_or_add_tcPr()
        tcPr.append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{int((w + 0.15) * 1440)}" w:type="dxa"/>'))
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        p.add_run().add_picture(img, width=Inches(w))
    for c, num, cap in [(c10, n1, cap1), (c11, n2, cap2)]:
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(5)
        rb = p.add_run(f"Hình {num}: ")
        rb.font.name = "Calibri"
        rb.font.size = Pt(9.5)
        rb.font.bold = True
        rb.font.italic = True
        rb.font.color.rgb = DARK
        rc = p.add_run(cap)
        rc.font.name = "Calibri"
        rc.font.size = Pt(9.5)
        rc.font.italic = True
        rc.font.color.rgb = GRAY

def add_table(doc, headers, rows, col_widths=None, align_center_from=1, font_size=9.2):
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
        set_cell_shading(hdr_cells[i], TEAL_HEX)
        hdr_cells[i].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = hdr_cells[i].paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(3)
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(h)
        r.font.name = "Calibri"
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = RGBColor(0xFF, 0xFF, 0xFF)

    for r_idx, row in enumerate(rows):
        cells = tbl.rows[r_idx + 1].cells
        tbl.rows[r_idx + 1]._tr.get_or_add_trPr().append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        bg = "F2F7F9" if r_idx % 2 == 1 else "FFFFFF"
        for c_idx, val in enumerate(row):
            set_cell_shading(cells[c_idx], bg)
            cells[c_idx].vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cells[c_idx].paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if c_idx >= align_center_from else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)
            r = p.add_run(str(val))
            r.font.name = "Calibri"
            r.font.size = Pt(font_size - 0.3)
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
    sp.paragraph_format.space_after = Pt(4)
    return tbl

# ------------------------------------------------------------------
# 3. Build document strictly following `my-report-word` structure
#    (NO cover page, NO acknowledgements, NO declaration; consistent pronoun "em")
# ------------------------------------------------------------------
doc = Document()

for sec in doc.sections:
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.0)
    sec.bottom_margin = Cm(2.0)
    sec.left_margin = Cm(2.2)
    sec.right_margin = Cm(1.8)
    # Centered page number in footer
    ftr = sec.footer.paragraphs[0]
    ftr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_pg = ftr.add_run()
    r_pg.font.name = "Calibri"
    r_pg.font.size = Pt(10)
    r_pg.font.color.rgb = GRAY
    add_page_number(r_pg)

# ==============================================================================
# MỤC LỤC (không đưa Lời cảm ơn và Lời cam đoan vào mục lục)
# ==============================================================================
add_h1(doc, "MỤC LỤC", page_break=False)

toc_items = [
    ("TÓM TẮT", True, 0),
    ("I: TỔNG QUAN.", True, 0),
    ("1: Tổng quan về mạch khuếch đại thuật toán CMOS (CMOS Op-Amp).", False, 1),
    ("2: Tầm quan trọng của thiết kế layout trong công nghiệp vi mạch.", False, 1),
    ("2.1. Layout là bước cuối then chốt trước khi chế tạo.", False, 2),
    ("2.2. Ảnh hưởng trực tiếp đến các yếu tố quan trọng.", False, 2),
    ("2.3. Liên kết giữa thiết kế mạch nguyên lý và chế tạo.", False, 2),
    ("2.4. Tối ưu hoá thông qua EDA.", False, 2),
    ("2.5. Ví dụ thực tiễn.", False, 2),
    ("II: GIỚI THIỆU CHUNG VỀ MẠCH TWO-STAGE MILLER OP-AMP.", True, 0),
    ("1. Giới thiệu chung.", False, 1),
    ("2. Cấu trúc và nguyên lý hoạt động của Two-Stage Miller Op-Amp.", False, 1),
    ("3. Quy trình tính toán kích thước linh kiện (Sizing) và đối chiếu lý thuyết.", False, 1),
    ("4. Bảng chế độ hoạt động và điểm làm việc DC (Operating Point).", False, 1),
    ("III. THỰC HÀNH THIẾT KẾ MẠCH.", True, 0),
    ("1. Sơ đồ mạch nguyên lý (Schematic).", False, 1),
    ("2. Đóng gói (Symbol).", False, 1),
    ("3. Xây dựng hệ thống Testbench và kiểm chứng mô phỏng bằng Spectre.", False, 1),
    ("3.1. Testbench AC/DC vòng hở và phân tích Pole-Zero.", False, 2),
    ("3.2. Testbench quá độ (Transient Unity-Gain) qua 5 góc quy trình.", False, 2),
    ("3.3. Khảo sát ICMR, Offset DC (VOS) và Biên độ ngõ ra (Output Swing).", False, 2),
    ("3.4. Khảo sát CMRR và PSRR+ / PSRR− theo tần số.", False, 2),
    ("3.5. Phân tích Nhiễu (Noise), độ nhạy tụ tải CL và ma trận PVT 13 góc.", False, 2),
    ("4. Thiết kế vật lý (Layout) và kiểm chứng Assura DRC / LVS.", False, 1),
    ("IV: KẾT LUẬN.", True, 0),
    ("1. Kết luận:", False, 1),
    ("2. Những khó khăn trong thời gian làm báo cáo:", False, 1),
    ("TÀI LIỆU THAM KHẢO.", True, 0),
]

for title, is_bold, lvl in toc_items:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(lvl * 0.7)
    p.paragraph_format.space_before = Pt(1.5 if is_bold else 0.5)
    p.paragraph_format.space_after = Pt(1.5 if is_bold else 0.5)
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run(title)
    r.font.name = "Calibri"
    r.font.size = Pt(10.8 if is_bold else 10.2)
    r.font.bold = is_bold
    r.font.color.rgb = TEAL if is_bold else DARK

# ==============================================================================
# TÓM TẮT
# ==============================================================================
add_h1(doc, "TÓM TẮT", page_break=True)
add_body(
    doc,
    "Báo cáo này trình bày chi tiết về thiết kế, tính toán kích thước linh kiện (sizing), mô phỏng kiểm chứng toàn diện "
    "và thiết kế vật lý (layout) mạch khuếch đại thuật toán hai tầng bù tần số Miller (Two-Stage Miller Op-Amp) được phát triển "
    "trên nền công nghệ CMOS công suất thấp gpdk090 (90 nm) bằng bộ công cụ Cadence Virtuoso IC6.1.5, Spectre và Assura. "
    "Mục tiêu chính của báo cáo là nghiên cứu kiến trúc khuếch đại hai tầng đầu vào PMOS, hiện thực hóa đầy đủ các bước từ "
    "phân tích giải tích, vẽ sơ đồ nguyên lý (Schematic), đóng gói khối (Symbol), xây dựng 6 testbench kiểm chứng chuyên sâu "
    "(DC, AC, Pole-Zero, Transient, ICMR, Output Swing, CMRR, PSRR+/PSRR−, Noise, quét tải CL và ma trận 13 góc PVT) cho đến "
    "bố trí layout và kiểm tra sạch DRC/LVS. Thiết kế hướng tới độ lợi cao (59.62 dB), băng thông rộng (42.71 MHz), độ ổn định tốt "
    "(biên pha 65.56°), tiêu thụ điện năng thấp (196.25 µW tại nguồn 1.2 V) và diện tích nhỏ gọn (92.0 × 62.5 µm), đáp ứng tốt "
    "cho các khối mạch tương tự và hỗn hợp như bộ lọc tích cực, bộ chuyển đổi ADC/DAC và mạch khuếch đại đệm tín hiệu trong SoC."
)

# ==============================================================================
# I: TỔNG QUAN.
# ==============================================================================
add_h1(doc, "I: TỔNG QUAN.", page_break=False)

add_h2(doc, "1: Tổng quan về mạch khuếch đại thuật toán CMOS (CMOS Op-Amp).")
add_body(
    doc,
    "Công nghệ CMOS (Complementary Metal-Oxide-Semiconductor) là nền tảng của hầu hết các vi mạch số và tương tự tích hợp "
    "hiện đại do ưu điểm vượt trội về công suất tiêu thụ thấp, mật độ tích hợp cao, khả năng phối hợp linh hoạt trên cùng một đế "
    "silicon và hoạt động ổn định ở các dải tần số rộng. Mạch CMOS sử dụng kết hợp cả hai loại transistor hiệu ứng trường "
    "kim loại–oxit–bán dẫn kênh n (NMOS) và kênh p (PMOS) để thực hiện cả chức năng logic lẫn khuếch đại tín hiệu tương tự."
)
add_body(
    doc,
    "Mạch khuếch đại thuật toán hai tầng bù Miller (Two-Stage Miller Op-Amp) là một trong những khối tương tự cơ bản và phổ biến nhất "
    "trong thiết kế vi mạch CMOS. Tầng đầu tiên khuếch đại vi sai giúp tạo độ lợi điện áp cao và triệt nhiễu đồng pha, trong khi tầng thứ hai "
    "mắc nguồn chung (Common-Source) mở rộng biên độ dao động ngõ ra và tăng khả năng kéo tải, kết hợp tụ bù Miller Cc và điện trở triệt điểm không Rz "
    "để đảm bảo ổn định vòng kín."
)
add_body(doc, "Mạch Two-Stage Miller Op-Amp (cell opamp_2stage) trong báo cáo có 6 chân giao tiếp:", space_after=2)
add_bullet(doc, "2 chân tín hiệu ngõ vào vi sai: VINP (ngõ vào không đảo +) và VINN (ngõ vào đảo −).")
add_bullet(doc, "1 chân dòng phân cực ngoài: IBIAS (cấp dòng chuẩn 20 µA vào gương dòng bias M8).")
add_bullet(doc, "1 chân tín hiệu ngõ ra: VOUT (ngõ ra đơn cực kéo tụ tải CL = 2 pF).")
add_bullet(doc, "2 chân cấp nguồn (input-output): VDD (nguồn dương 1.2 V) và VSS (nguồn chuẩn 0 V / gnd).")

add_h2(doc, "2: Tầm quan trọng của thiết kế layout trong công nghiệp vi mạch.")

add_h3(doc, "2.1. Layout là bước cuối then chốt trước khi chế tạo.")
add_bullet(doc, "Layout (bố trí vật lý) chuyển sơ đồ nguyên lý (schematic) thành các lớp hình học mặt nạ quang khắc (lithography mask) — đây chính là bản thiết kế trực tiếp để chế tạo chip trên phiến silicon.")
add_bullet(doc, "Mọi chi tiết vật lý về hình dạng, chiều rộng/chiều dài kênh transistor, vùng giếng N-well, tiếp điểm thân (well/substrate tap), lớp kim loại, lỗ thông (via), tụ MIM và điện trở poly đều được định nghĩa chính xác trong layout.")

add_h3(doc, "2.2. Ảnh hưởng trực tiếp đến các yếu tố quan trọng.")
add_h4(doc, "a. Hiệu suất mạch (performance)")
add_bullet(doc, "Chiều dài dây dẫn kim loại, điện trở nối tiếp và điện dung ký sinh tại các nút nhạy cảm (như nút ra tầng 1 N2 hoặc nút ngõ ra VOUT) ảnh hưởng trực tiếp tới băng thông đơn vị (UGBW), biên pha (Phase Margin) và tốc độ đáp ứng quá độ (Slew Rate).")
add_bullet(doc, "Bố trí layout hợp lý giúp giảm RC ký sinh, giữ vững độ ổn định và tốc độ hoạt động của mạch tương tự.")

add_h4(doc, "b. Diện tích và chi phí")
add_bullet(doc, "Một layout sắp xếp gọn gàng, tối ưu khoảng trống giúp thu nhỏ diện tích silicon (ví dụ toàn mạch Op-Amp trong thiết kế chỉ chiếm 92.0 × 62.5 µm ≈ 0.00575 mm²), từ đó giảm chi phí chế tạo trên mỗi chip.")
add_bullet(doc, "Trong các hệ thống SoC hiện đại tích hợp hàng trăm khối analog, tiết kiệm diện tích từng micron mang lại lợi thế lớn về mật độ và giá thành.")

add_h4(doc, "c. Công suất tiêu thụ")
add_bullet(doc, "Cách đi dây nguồn VDD/VSS và phân bổ các lớp kim loại ảnh hưởng đến sụt áp IR-drop, dòng rò và điện dung động của mạch.")
add_bullet(doc, "Thiết kế layout tối ưu giúp giảm điện dung ký sinh trên đường tín hiệu, hạn chế tiêu tán công suất động khi chuyển mạch ở tần số cao.")

add_h4(doc, "d. Độ tin cậy và sản xuất hàng loạt")
add_bullet(doc, "Layout bắt buộc phải vượt qua kiểm tra quy tắc thiết kế (DRC) và đối chiếu sơ đồ nguyên lý (LVS) để đảm bảo không xảy ra ngắn mạch, hở mạch hay sai lệch kích thước khi sản xuất hàng loạt.")
add_bullet(doc, "Bố trí đầy đủ tiếp điểm giếng N-well tap và P-sub tap còn giúp ngăn chặn hiện tượng khóa chốt (latch-up); nếu bỏ sót lỗi vật lý, chi phí làm lại mặt nạ (re-spin) sẽ rất tốn kém.")

add_h3(doc, "2.3. Liên kết giữa thiết kế mạch nguyên lý và chế tạo.")
add_bullet(doc, "Dù mạch hoạt động hoàn hảo ở mức schematic, chỉ một sai sót nhỏ trong layout (như thiếu via, sai lớp kim loại hoặc nhầm cực thân của điện trở poly) sẽ khiến chip chế tạo ra không thể hoạt động đúng.")
add_bullet(doc, "Layout đóng vai trò cầu nối trực tiếp giữa kỹ sư thiết kế mạch (design engineer) và dây chuyền chế tạo bán dẫn (foundry).")

add_h3(doc, "2.4. Tối ưu hoá thông qua EDA.")
add_bullet(doc, "Các bộ công cụ EDA chuyên nghiệp như Cadence Virtuoso, Spectre và Assura hỗ trợ đồng bộ từ vẽ schematic, tự động sinh linh kiện theo tham số (Layout XL), đi dây đa lớp cho tới kiểm chứng DRC, LVS và trích xuất ký sinh RCX, rút ngắn đáng kể thời gian hoàn thiện thiết kế (tape-out).")

add_table(
    doc,
    ["Chức năng", "Mô tả"],
    [
        ["DRC (Design Rule Check)", "Kiểm tra xem layout có vi phạm các quy tắc hình học của công nghệ gpdk090 (khoảng cách tối thiểu, bề rộng kim loại, độ chồng lớp, mật độ via...) hay không."],
        ["LVS (Layout Versus Schematic)", "Trích xuất netlist từ layout và so sánh với schematic để đảm bảo khớp 100% về mặt kết nối dây (Net), linh kiện (Device), chân (Pin) và thông số kích thước (Parameter)."],
        ["RCX (Resistance-Capacitance Extraction)", "Trích xuất điện trở và điện dung ký sinh thực tế của dây dẫn và tiếp giáp từ layout để phục vụ mô phỏng hậu layout (post-layout simulation) chính xác hơn."],
    ],
    col_widths=[2.1, 4.4],
    align_center_from=2,
    font_size=9.5
)

add_h3(doc, "2.5. Ví dụ thực tiễn.")
add_bullet(doc, "Trong các chip SoC di động và vi điều khiển hỗn hợp (mixed-signal), khối Op-Amp và bộ đệm tham chiếu chiếm diện tích đáng kể do tụ bù MIM và transistor kênh dài; việc tối ưu cụm layout nhỏ gọn giúp giảm trực tiếp giá thành mỗi wafer.")
add_bullet(doc, "Trong mạch khuếch đại tương tự tốc độ cao, nếu đặt bus tín hiệu Metal3 chạy cắt ngang trực tiếp lên trên tụ bù Miller Cc (mimcap) hoặc không tách đường nhạy cảm N2 khỏi ngõ ra VOUT, hiện tượng xuyên âm (crosstalk) và tụ ký sinh phụ sẽ làm giảm biên pha và gây méo tín hiệu nghiêm trọng.")

# ==============================================================================
# II: GIỚI THIỆU CHUNG VỀ MẠCH TWO-STAGE MILLER OP-AMP.
# ==============================================================================
add_h1(doc, "II: GIỚI THIỆU CHUNG VỀ MẠCH TWO-STAGE MILLER OP-AMP.", page_break=False)

add_h2(doc, "1. Giới thiệu chung.")
add_body(
    doc,
    "Trong báo cáo này, em trình bày thiết kế mạch khuếch đại thuật toán hai tầng bù tần số Miller (Two-Stage Miller Op-Amp) "
    "công suất thấp, băng thông rộng sử dụng công nghệ CMOS trên thư viện PDK gpdk090 (90 nm) của Cadence Virtuoso IC6.1.5, "
    "với điện áp cung cấp VDD = 1.2 V, VSS = 0 V, dòng phân cực chuẩn IBIAS = 20 µA và tụ tải ngõ ra CL = 2 pF."
)
add_body(
    doc,
    "Mạch sử dụng tổng cộng 8 transistor MOSFET (5 PMOS loại pmos1v và 3 NMOS loại nmos1v, tất cả cùng chiều dài kênh L = 400 nm), "
    "1 tụ bù Miller kiểu MIM (mimcap ≈ 1.0 pF) và 1 điện trở triệt điểm không kiểu poly không silicide (resnsnpoly = 1.2 kΩ). "
    "Mục tiêu thiết kế đặt ra là đạt độ lợi DC hở vòng xấp xỉ 60 dB, băng thông đơn vị UGBW ≥ 40 MHz, biên pha ổn định PM > 60°, "
    "tốc độ tăng/giảm Slew Rate > 25 V/µs và tổng công suất tiêu thụ tĩnh dưới 250 µW."
)

add_h2(doc, "2. Cấu trúc và nguyên lý hoạt động của Two-Stage Miller Op-Amp.")
add_body(
    doc,
    "Kiến trúc mạch Two-Stage Miller Op-Amp gồm 4 khối chức năng chính liên kết chặt chẽ với nhau:"
)
add_bullet(doc, "Transistor M8 mắc kiểu diode nhận dòng chuẩn IBIAS = 20 µA từ bên ngoài để tạo điện áp chuẩn VIBIAS = 0.840 V, cấp chung cho cực cổng của nguồn dòng đuôi tầng 1 (M5, tỉ số 2:1 → I5 ≈ 40 µA) và nguồn dòng tải tầng 2 (M7, tỉ số 5:1 → I7 ≈ 100 µA).", bold_prefix="Khối gương dòng phân cực (M8, M5, M7): ")
add_bullet(doc, "Cặp vi sai PMOS M1 (cực cổng nối VINN) và M2 (cực cổng nối VINP) chuyển điện áp vi sai vid = VINP − VINN thành dòng vi sai; cặp gương dòng chủ động M3–M4 chuyển tín hiệu từ vi sai sang đơn cực tại nút N2, cho độ lợi tầng 1 là Av1 = gm1·(ro2 ∥ ro4).", bold_prefix="Tầng khuếch đại vi sai đầu vào PMOS với tải gương dòng NMOS (M1, M2, M3, M4): ")
add_bullet(doc, "Transistor M6 khuếch đại tín hiệu từ nút N2 ra ngõ ra VOUT với tải chủ động M7, cho độ lợi tầng 2 là Av2 = gm6·(ro6 ∥ ro7) và mở rộng biên độ dao động ngõ ra gần sát hai thanh nguồn.", bold_prefix="Tầng khuếch đại thứ hai mắc nguồn chung NMOS (M6, M7): ")
add_bullet(doc, "Tụ Cc nối hồi tiếp từ VOUT về N2 thực hiện hiệu ứng tách cực (pole-splitting), kéo cực chính fp1 xuống thấp và đẩy cực không chính fp2 lên cao. Điện trở Rz nối tiếp với Cc dùng để triệt điểm không bán mặt phẳng phải (RHP zero) và dịch sang bán mặt phẳng trái (LHP).", bold_prefix="Nhánh bù tần số Miller kết hợp điện trở triệt điểm không (Cc, Rz): ")

add_body(doc, "Các phương trình tín hiệu nhỏ đặc trưng cho toàn bộ đặc tính tần số của mạch:", space_after=2)
add_formula(doc, "Av0 = Av1 · Av2 = [ gm1 · (ro2 ∥ ro4) ] · [ gm6 · (ro6 ∥ ro7) ]")
add_formula(doc, "fp1 ≈ 1 / [ 2π · Rout1 · Cc · (1 + Av2) ]    |    UGBW ≈ gm1 / (2π · Cc)")
add_formula(doc, "fp2 ≈ (gm6 · Cc) / [ 2π · (C1·C2 + Cc·C1 + Cc·C2) ]    |    fz = 1 / [ 2π · Cc · (1/gm6 − Rz) ]")

add_body(
    doc,
    "Lý do lựa chọn tầng vào PMOS kết hợp tầng 2 NMOS và chiều dài kênh L = 400 nm: Thứ nhất, trên công nghệ gpdk090 (L = 400 nm), "
    "độ linh động hiệu dụng của NMOS (μnCox ≈ 325.5 µA/V²) cao gấp 1.92 lần PMOS (μpCox ≈ 169.8 µA/V²), nên đặt NMOS ở tầng 2 (M6) "
    "cho hỗ dẫn gm6 rất lớn, đẩy cực không chính fp2 lên cao để tối ưu biên pha. Thứ hai, cặp vi sai đầu vào PMOS có nhiễu 1/f thấp hơn NMOS "
    "và cho phép mức đồng pha vào xuống thấp gần VSS. Thứ ba, chọn L = 400 nm (≈ 4 lần Lmin = 100 nm) giúp giảm mạnh hiệu ứng kênh ngắn (DIBL, CLM), "
    "đưa độ lợi nội tại gm·ro lên 42.6–75.9 V/V để đạt độ lợi tổng gần 60 dB chỉ với 2 tầng đơn giản mà không cần cascode (bảo toàn headroom ở nguồn 1.2 V)."
)

add_h2(doc, "3. Quy trình tính toán kích thước linh kiện (Sizing) và đối chiếu lý thuyết.")
add_body(
    doc,
    "Để định kích thước chính xác trên công nghệ 90 nm (nơi mô hình kênh dài bậc hai đơn giản có sai số lớn do bão hòa vận tốc), "
    "em kết hợp phương pháp giải tích gm/ID với các tham số BSIM3v3 trích xuất trực tiếp từ lệnh dcOpInfo của Cadence Spectre (góc NN, 27°C, VDD = 1.2 V). "
    "Đáng chú ý, do cực nguồn của cặp M1/M2 nằm tại VTAIL = 0.910 V trong khi thân (Bulk) nối VDD = 1.2 V (VSB = 0.29 V), hiệu ứng thân (Body Effect) "
    "làm tăng điện áp ngưỡng |Vth| của M1/M2 từ 0.197 V lên 0.2345 V."
)

add_table(
    doc,
    ["MOS", "W / L", "ID (µA)", "Vth (V)", "VDSAT (V)", "gm (µS)", "gds (µS)", "ro (kΩ)", "gm·ro", "gm/ID", "μCox (µA/V²)", "Cgs/Cgd/Cdb (fF)"],
    [
        ["M8", "4µ / 0.4µ",  "-20.00",  "-0.1972", "-0.1525", "207.4",  "3.646",  "274.3", "56.9", "10.37", "169.7", "21.3 / 2.0 / 1.1"],
        ["M5", "8µ / 0.4µ",  "-39.45",  "-0.1977", "-0.1522", "409.4",  "8.598",  "116.3", "47.6", "10.38", "169.7", "42.6 / 4.1 / 2.3"],
        ["M1", "12µ / 0.4µ", "-19.73",  "-0.2345", "-0.0991", "329.9",  "4.348",  "230.0", "75.9", "16.73", "171.5", "58.4 / 5.8 / 3.1"],
        ["M2", "12µ / 0.4µ", "-19.72",  "-0.2345", "-0.0991", "329.9",  "4.347",  "230.0", "75.9", "16.73", "171.5", "58.4 / 5.8 / 3.0"],
        ["M3", "2µ / 0.4µ",  "+19.73",  "+0.2020", "+0.1544", "215.4",  "5.054",  "197.9", "42.6", "10.92", "325.5", "10.8 / 0.9 / 0.6"],
        ["M4", "2µ / 0.4µ",  "+19.72",  "+0.2020", "+0.1544", "215.4",  "5.055",  "197.8", "42.6", "10.92", "325.5", "10.8 / 0.9 / 0.6"],
        ["M7", "20µ / 0.4µ", "-104.09", "-0.1957", "-0.1536", "1069.1", "16.655", "60.0",  "64.2", "10.27", "169.8", "106.5 / 9.7 / 5.3"],
        ["M6", "10µ / 0.4µ", "+104.09", "+0.1996", "+0.1559", "1120.5", "23.943", "41.8",  "46.8", "10.76", "325.6", "53.7 / 4.4 / 2.9"],
    ],
    col_widths=[0.40, 0.65, 0.54, 0.54, 0.57, 0.50, 0.52, 0.48, 0.43, 0.44, 0.62, 0.92],
    align_center_from=1,
    font_size=7.6
)

add_body(doc, "Trình tự 7 bước tính toán kích thước (Sizing) cụ thể cho toàn bộ linh kiện trong mạch:", space_after=3)

add_bullet(doc, "Để đạt PM > 60° với tải CL = 2 pF, chọn tụ bù Miller Cc ≥ 0.22·CL → lấy Cc = 0.5·CL ≈ 1.0 pF (mimcap 31.6 µm × 31.6 µm, Cthực ≈ 1.01 pF). Vì 1/gm6 = 892.4 Ω, chọn Rz = 1.2 kΩ > 1/gm6 (resnsnpoly segW = 1.5 µm, segL = 18 µm, cực thân B nối VSS) để đẩy điểm không sang LHP tại fz = 1/[2π·Cc·(1/gm6 − Rz)] ≈ −512.4 MHz, tăng thêm khoảng +4.8° biên pha.", bold_prefix="Bước 1 — Tụ bù Cc và điện trở triệt điểm không Rz: ")
add_bullet(doc, "Từ yêu cầu Slew Rate (I5 ≥ SR·Cc), với IBIAS = 20 µA qua diode M8 (4 µm / 0.4 µm, W/L = 10), chọn M5 có tỉ số 2:1 (W5 = 8 µm, W/L = 20) tạo I5 ≈ 40 µA (thực tế 39.45 µA do |VDS5| = 0.290 V < |VDS8| = 0.360 V). Tốc độ lý thuyết SR = I5/Cc ≈ 39.1 V/µs và I7/(CL+Cc) ≈ 34.6 V/µs (mô phỏng đạt SR+ = 27.20 V/µs, SR− = 33.25 V/µs).", bold_prefix="Bước 2 — Dòng đuôi I5 và nhánh gương dòng M8, M5: ")
add_bullet(doc, "Với dòng mỗi nhánh ID1,2 = 19.73 µA, chọn W1,2 = 12 µm (W/L = 30, 6 ngón × 2 µm) đưa cặp vào vùng đảo trung bình (gm/ID = 16.73 V⁻¹, |VDSAT1,2| = 99.1 mV), thu được gm1,2 = 329.9 µS → băng thông lý thuyết 1 cực UGBW = gm1/(2πCc) = 52.0 MHz (Spectre thực tế 42.71 MHz do ảnh hưởng cực fp2 và tụ ký sinh bản đáy mimcap).", bold_prefix="Bước 3 — Cặp vi sai ngõ vào M1, M2: ")
add_bullet(doc, "Chọn W3,4 = 2 µm (W/L = 5, 2 ngón × 1 µm) tạo VGS3,4 = 0.3586 V, VDSAT3,4 = 154.4 mV và gm3,4 = 215.4 µS. Điện dung nút gương N1 rất nhỏ (CN1 ≈ 31 fF) nên cực gương dòng fp,mirror ≈ gm3/(2πCN1) ≈ 1.11 GHz, cao hơn 25 lần UGBW và không gây suy hao pha.", bold_prefix="Bước 4 — Tải gương dòng chủ động M3, M4: ")
add_bullet(doc, "Để triệt tiêu điện áp lệch DC hệ thống (VDS4 = VGS6 = VGS3), kích thước tầng 2 phải thỏa chính xác (W/L)6/(W/L)4 = 2·(W/L)7/(W/L)5. Thiết kế chọn M7 (W7 = 20 µm, W/L = 50 → I7 = 104.09 µA) và M6 (W6 = 10 µm, W/L = 25), cho hai vế đều bằng 5.0 (khớp 100%, giúp VOS chỉ còn −9.2 µV). Với gm6 = 1120.5 µS, C1 ≈ 64.1 fF, C2 ≈ 2.02 pF, cực thứ hai đạt fp2 ≈ 80.7 MHz và biên pha ước tính PM ≈ 90° − atan(42.7/80.7) + atan(42.7/512.4) = 66.9°.", bold_prefix="Bước 5 — Tầng khuếch đại thứ hai M6, M7 và điều kiện triệt Offset hệ thống: ")
add_bullet(doc, "Dải điện áp đồng pha bão hòa tính theo lý thuyết: VIC,min(M1,2) = VGS3 − |Vthp1| = 0.124 V (và M6 ở chế độ unity-gain đòi hỏi VOUT ≥ VDSAT6 = 0.156 V); VIC,max(M5) = VDD − |VDSAT5| − |VSG1| = 1.200 − 0.152 − 0.310 = 0.738 V. Biên độ ngõ ra lý thuyết: VOL ≥ VDSAT6 = 0.156 V và VOH ≤ VDD − |VDSAT7| = 1.046 V.", bold_prefix="Bước 6 — Phân tích dự phòng điện áp (Headroom), ICMR và Output Swing: ")
add_bullet(doc, "Toàn bộ MOSFET được chia nhiều ngón song song (PMOS: fw = 2 µm với 2, 4, 6, 10 ngón; NMOS: fw = 1 µm với 2, 10 ngón) để giảm điện trở cực cổng poly Rg và tối ưu layout. Với độ dài vùng khuếch tán Ldiff = 0.28 µm của gpdk090, các tham số tiếp giáp (editAreaPerim = t) là: PMOS có ad = as = 2 µm × 0.28 µm = 0.56 µm² (560 f), pd = ps = 4.56 µm; NMOS có ad = as = 1 µm × 0.28 µm = 0.28 µm² (280 f), pd = ps = 2.56 µm.", bold_prefix="Bước 7 — Chia ngón (Multi-Finger) và tham số tiếp giáp khuếch tán (ad, as, pd, ps): ")

add_body(doc, "Bảng tổng hợp kích thước linh kiện đã chốt và bảng đối chiếu kết quả tính toán giải tích với mô phỏng Spectre:", space_after=3)

add_table(
    doc,
    ["Linh kiện", "Model (gpdk090)", "Chức năng", "W / L (Fingers)", "Thông số tiếp giáp / Giá trị"],
    [
        ["M8", "pmos1v", "Diode gương dòng bias", "4 µm / 400 nm (2 × 2 µm)", "ad=as=560 f, pd=ps=4.56 µm"],
        ["M5", "pmos1v", "Nguồn dòng đuôi tầng 1", "8 µm / 400 nm (4 × 2 µm)", "ad=as=560 f, pd=ps=4.56 µm"],
        ["M1, M2", "pmos1v", "Cặp vi sai ngõ vào", "12 µm / 400 nm (6 × 2 µm)", "ad=as=560 f, pd=ps=4.56 µm"],
        ["M3, M4", "nmos1v", "Gương dòng tải chủ động", "2 µm / 400 nm (2 × 1 µm)", "ad=as=280 f, pd=ps=2.56 µm"],
        ["M7", "pmos1v", "Nguồn dòng tải tầng 2", "20 µm / 400 nm (10 × 2 µm)", "ad=as=560 f, pd=ps=4.56 µm"],
        ["M6", "nmos1v", "Khuếch đại CS tầng 2", "10 µm / 400 nm (10 × 1 µm)", "ad=as=280 f, pd=ps=2.56 µm"],
        ["Cc", "mimcap", "Tụ bù Miller", "31.6 µm × 31.6 µm", "C ≈ 1.01 pF"],
        ["Rz", "resnsnpoly", "Điện trở triệt điểm không", "segW=1.5 µm, segL=18 µm", "R = 1.2 kΩ (Bulk B → VSS)"],
    ],
    col_widths=[0.75, 0.95, 1.50, 1.65, 1.75],
    align_center_from=1,
    font_size=8.6
)

add_table(
    doc,
    ["Thông số thiết kế", "Biểu thức giải tích", "Tính tay (Lý thuyết)", "Spectre (NN, 27°C)", "Độ khớp / Nhận xét"],
    [
        ["Độ lợi DC vòng hở (Av0)", "gm1(ro2∥ro4)·gm6(ro6∥ro7)", "59.72 dB (968.5×)", "59.62 dB (957.2×)", "Lệch 0.10 dB (~1.1%)"],
        ["Cực chính (fp1)", "1 / [2π·Rout1·Cc·(1+Av2)]", "51.8 kHz", "49.74 kHz (PZ)", "Lệch 4.1% (Cgd6, Cpar)"],
        ["Cực không chính (fp2)", "gm6Cc / [2π(C1C2+CcC1+CcC2)]", "80.7 MHz", "83.39 MHz (PZ)", "Lệch 3.2% — Rất khớp"],
        ["Điểm không bù (fz)", "1 / [2π·Cc·(1/gm6 − Rz)]", "−512.4 MHz (LHP)", "−482.94 MHz (PZ)", "Lệch 5.8% — Đã sang LHP"],
        ["Cực gương (fp,mirror)", "gm3 / (2π · CN1)", "1.11 GHz", "1.072 GHz (PZ)", "Lệch 3.5% (> 25× UGBW)"],
        ["Biên pha (Phase Margin)", "90° − atan(fu/fp2) + atan(fu/|fz|)", "66.9°", "65.56°", "Lệch 1.34° — Rất khớp"],
        ["CMRR tại DC", "2 · gm1 · gm3 · ro5 · Rout1", "64.91 dB", "66.18 dB", "Lệch 1.27 dB"],
        ["ICMR (8/8 MOS bão hòa)", "[VDSAT6 ; VDD−|VDSAT5|−|VSG1|]", "0.156 – 0.738 V", "0.160 – 0.750 V", "Lệch < 15 mV"],
        ["Output Swing tuyến tính", "[VDSAT6 ; VDD − |VDSAT7|]", "0.156 – 1.046 V", "0.187 – 1.031 V (≥50 dB)", "Khớp biên bão hòa M6/M7"],
        ["Dòng tĩnh tổng (IDD)", "I8 + I5 + I7", "160.0 µA", "163.54 µA", "Lệch 2.2% (CLM ở M7)"],
        ["Offset hệ thống (VOS)", "(W/L)6/(W/L)4 = 2(W/L)7/(W/L)5", "≈ 0 mV", "−0.0092 mV (−9.2 µV)", "Triệt offset xuất sắc"],
    ],
    col_widths=[1.40, 1.75, 1.15, 1.25, 1.05],
    align_center_from=2,
    font_size=8.1
)

add_h2(doc, "4. Bảng chế độ hoạt động và điểm làm việc DC (Operating Point).")
add_body(
    doc,
    "Thay cho bảng sự thật ở mạch số, với mạch khuếch đại tương tự, bảng chế độ làm việc DC tại điểm cân bằng (VINP = VINN = 0.6 V, "
    "VDD = 1.2 V, IBIAS = 20 µA, góc NN, 27°C) là cơ sở cốt lõi để xác nhận toàn bộ 8/8 transistor đều nằm vững trong vùng bão hòa (Region = 2). "
    "Điện áp các nút đo được: VOUT = 0.6000 V, VN1 = 0.3586 V, VN2 = 0.3583 V, VTAIL = 0.9100 V, VIBIAS = 0.8400 V; dòng tổng IDD = 163.54 µA, "
    "công suất tiêu thụ tĩnh P = 196.25 µW."
)

add_table(
    doc,
    ["Transistor", "Vùng hoạt động", "ID (µA)", "VGS (V)", "VDS (V)", "VDSAT (V)", "Dự phòng |VDS|−|VDSAT| (mV)"],
    [
        ["M8", "Region 2 (Bão hòa)", "-20.00",  "-0.3600", "-0.3600", "-0.1525", "207.5 mV"],
        ["M5", "Region 2 (Bão hòa)", "-39.45",  "-0.3600", "-0.2900", "-0.1522", "137.8 mV"],
        ["M1", "Region 2 (Bão hòa)", "-19.73",  "-0.3100", "-0.5514", "-0.0991", "452.3 mV"],
        ["M2", "Region 2 (Bão hòa)", "-19.72",  "-0.3100", "-0.5518", "-0.0991", "452.7 mV"],
        ["M3", "Region 2 (Bão hòa)", "+19.73",  "+0.3586", "+0.3586", "+0.1544", "204.2 mV"],
        ["M4", "Region 2 (Bão hòa)", "+19.72",  "+0.3586", "+0.3583", "+0.1544", "203.9 mV"],
        ["M7", "Region 2 (Bão hòa)", "-104.09", "-0.3600", "-0.6000", "-0.1536", "446.4 mV"],
        ["M6", "Region 2 (Bão hòa)", "+104.09", "+0.3583", "+0.6000", "+0.1559", "444.1 mV"],
    ],
    col_widths=[0.75, 1.35, 0.72, 0.75, 0.75, 0.80, 1.48],
    align_center_from=1,
    font_size=8.6
)

# ==============================================================================
# III. THỰC HÀNH THIẾT KẾ MẠCH.
# ==============================================================================
add_h1(doc, "III. THỰC HÀNH THIẾT KẾ MẠCH.", page_break=True)

add_h2(doc, "1. Sơ đồ mạch nguyên lý (Schematic).")
add_body(
    doc,
    "Sử dụng phần mềm Cadence Virtuoso Schematic Editor trên thư viện công nghệ gpdk090 (thư viện thiết kế OpAmp_90nm, cell opamp_2stage), "
    "em xây dựng sơ đồ mạch nguyên lý với đầy đủ 8 MOSFET (L = 400 nm), tụ bù Miller Cc (mimcap) và điện trở triệt điểm không Rz (resnsnpoly, "
    "cực thân B nối trực tiếp xuống thanh VSS). Toàn bộ đường dây được nối trực giao rõ ràng, phân tách rành mạch thanh nguồn VDD ở trên, "
    "thanh VSS ở dưới, đủ 6 chân I/O (VINP, VINN, IBIAS, VOUT, VDD, VSS) và vượt qua kiểm tra Check and Save (schCheck) với 0 lỗi, 0 cảnh báo."
)
add_figure(doc, c_sch, 1, "Sơ đồ mạch nguyên lý opamp_2stage thiết kế trên Cadence Virtuoso (gpdk090).", width_in=5.5)

add_h2(doc, "2. Đóng gói (Symbol).")
add_body(
    doc,
    "Cadence Virtuoso hỗ trợ đóng gói sơ đồ nguyên lý thành khối ký hiệu chuẩn (Symbol) nhằm thuận tiện tái sử dụng cho nhiều "
    "testbench mô phỏng khác nhau. Từ cửa sổ Schematic của opamp_2stage, em thực hiện theo đường dẫn:"
)
add_cmd(doc, "Create => Cellview => From Cellview => đóng gói")
add_body(
    doc,
    "Sau đó em hiệu chỉnh lại hình tam giác khuếch đại thuật toán chuẩn công nghiệp với ký hiệu (+)/(−) cho hai ngõ vào vi sai VINP/VINN, "
    "ngõ ra VOUT ở đỉnh phải, nguồn VDD ở trên, VSS ở dưới và chân IBIAS ở cạnh dưới trái."
)
add_figure(doc, c_sym, 2, "Khối ký hiệu (Symbol) chuẩn 6 chân của opamp_2stage sau khi đóng gói.", width_in=3.0)

add_h2(doc, "3. Xây dựng hệ thống Testbench và kiểm chứng mô phỏng bằng Spectre.")
add_body(
    doc,
    "Sau khi đóng gói symbol, em xây dựng tổng cộng 6 testbench chuyên biệt trong thư viện OpAmp_90nm (tất cả đều nối dây trực giao, "
    "0 lỗi schCheck) và chạy mô phỏng trực tiếp bằng bộ giải Spectre với model gốc gpdk090.scs để đánh giá đầy đủ đặc tính tĩnh, "
    "đặc tính tần số, quá độ, nhiễu và độ bền vững qua 13 góc PVT."
)

add_h3(doc, "3.1. Testbench AC/DC vòng hở và phân tích Pole-Zero.")
add_body(
    doc,
    "Testbench opamp_2stage_tb (Hình 3) sử dụng mạch vòng hồi tiếp DC qua cuộn cảm lý tưởng L0 = 1 GH (ngắn mạch ở DC giúp tự động "
    "cân bằng VOUT = 0.6 V, hở mạch hoàn toàn ở AC) và tụ thoát C0 = 1 GF, cấp nguồn VDD = 1.2 V, IBIAS = 20 µA, VINP = 0.6 V DC + 1 V AC, "
    "tải CL = 2 pF. Biểu đồ Bode mô phỏng từ 1 Hz đến 10 GHz qua 3 góc NN, SS, FF được trình bày ở Hình 4."
)
add_figure(doc, c_tb, 3, "Testbench mô phỏng AC/DC vòng hở sử dụng symbol (opamp_2stage_tb).", width_in=3.8)
add_figure(doc, p_bode, 4, "Biểu đồ Bode (Độ lợi & Pha) hở vòng mô phỏng bằng Spectre ở 3 góc NN, SS, FF.", width_in=5.8)

add_table(
    doc,
    ["Góc quy trình (27°C, VDD = 1.2 V)", "DC Gain (dB)", "UGBW (MHz)", "Phase Margin (°)", "Gain Margin (dB)"],
    [
        ["NN (Typical)", "59.62", "42.71", "65.56", "−43.24"],
        ["SS (Slow-Slow)", "59.83", "33.14", "65.20", "−42.06"],
        ["FF (Fast-Fast)", "59.50", "52.45", "64.31", "−42.30"],
    ],
    col_widths=[2.1, 1.1, 1.1, 1.15, 1.15],
    align_center_from=1,
    font_size=9.0
)

add_body(
    doc,
    "Để trích xuất các điểm cực – điểm không nội tại của Op-Amp mà không bị nhiễu bởi cực phụ tần số siêu thấp của L0/C0, "
    "em chạy phân tích Pole-Zero (pz) vòng hở thực trên testbench opamp_2stage_swing_tb tại điểm cân bằng chính xác vid = +9.2 µV "
    "(VOUT = 0.6000 V, xác nhận AC trùng khớp 100%: 59.62 dB / 42.71 MHz / 65.56°):"
)
add_table(
    doc,
    ["Cực / Điểm không (Spectre PZ)", "Tần số thực", "Vị trí mặt phẳng s", "Ý nghĩa vật lý trong mạch"],
    [
        ["Pole_1 (Cực chính fp1)", "−49.74 kHz", "LHP (Thực)", "Nút ra tầng 1 (N2) nhân hệ số Miller Cc·(1 + Av2)"],
        ["Pole_2 (Cực không chính fp2)", "−83.39 MHz", "LHP (Thực)", "Nút ra tầng 2 (VOUT) kéo tải CL = 2 pF (~1.95× UGBW)"],
        ["Pole_3 / Zero_1 (Doublet)", "−180.7 / −166.3 MHz", "LHP (Thực)", "Cặp cực–không ký sinh nhánh phân bố của mimcap và Rz"],
        ["Zero_2 (Điểm không bù fz)", "−482.94 MHz", "LHP (Thực)", "Đã chuyển từ RHP sang LHP nhờ Rz = 1.2 kΩ > 1/gm6"],
        ["Pole_5 (Cực gương fp,mirror)", "−1.072 GHz", "LHP (Thực)", "Nút gương dòng N1 (M3/M4), cao hơn 25× UGBW"],
    ],
    col_widths=[1.65, 1.25, 1.10, 2.60],
    align_center_from=1,
    font_size=8.4
)

add_h3(doc, "3.2. Testbench quá độ (Transient Unity-Gain) qua 5 góc quy trình.")
add_body(
    doc,
    "Testbench opamp_2stage_tran_tb (Hình 5) mắc Op-Amp theo cấu hình bộ đệm hệ số khuếch đại bằng 1 (nối trực tiếp VOUT về VINN), "
    "cấp nguồn xung vuông vpulse tại VINP biến thiên từ 0.4 V đến 0.8 V (td = 200 ns, tr = tf = 1 ns, pw = 1 µs, chu kỳ 2 µs) với tải CL = 2 pF. "
    "Hình 6 minh họa đáp ứng quá độ toàn chu kỳ và phóng to sườn lên tại góc NN: điện áp ngõ ra xác lập chuẩn xác tại 0.4001 V và 0.8001 V, "
    "độ vọt lố Overshoot = 8.12% (Vmax = 0.8325 V), tốc độ tăng SR+ = 27.20 V/µs, tốc độ giảm SR− = 33.25 V/µs và thời gian xác lập 1% chỉ 26.6 ns."
)
add_figure(doc, c_tran_tb, 5, "Testbench Transient Unity-Gain sử dụng symbol (opamp_2stage_tran_tb).", width_in=3.8)
add_figure(doc, p_tran, 6, "Đáp ứng quá độ toàn chu kỳ (trái) và phóng to sườn lên (phải) ở góc NN, 27°C.", width_in=5.8)

add_table(
    doc,
    ["Góc quy trình (27°C)", "SR+ (V/µs)", "SR− (V/µs)", "Overshoot+", "Undershoot−", "ts 1% lên (ns)", "ts 0.1% lên (ns)", "ts 1% xuống (ns)"],
    [
        ["NN (Typical)",    "27.20", "33.25", "8.12%",  "1.23%", "26.6", "37.4", "21.2"],
        ["SS (Slow-Slow)",  "24.50", "28.56", "7.35%",  "1.58%", "32.6", "36.3", "26.1"],
        ["FF (Fast-Fast)",  "29.69", "38.29", "9.65%",  "1.21%", "23.1", "32.3", "18.4"],
        ["SF (SlowN-FastP)","27.24", "34.10", "12.02%", "3.61%", "33.5", "46.9", "23.2"],
        ["FS (FastN-SlowP)","26.79", "31.05", "4.97%",  "0.24%", "27.6", "34.3", "17.8"],
    ],
    col_widths=[1.30, 0.72, 0.72, 0.78, 0.82, 0.75, 0.78, 0.73],
    align_center_from=1,
    font_size=8.1
)

add_h3(doc, "3.3. Khảo sát ICMR, Offset DC (VOS) và Biên độ ngõ ra (Output Swing).")
add_body(
    doc,
    "Testbench opamp_2stage_icmr_tb (Hình 7) quét điện áp đồng pha VCM từ 0 V đến 1.2 V ở cấu hình unity-gain, đồng thời kiểm tra "
    "trạng thái bão hòa của cả 8 MOSFET tại từng mức VCM; testbench opamp_2stage_swing_tb (Hình 8) quét điện áp vi sai vòng hở "
    "vid ∈ [−5 mV, +5 mV] quanh 0.6 V để xác định biên độ dao động ngõ ra và độ lợi vi sai lớn."
)
add_two_figures(
    doc,
    c_icmr_tb, 7, "Testbench đo ICMR & Offset (opamp_2stage_icmr_tb).", 3.1,
    c_sw_tb,   8, "Testbench đo Output Swing & PZ vòng hở (opamp_2stage_swing_tb).", 3.1
)
add_body(
    doc,
    "Kết quả (Hình 9 và bảng dưới): Trong khoảng VCM ∈ [0.16 V, 0.75 V], cả 8/8 MOSFET hoạt động chặt chẽ trong vùng bão hòa (khớp sát lý thuyết "
    "0.156–0.738 V); ngoài 0.75 V, M5 vào triode nhẹ nhưng mạch vẫn duy trì độ bám tuyến tính dVOUT/dVIN ≥ 0.99 kéo dài tới 1.185 V "
    "(tổng dải bám 0.185–1.185 V = 83.3% VDD). Tại VCM = 0.6 V, điện áp lệch hệ thống chỉ VOS = −9.2 µV. Về biên độ ngõ ra vòng hở, "
    "dải tuyến tính giữ độ lợi ≥ 53.6 dB (−6 dB so với đỉnh 59.64 dB) đạt [0.2133 V, 1.0079 V] (0.795 Vpp = 66.2% VDD), và dải giữ Av ≥ 50 dB "
    "đạt [0.1872 V, 1.0312 V] (0.844 Vpp = 70.3% VDD)."
)
add_table(
    doc,
    ["VCM (V)", "VOUT (V)", "M8", "M5", "M1", "M2", "M3", "M4", "M7", "M6", "Trạng thái vùng làm việc"],
    [
        ["0.05", "0.0916", "Sat", "Sat", "Tri", "Tri", "Sat", "Sat", "Sat", "Tri", "Dưới ngưỡng — M1, M2, M6 vào triode"],
        ["0.15", "0.1513", "Sat", "Sat", "Sat", "Sat", "Sat", "Sat", "Sat", "Tri", "Biên dưới — M6 chạm VDSAT6 (0.156 V)"],
        ["0.20", "0.2004", "Sat", "Sat", "Sat", "Sat", "Sat", "Sat", "Sat", "Sat", "8/8 MOSFET bão hòa hoàn toàn"],
        ["0.60", "0.6000", "Sat", "Sat", "Sat", "Sat", "Sat", "Sat", "Sat", "Sat", "Điểm danh định (VOS = −9.2 µV)"],
        ["0.75", "0.7500", "Sat", "Sat", "Sat", "Sat", "Sat", "Sat", "Sat", "Sat", "Biên trên 8/8 bão hòa (khớp 0.738 V)"],
        ["0.80", "0.8001", "Sat", "Tri", "Sat", "Sat", "Sat", "Sat", "Sat", "Sat", "M5 triode nhẹ; VOUT vẫn bám > 0.99"],
    ],
    col_widths=[0.52, 0.60, 0.35, 0.35, 0.35, 0.35, 0.35, 0.35, 0.35, 0.35, 2.68],
    align_center_from=0,
    font_size=8.0
)
add_figure(doc, p_icmr_sw, 9, "Đường đặc tuyến ICMR Unity-Gain (trái) và Output Swing cùng độ lợi vòng hở (phải) ở góc NN, 27°C.", width_in=6.2)

add_h3(doc, "3.4. Khảo sát CMRR và PSRR+ / PSRR− theo tần số.")
add_body(
    doc,
    "Trong testbench opamp_2stage_cmrr_tb (Hình 10), tụ Ccm = 1 GF nối ngắn mạch AC giữa VINP và VINN để tạo kích thích đồng pha thuần túy "
    "(vinp = vinn = 1 VAC), còn cuộn cảm L0 = 1 GH duy trì hồi tiếp DC cân bằng VOUT = 0.6 V, cho phép đo trực tiếp Acm(f) và tính "
    "CMRR(f) = |Adm(f)/Acm(f)|. Tương tự, testbench opamp_2stage_psrr_tb (Hình 11) ghép nguồn gợn AC 1 V riêng rẽ vào VDD (V_VDD) và VSS (V_VSS) "
    "để đo PSRR+(f) và PSRR−(f) từ 1 Hz đến 1 GHz."
)
add_two_figures(
    doc,
    c_cmrr_tb, 10, "Testbench đo CMRR (opamp_2stage_cmrr_tb).", 3.1,
    c_psrr_tb, 11, "Testbench đo PSRR+/PSRR−, CL & PVT (opamp_2stage_psrr_tb).", 3.1
)
add_table(
    doc,
    ["Thông số (dB)", "1 Hz (DC)", "1 kHz", "100 kHz", "1 MHz", "10 MHz", "Góc SS (DC/100k)", "Góc FF (DC/100k)"],
    [
        ["CMRR (|Adm/Acm|)",  "66.18", "66.18", "66.18", "66.14", "62.98", "61.42 / 61.42", "67.33 / 67.33"],
        ["PSRR+ (Nhiễu VDD)", "83.34", "83.34", "82.56", "70.15", "49.85", "67.05 / 67.01", "114.39 / 92.50"],
        ["PSRR− (Nhiễu VSS)", "64.12", "64.12", "53.43", "33.81", "13.82", "64.22 / 51.34", "64.00 / 55.09"],
    ],
    col_widths=[1.30, 0.70, 0.60, 0.70, 0.65, 0.65, 1.00, 1.00],
    align_center_from=1,
    font_size=8.2
)
add_body(
    doc,
    "CMRR duy trì phẳng ở 66.18 dB từ DC đến trên 1 MHz nhờ trở kháng ra lớn của nguồn dòng đuôi M5 (ro5 = 116.3 kΩ). "
    "PSRR+ đạt rất cao (83.34 dB tại DC, 70.15 dB tại 1 MHz), trong khi PSRR− đạt 64.12 dB ở DC nhưng giảm −20 dB/decade ngay sau "
    "cực chính fp1 ≈ 50 kHz — đây là đặc tính vật lý kinh điển của Op-Amp Miller đầu vào PMOS vì tụ Cc nối tắt cực cổng và cực máng của M6 "
    "ở tần số cao, khiến gợn nhiễu trên VSS truyền thẳng ra ngõ ra VOUT (Hình 12)."
)
add_figure(doc, p_cmrr_psrr, 12, "Đáp ứng tần số của CMRR (trái) và PSRR+ / PSRR− (phải) từ 1 Hz đến 1 GHz (Spectre, NN).", width_in=6.2)

add_h3(doc, "3.5. Phân tích Nhiễu (Noise), độ nhạy tụ tải CL và ma trận PVT 13 góc.")
add_body(
    doc,
    "Mô phỏng Spectre noise từ 1 Hz đến 100 MHz (NN, 27°C) cho mật độ phổ nhiễu quy đổi ngõ vào: 1675.6 nV/√Hz (10 Hz), 159.9 nV/√Hz (1 kHz), "
    "21.67 nV/√Hz (100 kHz), 16.01 nV/√Hz (1 MHz) và nền nhiễu nhiệt 15.56 nV/√Hz (10 MHz), với tần số góc 1/f tại fc ≈ 91 kHz và tổng nhiễu tích phân "
    "[10 Hz – 10 MHz] bằng 51.92 µVrms. Bảng phân rã nguồn nhiễu bên dưới cho thấy nhiễu 1/f của cặp gương tải NMOS M3/M4 chiếm 74.37% tổng nhiễu tích phân "
    "(do diện tích cổng nhỏ 2 × 0.4 µm²), còn cặp vào PMOS M1/M2 chi phối nền nhiễu nhiệt ở 1 MHz (61.41%); tầng 2 M6/M7 đóng góp dưới 0.04% vì đã bị suy giảm bởi Av1²."
)
add_table(
    doc,
    ["Linh kiện", "Cơ chế nhiễu", "Tỉ trọng @ 1 kHz", "Tỉ trọng @ 1 MHz", "Tích phân [10Hz–10MHz]", "Giải thích vật lý"],
    [
        ["M4, M3 (NMOS)", "Flicker (1/f)", "80.77%", "8.05%",  "74.37%", "Diện tích W·L nhỏ & hệ số Kf NMOS lớn"],
        ["M2, M1 (PMOS)", "Flicker (1/f)", "18.28%", "0.92%",  "17.90%", "PMOS có nhiễu 1/f thấp & W lớn (12 µm)"],
        ["M2, M1 (PMOS)", "Nhiệt (id)",    "0.62%",  "61.41%", "5.18%",  "Chi phối nền nhiễu nhiệt (~4kTγ/gm1)"],
        ["M4, M3 (NMOS)", "Nhiệt (id)",    "0.29%",  "29.56%", "2.49%",  "Tỉ lệ theo hệ số gm3/gm1 = 0.653"],
        ["M6, M7, M5, M8","Tổng hợp",      "< 0.04%","< 0.06%","< 0.04%","Suy giảm bởi Av1² ≈ 1230× khi quy đổi vào"],
    ],
    col_widths=[1.05, 0.90, 0.90, 0.90, 1.15, 1.70],
    align_center_from=2,
    font_size=8.1
)

add_body(
    doc,
    "Khảo sát độ nhạy theo tụ tải CL từ 0.5 pF đến 10 pF (Hình 13 phải) cho thấy mạch giữ biên pha rất an toàn từ 83.53° (0.5 pF) đến "
    "65.56° (2 pF danh định) và vẫn ổn định tại 5 pF (PM = 48.21°); khi tải tăng tới 10 pF, cực fp2 hạ thấp làm PM còn 36.85° (nên tăng Cc nếu cần kéo tải nặng ≥ 10 pF)."
)
add_table(
    doc,
    ["Tụ tải CL", "DC Gain (dB)", "UGBW (MHz)", "Phase Margin (°)", "Gain Margin (dB)", "Đánh giá ổn định"],
    [
        ["0.5 pF", "59.62", "47.73", "83.53°", "−35.59", "Rất ổn định (overdamped)"],
        ["1.0 pF", "59.62", "46.34", "76.54°", "−39.03", "Rất ổn định, ít vọt lố"],
        ["2.0 pF (Danh định)", "59.62", "42.71", "65.56°", "−43.24", "Tối ưu tốc độ – ổn định (PM > 60°)"],
        ["5.0 pF", "59.62", "33.83", "48.21°", "−49.74", "Ổn định chấp nhận được"],
        ["10.0 pF", "59.62", "26.09", "36.85°", "−55.15", "Biên pha thấp — cần tăng Cc nếu tải ≥ 10 pF"],
    ],
    col_widths=[1.20, 0.85, 0.90, 1.00, 1.00, 1.65],
    align_center_from=1,
    font_size=8.2
)
add_figure(doc, p_noise_cl, 13, "Mật độ phổ nhiễu quy đổi ngõ vào (trái) và độ nhạy ổn định theo tụ tải CL (phải) ở góc NN, 27°C.", width_in=6.2)

add_body(
    doc,
    "Cuối cùng, mạch được kiểm chứng trên đầy đủ 13 tổ hợp góc PVT (5 góc quy trình NN/SS/FF/SF/FS × biến thiên nguồn ±10%: 1.08–1.32 V × "
    "dải nhiệt độ công nghiệp −40°C đến +85°C). Trên toàn bộ 13 góc (bảng dưới và Hình 14), độ lợi DC rất bền vững (59.11–59.86 dB, biến thiên < 0.75 dB), "
    "UGBW nằm trong khoảng 28.60–63.82 MHz, biên pha PM luôn vượt 56° (thấp nhất 56.24° tại góc chéo SF ứng với vọt lố 12.02%, cao nhất 72.75° tại FS ứng với vọt lố 4.97%) "
    "và công suất từ 171.6 đến 222.3 µW. Riêng tại góc cực trị nhất SS / 1.08 V / +85°C (VCM = 0.54 V), nguồn dòng đuôi M5 chạm mép triode nhẹ khoảng 5.1 mV "
    "(|VDS5| = 211.1 mV so với |VDSAT5| = 216.2 mV, ký hiệu 7/8*), nhưng mạch vẫn duy trì độ lợi 59.60 dB và biên pha 61.77° hoàn toàn ổn định."
)
add_table(
    doc,
    ["Tổ hợp PVT (Góc / VDD / Nhiệt độ)", "DC Gain (dB)", "UGBW (MHz)", "PM (°)", "GM (dB)", "IDD (µA)", "Power (µW)", "Bão hòa"],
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
    col_widths=[1.85, 0.70, 0.70, 0.60, 0.65, 0.65, 0.80, 0.65],
    align_center_from=1,
    font_size=7.9
)
add_figure(doc, p_pvt_tran, 14, "Đáp ứng quá độ sườn lên 5 góc quy trình (trái) và tổng hợp UGBW / Phase Margin trên 13 góc PVT (phải).", width_in=6.2)

add_h2(doc, "4. Thiết kế vật lý (Layout) và kiểm chứng Assura DRC / LVS.")
add_body(doc, "Thiết kế layout dựa trên sơ đồ nguyên lý opamp_2stage với các tiêu chí chặt chẽ:", space_after=2)
add_bullet(doc, "Sử dụng công nghệ CMOS gpdk090 (90 nm), đồng bộ kích thước multi-finger và tiếp giáp khuếch tán với schematic.")
add_bullet(doc, "Bố trí hàng PMOS (M8, M5, M1, M2, M7) chung một giếng N-well kèm 5 tiếp điểm M1_NWELL nối thanh VDD; hàng NMOS (M3, M4, M6) đặt phía dưới kèm 4 tiếp điểm M1_PSUB nối thanh VSS.")
add_bullet(doc, "Đặt điện trở Rz (resnsnpoly) phía trên bên phải và tách biệt hoàn toàn tụ Miller Cc (mimcap 31.6 × 31.6 µm) ở góc dưới bên phải để tránh xuyên nhiễu và ngắn mạch với bus Metal3; định tuyến gọn bằng 3 lớp kim loại (Metal1–Metal3) trong khung prBoundary kích thước 92.0 × 62.5 µm.")
add_bullet(doc, "Tuân thủ nghiêm ngặt toàn bộ quy tắc thiết kế (Assura DRC) và khớp 100% kết nối/tham số với schematic (Assura LVS).")

add_body(doc, "Từ cửa sổ mạch nguyên lý, chuyển sang môi trường thiết kế vật lý theo đường dẫn:", space_after=2)
add_cmd(doc, "Launch => Layout XL => setup các chế độ => thiết kế")

add_figure(doc, c_lay, 15, "Layout hoàn chỉnh của mạch opamp_2stage (92.0 × 62.5 µm) trên Virtuoso Layout Suite.", width_in=4.0)

add_body(
    doc,
    "Sau khi hoàn thiện đi dây và nhãn chân, em tiến hành chạy kiểm chứng vật lý bằng công cụ Assura 4.1 với bộ luật chuẩn "
    "của PDK gpdk090 (drc.rul, extract.rul, compare.rul). Kết quả xác minh đạt sạch tuyệt đối ở cả hai bước DRC và LVS:"
)
add_table(
    doc,
    ["Hạng mục kiểm chứng", "Bộ luật tham chiếu (gpdk090)", "Kết quả", "Chi tiết kiểm tra"],
    [
        ["Assura DRC", "gpdk090/assura/drc.rul", "PASS (0 lỗi)", "Kiểm tra toàn bộ 6.800 luật; file opamp_drc.err = 0 byte"],
        ["Assura LVS", "extract.rul + compare.rul", "MATCH 100%", "0 lỗi Net, 0 lỗi Device, 0 lỗi Pin, 0 lỗi Parameter"],
        ["Assura RCX / QRC", "av_extracted (hậu layout)", "Hướng tiếp theo", "Đã sẵn sàng cho bước trích xuất RC ký sinh và mô phỏng hậu layout"],
    ],
    col_widths=[1.45, 1.65, 1.15, 2.35],
    align_center_from=2,
    font_size=8.6
)

# ==============================================================================
# IV: KẾT LUẬN.
# ==============================================================================
add_h1(doc, "IV: KẾT LUẬN.", page_break=True)

add_h2(doc, "1. Kết luận:")
add_body(
    doc,
    "Báo cáo đã trình bày trọn vẹn quy trình thiết kế mạch khuếch đại thuật toán hai tầng bù tần số Miller (Two-Stage Miller Op-Amp) "
    "trên công nghệ CMOS 90 nm (gpdk090) từ phân tích kiến trúc, tính toán sizing giải tích kết hợp gm/ID, xây dựng mạch nguyên lý (Schematic), "
    "đóng gói (Symbol), thiết lập 6 testbench mô phỏng chuyên sâu bằng Spectre cho tới hoàn thiện layout vật lý và kiểm chứng sạch Assura DRC/LVS. "
    "Bảng tổng kết dưới đây đối chiếu toàn bộ 16 thông số kỹ thuật đã được xác minh:"
)

add_table(
    doc,
    ["Thông số kỹ thuật", "Điều kiện đo", "Kết quả (NN, 27°C)", "Dải PVT (13 góc)", "Đánh giá"],
    [
        ["Độ lợi DC vòng hở (Av0)", "AC Open-Loop", "59.62 dB", "59.11 – 59.86 dB", "Đạt rất ổn định"],
        ["Băng thông đơn vị (UGBW)", "AC, CL = 2 pF", "42.71 MHz", "28.60 – 63.82 MHz", "Đạt tốt"],
        ["Biên pha (Phase Margin)", "AC, CL = 2 pF", "65.56°", "56.24° – 72.75°", "Đạt (> 55° mọi PVT)"],
        ["Biên độ lợi (Gain Margin)", "AC, CL = 2 pF", "−43.24 dB", "−28.04 đến −43.95 dB", "Đạt xuất sắc"],
        ["Cực chính / Cực 2 / Zero", "Open-Loop PZ", "−49.7 k / −83.4 M / −482.9 MHz", "—", "Khớp giải tích (< 6%)"],
        ["Công suất tĩnh (Power)", "VDD = 1.2 V, IBIAS = 20 µA", "196.25 µW (163.54 µA)", "171.6 – 222.3 µW", "Công suất thấp"],
        ["Offset hệ thống (VOS)", "Unity-Gain, VCM = 0.6 V", "−9.2 µV", "—", "Triệt offset tốt"],
        ["ICMR (8/8 MOS bão hòa)", "DC Sweep Unity-Gain", "0.16 – 0.75 V (Bám: 0.185–1.185 V)", "—", "Phù hợp VDD = 1.2 V"],
        ["Output Swing tuyến tính", "Open-Loop DC Sweep", "0.213–1.008 V (−6 dB) / 0.187–1.031 V", "—", "Đạt 66–70% VDD"],
        ["CMRR (DC / 1 MHz)", "AC Common-Mode TB", "66.18 dB / 66.14 dB", "61.42 – 67.33 dB (DC)", "Bền tần số rộng"],
        ["PSRR+ / PSRR− (DC)", "AC Supply Ripple TB", "83.34 dB / 64.12 dB", "67.1–114.4 / 64.0–64.2", "Đúng đặc trưng Miller"],
        ["Nhiễu quy đổi ngõ vào", "1 kHz / 1 MHz / Tích phân", "159.9 / 16.0 nV/√Hz ; 51.92 µVrms", "fc ≈ 91 kHz", "M3/M4 1/f chiếm 74%"],
        ["Slew Rate (SR+ / SR−)", "Step 0.4 ↔ 0.8 V, 2 pF", "27.20 / 33.25 V/µs", "24.5–29.7 / 28.6–38.3", "Đạt tốt mọi góc"],
        ["Overshoot & ts (1% / 0.1%)", "Step 0.4 ↔ 0.8 V (lên)", "8.12% ; 26.6 ns / 37.4 ns", "OS: 5.0–12.0%", "Nhanh & ổn định"],
        ["Diện tích Layout", "Virtuoso Layout XL", "92.0 × 62.5 µm (3 lớp kim loại)", "—", "Nhỏ gọn"],
        ["Kiểm chứng Assura", "gpdk090 rules", "DRC: 0 lỗi / LVS: Match 100%", "—", "Đạt chuẩn chế tạo"],
    ],
    col_widths=[1.50, 1.30, 1.65, 1.20, 0.95],
    align_center_from=2,
    font_size=7.9
)

add_body(
    doc,
    "Quá trình thực hiện giúp em tích lũy kinh nghiệm thực hành chuyên sâu trên bộ công cụ thiết kế vi mạch tương tự "
    "Cadence Virtuoso, ngôn ngữ tự động hóa SKILL/OCEAN, bộ mô phỏng Spectre và công cụ kiểm chứng vật lý Assura. "
    "Trong các phiên bản mở rộng tiếp theo, mạch có thể được tối ưu thêm theo ba hướng: (1) tăng nhẹ bề rộng M8/M5 (ví dụ 6 µm / 12 µm) "
    "để giữ 8/8 MOSFET bão hòa tuyệt đối ngay cả ở góc cực trị SS/1.08V/+85°C; (2) tăng chiều dài kênh L của cặp tải gương M3/M4 lên 800 nm–1 µm "
    "(giữ nguyên W/L = 5) để giảm mạnh thành phần nhiễu 1/f; và (3) áp dụng bố trí đối xứng Common-Centroid kèm dummy fingers cho M1/M2 và M3/M4, "
    "đồng thời thực hiện trích xuất ký sinh Assura RCX/QRC (av_extracted) để mô phỏng hậu layout."
)

add_h2(doc, "2. Những khó khăn trong thời gian làm báo cáo:")
add_body(doc, "Trong quá trình thiết kế và kiểm chứng mạch, em đã gặp và trực tiếp xử lý một số khó khăn thực tế sau:", space_after=2)
add_bullet(doc, "Làm quen với môi trường Cadence Virtuoso IC6.1.5 trên hệ điều hành Linux cùng hệ thống tham số phức tạp của thư viện PDK gpdk090; đặc biệt cần kiểm soát chính xác các tham số tiếp giáp (ad, as, pd, ps, editAreaPerim) để tránh bị hàm callback mặc định của PDK tự động đặt lại kích thước transistor.")
add_bullet(doc, "Thiết kế các testbench tương tự chuẩn xác (như dùng cuộn cảm L0 = 1 GH, tụ C0/Ccm = 1 GF cho AC/CMRR/PSRR, loại bỏ nguồn kích AC trùng lặp trên thanh VDD, và tách riêng testbench vòng hở không dùng L0/C0 để phân tích Pole-Zero thực mà không bị nhiễu bởi cực phụ).")
add_bullet(doc, "Bố trí layout gọn nhưng không xung đột giữa tụ mimcap kích thước lớn (31.6 × 31.6 µm) với hệ thống dây nguồn và bus Metal3; tìm và sửa triệt để các lỗi khoảng cách, nối thân giếng N-well/P-sub, chân input-output để đạt sạch 0 lỗi Assura DRC và Match 100% Assura LVS.")

# ==============================================================================
# TÀI LIỆU THAM KHẢO.
# ==============================================================================
add_h1(doc, "TÀI LIỆU THAM KHẢO.", page_break=False)

refs = [
    'Behzad Razavi. "Design of Analog CMOS Integrated Circuits." McGraw-Hill Education, 2nd Edition, 2017, ISBN: 978-0-07-252493-2.',
    'Phillip E. Allen và Douglas R. Holberg. "CMOS Analog Circuit Design." Oxford University Press, 3rd Edition, 2011, ISBN: 978-0-19-976507-2.',
    'Paul R. Gray, Paul J. Hurst, Stephen H. Lewis và Robert G. Meyer. "Analysis and Design of Analog Integrated Circuits." John Wiley & Sons, 5th Edition, 2009, ISBN: 978-0-470-24599-6.',
    'R. Jacob Baker. "CMOS: Circuit Design, Layout, and Simulation." Wiley-IEEE Press, 4th Edition, 2019, ISBN: 978-1-119-48151-5.',
    'Cadence Design Systems, Inc. "Generic 90nm Process Design Kit (gpdk090) Reference Manual & Virtuoso Analog Design Environment / Assura Physical Verification User Guides." Cadence Design Systems, Version 4.6 / IC6.1.5.',
]

for ref in refs:
    add_bullet(doc, ref)

doc.save(OUT_DOCX)
print("REWRITTEN_DOCX_OK:", OUT_DOCX, "SIZE:", os.path.getsize(OUT_DOCX))
print("PARAGRAPHS:", len(doc.paragraphs), "TABLES:", len(doc.tables))
