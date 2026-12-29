import os
import sys
import zipfile
from PIL import Image
from docx import Document
from docx.shared import Inches, Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

BASE = r"c:\Documents\Antigravity\Two_Stage_OpAmp"
FIGS = os.path.join(BASE, "figures")
GUIDE_DOCX = os.path.join(BASE, "Hướng dẫn sử dụng phần mềm Cadence Virtuoso.docx")
SCRATCH = r"C:\Users\Ngoc Thuong\.gemini\antigravity\brain\21094be6-72c8-4c42-91dc-8caa36784b5d\scratch\step_guide"
os.makedirs(SCRATCH, exist_ok=True)
OUT_DOCX = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
    BASE, "Quy_Trinh_Thiet_Ke_OpAmp_Cadence_Virtuoso.docx"
)

# ------------------------------------------------------------------
# 1. Extract screenshots from user's Cadence guide DOCX
# ------------------------------------------------------------------
guide_imgs = {}
with zipfile.ZipFile(GUIDE_DOCX, "r") as z:
    for name in ["image2.png", "image3.png", "image4.png", "image5.png",
                 "image6.png", "image7.png", "image8.png"]:
        member = f"word/media/{name}"
        dst = os.path.join(SCRATCH, name)
        with open(dst, "wb") as fp:
            fp.write(z.read(member))
        guide_imgs[name] = dst

# Crop project screenshots cleanly
def crop_img(src, dst, box_frac):
    im = Image.open(src)
    w, h = im.size
    l, t, r, b = box_frac
    im.crop((int(w * l), int(h * t), int(w * r), int(h * b))).save(dst, "PNG")
    return dst

c_sch     = crop_img(os.path.join(FIGS, "shot_sch.png"),      os.path.join(SCRATCH, "c_sch.png"),      (0.115, 0.165, 0.96, 0.94))
c_sym     = crop_img(os.path.join(FIGS, "shot_sym.png"),      os.path.join(SCRATCH, "c_sym.png"),      (0.14,  0.20,  0.52, 0.72))
c_tb      = crop_img(os.path.join(FIGS, "shot_tb.png"),       os.path.join(SCRATCH, "c_tb.png"),       (0.15,  0.19,  0.52, 0.68))
c_tran_tb = crop_img(os.path.join(FIGS, "shot_tran_tb.png"),  os.path.join(SCRATCH, "c_tran_tb.png"),  (0.22,  0.17,  0.86, 0.94))
c_icmr_tb = crop_img(os.path.join(FIGS, "shot_icmr_tb.png"),  os.path.join(SCRATCH, "c_icmr_tb.png"),  (0.18,  0.21,  0.50, 0.66))
c_sw_tb   = crop_img(os.path.join(FIGS, "shot_swing_tb.png"), os.path.join(SCRATCH, "c_swing_tb.png"), (0.18,  0.22,  0.50, 0.66))
c_cmrr_tb = crop_img(os.path.join(FIGS, "shot_cmrr_tb.png"),  os.path.join(SCRATCH, "c_cmrr_tb.png"),  (0.30,  0.19,  0.84, 0.84))
c_psrr_tb = crop_img(os.path.join(FIGS, "shot_psrr_tb.png"),  os.path.join(SCRATCH, "c_psrr_tb.png"),  (0.34,  0.19,  0.81, 0.84))
c_lay     = crop_img(os.path.join(FIGS, "shot_lay.png"),      os.path.join(SCRATCH, "c_lay.png"),      (0.11,  0.19,  0.54, 0.70))

p_bode      = os.path.join(FIGS, "plot_bode_ac.png")
p_tran      = os.path.join(FIGS, "plot_tran_step.png")
p_icmr_sw   = os.path.join(FIGS, "plot_icmr_swing.png")
p_cmrr_psrr = os.path.join(FIGS, "plot_cmrr_psrr.png")
p_noise_cl  = os.path.join(FIGS, "plot_noise_cl.png")
p_pvt_tran  = os.path.join(FIGS, "plot_pvt_tran_corners.png")

# ------------------------------------------------------------------
# 2. Formatting helpers following `my-report-word` style strictly:
#    - H1: UPPERCASE, Bold, Centered, Dark Teal #0E4D64
#    - H2 / H3: Bold, Left-aligned, Black
#    - Body: Calibri 11pt, Justify, line_spacing 1.3, first-line indent 0.8cm
#    - Bullets: ALWAYS literal "- " with hanging indent (ZERO round bullets)
#    - Tables: Clean teal header, fixed layout, cantSplit + tblHeader
#    - Footer: Centered page numbers
#    - NO cover page, NO acknowledgements, NO declaration
# ------------------------------------------------------------------
TEAL_HEX = "0E4D64"
TEAL     = RGBColor(0x0E, 0x4D, 0x64)
BLACK    = RGBColor(0x00, 0x00, 0x00)
DARK     = RGBColor(0x1A, 0x1A, 0x1A)
GRAY     = RGBColor(0x4A, 0x4A, 0x4A)

def set_cell_shading(cell, fill_hex):
    cell._tc.get_or_add_tcPr().append(
        parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    )

def set_table_borders(table, border_color="B8C9D0"):
    table._tbl.tblPr.append(parse_xml(f'''
        <w:tblBorders {nsdecls("w")}>
            <w:top w:val="single" w:sz="6" w:space="0" w:color="{TEAL_HEX}"/>
            <w:bottom w:val="single" w:sz="6" w:space="0" w:color="{TEAL_HEX}"/>
            <w:left w:val="single" w:sz="4" w:space="0" w:color="{border_color}"/>
            <w:right w:val="single" w:sz="4" w:space="0" w:color="{border_color}"/>
            <w:insideH w:val="single" w:sz="4" w:space="0" w:color="{border_color}"/>
            <w:insideV w:val="single" w:sz="4" w:space="0" w:color="{border_color}"/>
        </w:tblBorders>
    '''))

def add_page_number(run):
    run._r.append(parse_xml(r'<w:fldChar %s w:fldCharType="begin"/>' % nsdecls('w')))
    run._r.append(parse_xml(r'<w:instrText %s xml:space="preserve"> PAGE </w:instrText>' % nsdecls('w')))
    run._r.append(parse_xml(r'<w:fldChar %s w:fldCharType="separate"/>' % nsdecls('w')))
    run._r.append(parse_xml(r'<w:fldChar %s w:fldCharType="end"/>' % nsdecls('w')))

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

def add_dash(doc, text, bold_prefix=None, level=0):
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
    r.font.size = Pt(9.8)
    r.font.bold = True
    r.font.color.rgb = TEAL
    return p

def add_note(doc, title, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Cm(0.4)
    p.paragraph_format.right_indent = Cm(0.2)
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(5)
    p.paragraph_format.line_spacing = 1.25
    pPr = p._p.get_or_add_pPr()
    pPr.append(parse_xml(f'<w:shd {nsdecls("w")} w:fill="F4F9FB"/>'))
    pPr.append(parse_xml(f'<w:pBdr {nsdecls("w")}><w:left w:val="single" w:sz="16" w:space="8" w:color="{TEAL_HEX}"/></w:pBdr>'))
    rt = p.add_run(title + " ")
    rt.font.name = "Calibri"
    rt.font.size = Pt(10.5)
    rt.font.bold = True
    rt.font.color.rgb = TEAL
    rb = p.add_run(text)
    rb.font.name = "Calibri"
    rb.font.size = Pt(10.5)
    rb.font.color.rgb = DARK
    return p

def add_figure(doc, img_path, fig_num, caption_text, width_in=5.5):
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
    tbl.autofit = False
    tbl._tbl.tblPr.append(parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>'))
    tbl._tbl.tblPr.append(parse_xml(f'''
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
        col_w = w + 0.15
        c.width = Inches(col_w)
        c._tc.get_or_add_tcPr().append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{int(col_w * 1440)}" w:type="dxa"/>'))
        c.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = c.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        p.add_run().add_picture(img, width=Inches(w))
    for c, num, cap, w in [(c10, n1, cap1, w1), (c11, n2, cap2, w2)]:
        col_w = w + 0.15
        c.width = Inches(col_w)
        c._tc.get_or_add_tcPr().append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{int(col_w * 1440)}" w:type="dxa"/>'))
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

def add_table(doc, headers, rows, col_widths=None, align_center_from=1, font_size=9.0):
    tbl = doc.add_table(rows=1 + len(rows), cols=len(headers))
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = False
    set_table_borders(tbl)
    if col_widths:
        tbl._tbl.tblPr.append(parse_xml(f'<w:tblLayout {nsdecls("w")} w:type="fixed"/>'))
    trPr = tbl.rows[0]._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))

    for i, h in enumerate(headers):
        cell = tbl.rows[0].cells[i]
        set_cell_shading(cell, TEAL_HEX)
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        p = cell.paragraphs[0]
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
                    if child.tag.endswith("tcW"):
                        tcPr.remove(child)
                tcPr.append(parse_xml(f'<w:tcW {nsdecls("w")} w:w="{int(w * 1440)}" w:type="dxa"/>'))

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)
    return tbl

# ------------------------------------------------------------------
# 3. Build document
# ------------------------------------------------------------------
doc = Document()

for sec in doc.sections:
    sec.page_width = Cm(21.0)
    sec.page_height = Cm(29.7)
    sec.top_margin = Cm(2.0)
    sec.bottom_margin = Cm(2.0)
    sec.left_margin = Cm(2.2)
    sec.right_margin = Cm(1.8)
    ftr = sec.footer.paragraphs[0]
    ftr.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r_pg = ftr.add_run()
    r_pg.font.name = "Calibri"
    r_pg.font.size = Pt(10)
    r_pg.font.color.rgb = GRAY
    add_page_number(r_pg)

# ==============================================================================
# MỤC LỤC
# ==============================================================================
add_h1(doc, "MỤC LỤC", page_break=False)

toc = [
    ("TÓM TẮT", True, 0),
    ("I: KHỞI ĐỘNG PHẦN MỀM, TỔ CHỨC DỰ ÁN VÀ PHÍM TẮT CADENCE VIRTUOSO.", True, 0),
    ("1. Khởi động máy ảo và mở cửa sổ làm việc Cadence Virtuoso.", False, 1),
    ("2. Mở Library Manager và hiểu cấu trúc 3 cấp Library – Cell – View.", False, 1),
    ("3. Tạo thư viện thiết kế cá nhân (Library) và gắn PDK gpdk090.", False, 1),
    ("4. Tạo Cell View mới và tổng quan các công cụ trong Cadence Virtuoso.", False, 1),
    ("5. Bảng phím tắt thao tác nhanh (Schematic & Layout).", False, 1),
    ("II: QUY TRÌNH THIẾT KẾ MẠCH NGUYÊN LÝ (SCHEMATIC) — OPAMP_2STAGE.", True, 0),
    ("1. Tạo Cell View Schematic cho lõi Op-Amp.", False, 1),
    ("2. Gọi linh kiện (Add Instance) và nhập thông số kích thước (Edit Properties).", False, 1),
    ("3. Đặt chân vào/ra (Add Pin), nối dây (Wire) và gán nhãn mạng (Wire Label).", False, 1),
    ("4. Kiểm tra kết nối và lưu sơ đồ nguyên lý (Check and Save).", False, 1),
    ("III: QUY TRÌNH ĐÓNG GÓI KHỐI KÝ HIỆU (SYMBOL).", True, 0),
    ("1. Sinh khối Symbol tự động từ Schematic.", False, 1),
    ("2. Chỉnh sửa hình tam giác Op-Amp chuẩn 6 chân và lưu Symbol.", False, 1),
    ("IV: QUY TRÌNH XÂY DỰNG TESTBENCH VÀ MÔ PHỎNG BẰNG ADE L / SPECTRE.", True, 0),
    ("1. Thiết lập môi trường ADE L và gắn thư viện mô hình gpdk090.scs.", False, 1),
    ("2. Testbench 1 — Mô phỏng DC Operating Point và AC vòng hở (opamp_2stage_tb).", False, 1),
    ("3. Testbench 2 — Mô phỏng quá độ Transient Unity-Gain (opamp_2stage_tran_tb).", False, 1),
    ("4. Testbench 3 & 4 — Đo ICMR, Offset VOS, Output Swing và Pole-Zero thực.", False, 1),
    ("5. Testbench 5 & 6 — Đo CMRR, PSRR+/PSRR−, Noise, Quét tải CL và 13 góc PVT.", False, 1),
    ("V: QUY TRÌNH THIẾT KẾ VẬT LÝ (LAYOUT XL) VÀ KIỂM CHỨNG ASSURA.", True, 0),
    ("1. Khởi tạo Layout tự động từ Schematic bằng Virtuoso Layout XL.", False, 1),
    ("2. Quy hoạch mặt bằng (Floorplanning) và đặt tiếp điểm giếng/đế (Well/Sub Tap).", False, 1),
    ("3. Đi dây đa lớp (Metal1 – Metal3), tạo chân Pin và gom khung prBoundary.", False, 1),
    ("4. Kiểm tra quy tắc thiết kế (Assura DRC).", False, 1),
    ("5. Kiểm tra đối chiếu Layout với Schematic (Assura LVS).", False, 1),
    ("6. Trích xuất ký sinh hậu layout (Assura QRC / RCX) — Bước mở rộng.", False, 1),
    ("VI: CHECKLIST TỔNG HỢP VÀ XỬ LÝ LỖI THƯỜNG GẶP.", True, 0),
    ("1. Checklist 12 bước kiểm tra nhanh quy trình thiết kế trên Cadence Virtuoso:", False, 1),
    ("2. Các lỗi thực tế thường gặp và cách khắc phục:", False, 1),
    ("TÀI LIỆU THAM KHẢO.", True, 0),
]
for title, is_bold, lvl in toc:
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Cm(lvl * 0.7)
    p.paragraph_format.space_before = Pt(1.3 if is_bold else 0.4)
    p.paragraph_format.space_after = Pt(1.3 if is_bold else 0.4)
    p.paragraph_format.line_spacing = 1.15
    r = p.add_run(title)
    r.font.name = "Calibri"
    r.font.size = Pt(10.6 if is_bold else 10.0)
    r.font.bold = is_bold
    r.font.color.rgb = TEAL if is_bold else DARK

# ==============================================================================
# TÓM TẮT
# ==============================================================================
add_h1(doc, "TÓM TẮT", page_break=True)
add_body(
    doc,
    "Báo cáo này trình bày chi tiết quy trình thiết kế vi mạch tương tự từng bước một trên phần mềm Cadence Virtuoso IC6.1.5 "
    "(tích hợp bộ mô phỏng Spectre và công cụ kiểm chứng vật lý Assura 4.1) trên nền công nghệ CMOS 90 nm (thư viện PDK gpdk090), "
    "áp dụng trực tiếp cho dự án mạch khuếch đại thuật toán hai tầng bù tần số Miller (Two-Stage Miller Op-Amp, thư viện OpAmp_90nm, "
    "cell opamp_2stage, nguồn VDD = 1.2 V, IBIAS = 20 µA, tải CL = 2 pF). Nội dung kết hợp chặt chẽ giữa hướng dẫn thao tác phần mềm "
    "từ lúc mở cửa sổ làm việc, khởi tạo thư viện, làm chủ hệ phím tắt cho đến từng bước nhỏ tạo sơ đồ nguyên lý (Schematic), đóng gói khối "
    "(Symbol), xây dựng 6 testbench mô phỏng chuyên sâu bằng ADE L/Spectre, bố trí vật lý bằng Layout XL và kiểm chứng sạch 0 lỗi Assura DRC, "
    "Match 100% Assura LVS."
)

# ==============================================================================
# I: KHỞI ĐỘNG PHẦN MỀM, TỔ CHỨC DỰ ÁN VÀ PHÍM TẮT CADENCE VIRTUOSO.
# ==============================================================================
add_h1(doc, "I: KHỞI ĐỘNG PHẦN MỀM, TỔ CHỨC DỰ ÁN VÀ PHÍM TẮT CADENCE VIRTUOSO.", page_break=False)

add_h2(doc, "1. Khởi động máy ảo và mở cửa sổ làm việc Cadence Virtuoso.")
add_body(
    doc,
    "Bộ công cụ Cadence Virtuoso IC6.1.5 chạy trên môi trường Linux (CentOS 6 trong máy ảo VMware Workstation Cadence.vmx, tài khoản buet). "
    "Để gọi cửa sổ làm việc chính (CIW — Command Interpreter Window) đúng thư mục dự án, em thực hiện lần lượt các bước sau:"
)
add_dash(doc, "Khởi động máy ảo Cadence trên VMware Workstation và đăng nhập vào màn hình desktop của tài khoản buet.", bold_prefix="Bước 1: ")
add_dash(doc, "Nhấp đúp biểu tượng \"buet's Home\" trên màn hình nền để mở trình quản lý tệp (File Browser tại /home/buet).", bold_prefix="Bước 2: ")
add_dash(doc, "Click chuột phải vào thư mục làm việc (thư mục \"cadence\" theo hướng dẫn cơ bản, hoặc thư mục \"Desktop/AT\" nơi đặt tệp cds.lib của dự án OpAmp_90nm) rồi chọn \"Open in Terminal\" (Hình 1).", bold_prefix="Bước 3: ")
add_figure(doc, guide_imgs["image2.png"], 1, "Mở cửa sổ Terminal từ thư mục làm việc Cadence trong máy ảo CentOS.", width_in=5.4)

add_dash(doc, "Khi cửa sổ Terminal xuất hiện (Hình 2), nhập lệnh nạp môi trường (nếu cần) và gõ lệnh khởi chạy Virtuoso rồi nhấn Enter:", bold_prefix="Bước 4: ")
add_cmd(doc, "cd ~/Desktop/AT && source ~/.bashrc && virtuoso &")
add_body(
    doc,
    "Lưu ý: Có thể gõ ngắn gọn lệnh \"virtuoso\" (hoặc thêm dấu \"&\" ở cuối để giải phóng cửa sổ Terminal chạy nền). "
    "Sau vài giây, cửa sổ lệnh chính CIW (Virtuoso® 6.1.5 - Log: /home/buet/CDS.log) sẽ hiện ra như ở Hình 3.",
    indent=True
)
add_two_figures(
    doc,
    guide_imgs["image3.png"], 2, "Cửa sổ Terminal dùng để nhập lệnh \"virtuoso\".", 3.0,
    guide_imgs["image4.png"], 3, "Cửa sổ chính CIW (Virtuoso® 6.1.5) sau khi khởi động.", 3.2
)

add_h2(doc, "2. Mở Library Manager và hiểu cấu trúc 3 cấp Library – Cell – View.")
add_body(doc, "Từ thanh thực đơn của cửa sổ CIW (Hình 3), mở trình quản lý thư viện dự án theo đường dẫn:")
add_cmd(doc, "Tools => Library Manager...")
add_figure(doc, guide_imgs["image5.png"], 4, "Cửa sổ Library Manager quản lý toàn bộ thiết kế theo 3 cột Library – Cell – View.", width_in=5.8)

add_body(
    doc,
    "Library Manager (Hình 4) là trung tâm điều phối mọi tệp thiết kế trong Cadence Virtuoso, được tổ chức theo cấu trúc phân cấp 3 cột cố định:"
)
add_dash(doc, "Cấp độ phân cấp cao nhất, tương đương một thư mục gốc chứa toàn bộ các khối mạch của một dự án hoặc bộ thư viện linh kiện. Library giúp phân tách rõ ràng giữa thư viện công nghệ của nhà máy (PDK gpdk090), thư viện nguồn/linh kiện lý tưởng có sẵn (analogLib, basic) và thư viện cá nhân tự tạo (trong dự án này là OpAmp_90nm).", bold_prefix="Library (Thư viện): ")
add_dash(doc, "Nằm bên trong một Library, đại diện cho một khối mạch chức năng hoặc một testbench cụ thể (có thể xem là \"tên bản vẽ\" hay \"dự án con\"). Trong thư viện OpAmp_90nm, dự án gồm 7 Cell: lõi khuếch đại opamp_2stage và 6 cell testbench (opamp_2stage_tb, opamp_2stage_tran_tb, opamp_2stage_icmr_tb, opamp_2stage_swing_tb, opamp_2stage_cmrr_tb, opamp_2stage_psrr_tb).", bold_prefix="Cell (Khối thiết kế): ")
add_dash(doc, "Nằm bên trong một Cell, thể hiện từng góc nhìn biểu diễn khác nhau của cùng một mạch điện trong chu trình thiết kế chip:", bold_prefix="View (Góc nhìn biểu diễn): ")
add_dash(doc, "Sơ đồ nguyên lý mạch gồm ký hiệu linh kiện nối với nhau bằng dây dẫn.", bold_prefix="schematic: ", level=1)
add_dash(doc, "Ký hiệu khối đóng gói từ schematic kèm các chân vào/ra để gọi lại trong các testbench lớn hơn.", bold_prefix="symbol: ", level=1)
add_dash(doc, "Sơ đồ bố trí vật lý chứa các đa giác mặt nạ (Nwell, Oxide, Poly, Metal1–Metal3, Via) dùng để kiểm tra DRC/LVS và chế tạo chip.", bold_prefix="layout: ", level=1)
add_dash(doc, "Chứa thông tin mô hình điện cho trình mô phỏng Spectre/HSPICE; ngoài ra sau bước RCX sẽ có thêm view av_extracted chứa mạng RC ký sinh.", bold_prefix="spectre / hspiceD / av_extracted: ", level=1)

add_h2(doc, "3. Tạo thư viện thiết kế cá nhân (Library) và gắn PDK gpdk090.")
add_body(doc, "Để lưu riêng toàn bộ sơ đồ, testbench và layout của mạch Two-Stage Op-Amp, em tạo một thư viện mới và gắn liền với công nghệ 90 nm (gpdk090) theo 4 bước:")
add_cmd(doc, "File => New => Library...")
add_dash(doc, "Trong cửa sổ Library Manager (hoặc CIW), chọn File => New => Library..., nhập tên thư viện là OpAmp_90nm (giữ nguyên đường dẫn thư mục dự án ~/Desktop/AT) rồi nhấn OK.", bold_prefix="Bước 1: ")
add_dash(doc, "Hộp thoại \"Technology File for New Library\" hiện ra (Hình 5). Tích chọn mục \"Attach to an existing technology library\" (Đính kèm vào một thư viện công nghệ có sẵn) rồi nhấn OK.", bold_prefix="Bước 2: ")
add_dash(doc, "Hộp thoại \"Attach Library to Technology Library\" xuất hiện (Hình 6). Trong danh sách Technology Library, chọn \"gpdk090\" để tích hợp đầy đủ lớp mặt nạ, tham số vật lý và quy tắc thiết kế 90 nm, sau đó nhấn OK.", bold_prefix="Bước 3: ")
add_dash(doc, "Kiểm tra lại cột Library trong Library Manager: thư viện OpAmp_90nm đã xuất hiện và được ghi tự động vào tệp cds.lib.", bold_prefix="Bước 4: ")

add_two_figures(
    doc,
    guide_imgs["image6.png"], 5, "Chọn \"Attach to an existing technology library\" khi tạo thư viện mới.", 3.0,
    guide_imgs["image7.png"], 6, "Chọn thư viện công nghệ \"gpdk090\" để gắn vào thư viện dự án.", 3.0
)

add_h2(doc, "4. Tạo Cell View mới và tổng quan các công cụ trong Cadence Virtuoso.")
add_body(doc, "Mỗi khi bắt đầu tạo một bản vẽ nguyên lý, testbench hoặc layout mới, thực hiện thống nhất theo quy trình 5 bước (Hình 7):")
add_cmd(doc, "File => New => Cell View...")
add_dash(doc, "B1: Mở hộp thoại New File từ Library Manager bằng File => New => Cell View...", bold_prefix="")
add_dash(doc, "B2: Ở mục Library, chọn thư viện muốn lưu (OpAmp_90nm).", bold_prefix="")
add_dash(doc, "B3: Ở mục Cell, đặt tên khối mạch rõ nghĩa (ví dụ opamp_2stage, opamp_2stage_tb...).", bold_prefix="")
add_dash(doc, "B4: Ở mục Type, chọn đúng loại bản vẽ (schematic, layout, symbol hoặc config); trường View sẽ tự động điền tương ứng.", bold_prefix="")
add_dash(doc, "B5: Ở mục Application (Open with), chọn công cụ thiết kế tương ứng (Schematics L cho vẽ sơ đồ, Layout XL cho bố trí vật lý) rồi nhấn OK.", bold_prefix="")

add_figure(doc, guide_imgs["image8.png"], 7, "Hộp thoại New File (File => New => Cell View) trong Cadence Virtuoso.", width_in=2.7)

add_body(doc, "Bảng dưới đây tổng hợp các công cụ cốt lõi trong hệ sinh thái Cadence Virtuoso sử dụng xuyên suốt dự án:", space_after=3)
add_table(
    doc,
    ["Công cụ (Mục)", "Lĩnh vực", "Vai trò & Mô tả trong quy trình thiết kế"],
    [
        ["Schematics L", "Sơ đồ mạch (Schematic)", "Trình chỉnh sửa sơ đồ nguyên lý cơ bản: gọi linh kiện, thiết lập thông số W/L, đặt chân I/O và đi dây kết nối mạch."],
        ["Schematics XL", "Sơ đồ mạch (Schematic)", "Phiên bản nâng cao hỗ trợ quản lý thiết kế lớn, tự động hóa và đồng bộ liên kết trực tiếp với cửa sổ Layout XL."],
        ["ADE L", "Mô phỏng tương tự", "Analog Design Environment - Light: thiết lập model PDK, chọn phân tích (DC, AC, Transient, Noise, PZ), vẽ sóng và tính toán bằng Calculator."],
        ["ADE XL", "Mô phỏng nâng cao", "Phiên bản mở rộng của ADE L, quản lý hàng loạt lần chạy mô phỏng, quét góc PVT (Corners), Monte Carlo và tối ưu tham số."],
        ["Spectre", "Bộ giải mô phỏng", "Trình mô phỏng mạch tương tự độ chính xác cao (mô hình BSIM3v3/BSIM4), chạy trực tiếp bên dưới ADE L/XL hoặc qua script OCEAN."],
        ["Layout L / XL", "Thiết kế vật lý", "Trình vẽ layout mặt nạ; Layout XL hỗ trợ sinh tự động toàn bộ PCell & chân Pin từ Schematic (Generate All From Source) kèm kiểm tra nối dây thời gian thực."],
        ["Assura / Diva", "Kiểm chứng (DRC/LVS/RCX)", "Kiểm tra quy tắc hình học DRC, đối chiếu khớp mạch LVS và trích xuất ký sinh RCX/QRC (dự án dùng Assura 4.1 với bộ luật chuẩn gpdk090)."],
        ["Hierarchy Editor", "Quản lý phân cấp", "Cấu hình view (config) để chuyển đổi linh hoạt giữa mô phỏng tiền layout (schematic) và hậu layout (av_extracted)."],
        ["NC-Verilog / VHDL", "Ngôn ngữ HDL (Số)", "Công cụ mô phỏng mã mô tả phần cứng Verilog / VHDL cho các khối mạch số và hệ thống hỗn hợp (mixed-signal)."],
    ],
    col_widths=[1.25, 1.35, 4.00],
    align_center_from=3,
    font_size=8.6
)

add_h2(doc, "5. Bảng phím tắt thao tác nhanh (Schematic & Layout).")
add_body(doc, "Sử dụng thành thạo hệ phím tắt chuẩn của Virtuoso giúp tăng tốc độ vẽ Schematic và Layout gấp nhiều lần (lưu ý phân biệt chữ hoa và chữ thường):")
add_table(
    doc,
    ["Phím tắt", "Chức năng (Tiếng Anh)", "Tác dụng cụ thể khi thiết kế Op-Amp"],
    [
        ["i", "Add Instance", "Gọi linh kiện từ thư viện (pmos1v, nmos1v, mimcap, resnsnpoly, vdc, idc, symbol...)."],
        ["q", "Edit Object Properties", "Mở bảng thuộc tính linh kiện để nhập W, L, fw, fingers, ad/as, vdc, acm, c, l..."],
        ["w", "Add Wire (narrow)", "Vẽ dây dẫn nối các chân linh kiện trong Schematic (nên giữ góc vuông 90°)."],
        ["l", "Label Wire", "Đặt tên nhãn cho dây dẫn (VDD, VSS, VINP, VINN, IBIAS, VTAIL, N1, N2, NZ, VOUT)."],
        ["p", "Add Pin / Path", "Trong Schematic: tạo chân vào/ra I/O (Pin); trong Layout: vẽ đường kim loại (Path)."],
        ["m / c", "Move / Copy", "Di chuyển (m) hoặc nhân bản nhanh (c) linh kiện, dây, tiếp điểm via."],
        ["r", "Rotate / Rectangle", "Khi đang đặt/di chuyển linh kiện: xoay 90°; trong Layout: vẽ hình chữ nhật (Rectangle)."],
        ["u / U (Shift+u)", "Undo / Redo", "Hoàn tác thao tác vừa làm (u) hoặc làm lại thao tác vừa hoàn tác (Shift + u)."],
        ["f", "Fit to Screen", "Thu phóng vừa khít toàn bộ sơ đồ mạch hoặc layout vào giữa màn hình."],
        ["Ctrl+Z / Shift+Z", "Zoom In / Zoom Out", "Phóng to (Ctrl+Z) và thu nhỏ (Shift+Z); phím [ và ] cũng hỗ trợ thu phóng nhanh."],
        ["Esc", "Cancel / No Selection", "Hủy lệnh đang thực thi và thoát về chế độ con trỏ chọn mặc định."],
        ["Shift + X", "Check and Save", "Kiểm tra lỗi kết nối/hở chân và lưu đồng thời bản vẽ Schematic/Symbol."],
        ["o", "Create Via (Layout)", "Đặt nhanh lỗ thông liên lớp trong Layout (M1_PO, M2_M1, M3_M2, M1_NWELL, M1_PSUB)."],
        ["k / Shift + K", "Ruler / Clear Rulers", "Đo khoảng cách chính xác theo đơn vị µm (k) và xóa toàn bộ thước đo (Shift+K)."],
        ["Shift+F / Ctrl+F", "Display Hierarchy", "Bật (Shift+F) hoặc ẩn (Ctrl+F) toàn bộ các lớp đa giác bên trong PCell ở Layout."],
    ],
    col_widths=[1.25, 1.65, 3.70],
    align_center_from=3,
    font_size=8.5
)

# ==============================================================================
# II: QUY TRÌNH THIẾT KẾ MẠCH NGUYÊN LÝ (SCHEMATIC) — OPAMP_2STAGE.
# ==============================================================================
add_h1(doc, "II: QUY TRÌNH THIẾT KẾ MẠCH NGUYÊN LÝ (SCHEMATIC) — OPAMP_2STAGE.", page_break=True)

add_h2(doc, "1. Tạo Cell View Schematic cho lõi Op-Amp.")
add_body(doc, "Từ cửa sổ Library Manager, tạo bản vẽ nguyên lý cho khối mạch chính theo đúng 5 bước:")
add_dash(doc, "Chọn File => New => Cell View...", bold_prefix="Bước 1: ")
add_dash(doc, "Nhập Library = OpAmp_90nm, Cell = opamp_2stage, View = schematic, Type = schematic, Application = Schematics L.", bold_prefix="Bước 2: ")
add_dash(doc, "Nhấn OK để mở cửa sổ trống Virtuoso Schematic Editor L.", bold_prefix="Bước 3: ")

add_h2(doc, "2. Gọi linh kiện (Add Instance) và nhập thông số kích thước (Edit Properties).")
add_body(
    doc,
    "Mạch Two-Stage Miller Op-Amp sử dụng 10 linh kiện thực từ thư viện PDK gpdk090: 5 PMOS (M8, M5, M1, M2, M7), 3 NMOS (M3, M4, M6), "
    "1 tụ bù Miller MIM (Cc) và 1 điện trở triệt điểm không poly (Rz). Thực hiện tuần tự các thao tác sau:"
)
add_dash(doc, "Nhấn phím i để mở hộp thoại Add Instance → nhấn Browse → chọn Library = gpdk090, chọn từng Cell (pmos1v, nmos1v, mimcap, resnsnpoly), chọn View = symbol rồi click đặt xuống vùng vẽ.", bold_prefix="Bước 1 — Đặt linh kiện: ")
add_dash(doc, "Trước khi click đặt (hoặc sau khi chọn linh kiện và nhấn m), dùng phím r để xoay 90° hoặc chọn Sideways (lật gương trục Y — MY) trên thanh công cụ để tạo bố cục đối xứng chuẩn: lật gương MY cho M2 (đối xứng với M1) và M3 (đối xứng với M4); xoay R90 cho tụ Cc nằm ngang; xoay R270 cho điện trở Rz sao cho chân thân B quay thẳng xuống thanh VSS.", bold_prefix="Bước 2 — Căn hướng đối xứng: ")
add_dash(doc, "Chọn từng linh kiện và nhấn phím q (Edit Object Properties), đặt đúng Instance Name (M1..M8, Cc, Rz) và nhập chính xác các thông số kích thước trong bảng dưới đây, sau đó nhấn Apply / OK:", bold_prefix="Bước 3 — Nhập thông số kích thước (q): ")

add_table(
    doc,
    ["Tên", "Library / Cell", "Hướng", "L", "fw / Fingers / Total W", "Tham số tiếp giáp / Giá trị chính"],
    [
        ["M8", "gpdk090 / pmos1v", "R0", "400n", "fw=2u, fingers=2, W=4u", "m=1; ad=as=560f; pd=ps=4.56u"],
        ["M5", "gpdk090 / pmos1v", "R0", "400n", "fw=2u, fingers=4, W=8u", "m=1; ad=as=560f; pd=ps=4.56u"],
        ["M1", "gpdk090 / pmos1v", "R0", "400n", "fw=2u, fingers=6, W=12u", "m=1; ad=as=560f; pd=ps=4.56u"],
        ["M2", "gpdk090 / pmos1v", "MY", "400n", "fw=2u, fingers=6, W=12u", "m=1; ad=as=560f; pd=ps=4.56u"],
        ["M3", "gpdk090 / nmos1v", "MY", "400n", "fw=1u, fingers=2, W=2u", "m=1; ad=as=280f; pd=ps=2.56u"],
        ["M4", "gpdk090 / nmos1v", "R0", "400n", "fw=1u, fingers=2, W=2u", "m=1; ad=as=280f; pd=ps=2.56u"],
        ["M7", "gpdk090 / pmos1v", "R0", "400n", "fw=2u, fingers=10, W=20u", "m=1; ad=as=560f; pd=ps=4.56u"],
        ["M6", "gpdk090 / nmos1v", "R0", "400n", "fw=1u, fingers=10, W=10u", "m=1; ad=as=280f; pd=ps=2.56u"],
        ["Cc", "gpdk090 / mimcap", "R90", "31.6u", "w = 31.6u, l = 31.6u", "C ≈ 1.01 pF (tụ bù Miller)"],
        ["Rz", "gpdk090 / resnsnpoly", "R270", "18u", "segW = 1.5u, segL = 18u", "R = 1.2 kΩ (chân thân B → VSS)"],
    ],
    col_widths=[0.48, 1.32, 0.48, 0.52, 1.75, 2.05],
    align_center_from=2,
    font_size=8.2
)

add_note(
    doc,
    "Lưu ý quan trọng khi nhập thông số gpdk090:",
    "Khi chia nhiều ngón (multi-finger), cần nhập Finger Width (fw) và Fingers trước để Total Width (w = fw × fingers) cập nhật đồng bộ; "
    "tích chọn \"Edit Area/Perimeter\" (editAreaPerim = t) để đảm bảo giá trị tiếp giáp khuếch tán ad = as = fw × 0.28 µm và pd = ps = 2·(fw + 0.28 µm) "
    "khớp hoàn toàn với layout PCell, tránh sai lệch tụ ký sinh và lỗi Parameter khi chạy Assura LVS."
)

add_h2(doc, "3. Đặt chân vào/ra (Add Pin), nối dây (Wire) và gán nhãn mạng (Wire Label).")
add_body(doc, "Để khối mạch có thể đóng gói thành Symbol và kết nối vào các Testbench, thực hiện đặt đủ 6 chân I/O và đi dây trực giao theo đúng sơ đồ:")
add_dash(doc, "Nhấn phím p để mở hộp thoại Add Pin, lần lượt nhập tên chân và chọn đúng hướng Direction rồi đặt quanh chu vi sơ đồ:", bold_prefix="Bước 1 — Đặt 6 chân I/O (p): ")
add_table(
    doc,
    ["Tên chân (Pin Name)", "Hướng (Direction)", "Vị trí đề xuất", "Chức năng kết nối trong mạch"],
    [
        ["VINP", "input", "Bên phải cặp vi sai", "Cực cổng (G) của PMOS M2 (ngõ vào không đảo +)"],
        ["VINN", "input", "Bên trái cặp vi sai", "Cực cổng (G) của PMOS M1 (ngõ vào đảo −)"],
        ["IBIAS", "input", "Bên trái góc trên", "Cực cổng & cực máng diode M8 (nhận dòng chuẩn 20 µA)"],
        ["VOUT", "output", "Bên phải tầng 2", "Cực máng chung của M7, M6 và đầu PLUS của Rz"],
        ["VDD", "inputOutput", "Thanh ngang trên cùng", "Nguồn dương 1.2 V cấp cho M8, M5, M7 và Bulk cả 5 PMOS"],
        ["VSS", "inputOutput", "Thanh ngang dưới cùng", "Nguồn chuẩn 0 V cấp cho M3, M4, M6, Bulk 3 NMOS và Rz.B"],
    ],
    col_widths=[1.25, 1.05, 1.40, 2.90],
    align_center_from=1,
    font_size=8.6
)

add_dash(doc, "Nhấn phím w để đi dây trực giao (nhấn Esc khi kết thúc mỗi nhánh), sau đó nhấn phím l để gán nhãn tên mạng (Wire Label) trực tiếp lên từng dây chính giúp dễ quan sát điện áp nút khi mô phỏng và đối chiếu LVS:", bold_prefix="Bước 2 — Nối dây (w) và gán nhãn mạng (l): ")
add_dash(doc, "Kéo thanh ngang trên cùng nối cực nguồn (S) của M8, M5, M7 tới chân VDD; đồng thời nối cực thân (Bulk — chân giữa có mũi tên) của cả 5 PMOS (M8, M5, M1, M2, M7) lên thanh VDD. Gán nhãn \"VDD\".", bold_prefix="Thanh nguồn VDD: ", level=1)
add_dash(doc, "Kéo thanh ngang dưới cùng nối cực nguồn (S) và cực thân (Bulk) của cả 3 NMOS (M3, M4, M6) tới chân VSS; kéo thêm dây nối cực thân B của điện trở Rz xuống thanh VSS. Gán nhãn \"VSS\".", bold_prefix="Thanh nguồn VSS: ", level=1)
add_dash(doc, "Nối chân IBIAS tới cực cổng (G) và cực máng (D) của M8 (mắc diode), sau đó kéo dây ngang sang cực cổng (G) của M5 và M7. Gán nhãn \"IBIAS\".", bold_prefix="Mạng phân cực IBIAS: ", level=1)
add_dash(doc, "Nối cực máng (D) của M5 xuống cực nguồn (S) của M1 và M2. Gán nhãn \"VTAIL\".", bold_prefix="Nút đuôi VTAIL: ", level=1)
add_dash(doc, "Nối chân VINN vào cực cổng M1 và chân VINP vào cực cổng M2.", bold_prefix="Hai ngõ vào vi sai: ", level=1)
add_dash(doc, "Nối cực máng M1 xuống cực máng M3, đồng thời nối tắt cực máng M3 sang cực cổng chung của M3 và M4 (mắc diode gương dòng). Gán nhãn \"N1\".", bold_prefix="Nút gương dòng N1: ", level=1)
add_dash(doc, "Nối cực máng M2 xuống cực máng M4, rẽ nhánh sang cực cổng M6 và đầu PLUS của tụ bù Cc. Gán nhãn \"N2\".", bold_prefix="Nút ra tầng 1 (N2): ", level=1)
add_dash(doc, "Nối đầu MINUS của tụ Cc sang đầu MINUS của điện trở Rz (nhãn \"NZ\").", bold_prefix="Nút trung gian NZ: ", level=1)
add_dash(doc, "Nối cực máng M7 xuống cực máng M6, nối với đầu PLUS của Rz và kéo ra chân VOUT (nhãn \"VOUT\").", bold_prefix="Nút ngõ ra VOUT: ", level=1)

add_h2(doc, "4. Kiểm tra kết nối và lưu sơ đồ nguyên lý (Check and Save).")
add_body(doc, "Sau khi hoàn tất đi dây và đặt nhãn, nhấn biểu tượng dấu kiểm trên thanh công cụ (hoặc tổ hợp phím tắt Shift + X, tương đương lệnh Design => Check and Save). Quan sát cửa sổ CIW để xác nhận thông báo \"Schematic check completed with no errors\" (0 lỗi, 0 cảnh báo). Nếu xuất hiện dấu chéo nhấp nháy màu vàng/đỏ (marker), nhấn phím f để phóng tổng thể và sửa ngay các đầu dây hở hoặc điểm nối chập trước khi chuyển bước.")
add_figure(doc, c_sch, 8, "Sơ đồ mạch nguyên lý opamp_2stage hoàn chỉnh (0 lỗi Check and Save) trên Virtuoso Schematic Editor.", width_in=5.5)

# ==============================================================================
# III: QUY TRÌNH ĐÓNG GÓI KHỐI KÝ HIỆU (SYMBOL).
# ==============================================================================
add_h1(doc, "III: QUY TRÌNH ĐÓNG GÓI KHỐI KÝ HIỆU (SYMBOL).", page_break=True)

add_h2(doc, "1. Sinh khối Symbol tự động từ Schematic.")
add_body(doc, "Để gọi gọn khối opamp_2stage vào 6 testbench mô phỏng mà không phải vẽ lại 10 linh kiện lõi, em đóng gói sơ đồ nguyên lý thành Symbol theo đúng đường dẫn:")
add_cmd(doc, "Create => Cellview => From Cellview...")
add_dash(doc, "Trong cửa sổ Schematic của opamp_2stage (đã Check and Save sạch lỗi), chọn Create => Cellview => From Cellview...", bold_prefix="Bước 1: ")
add_dash(doc, "Ở hộp thoại \"Cellview From Cellview\", giữ nguyên Library Name = OpAmp_90nm, Cell Name = opamp_2stage, From View Name = schematic, To View Name = symbol, Tool/Data Type = schematicSymbol rồi nhấn OK.", bold_prefix="Bước 2: ")
add_dash(doc, "Ở hộp thoại \"Symbol Generation Options\", sắp xếp vị trí 6 chân cho trực quan chuẩn khuếch đại thuật toán: Left Pins = VINP VINN; Right Pins = VOUT; Top Pins = VDD; Bottom Pins = IBIAS VSS → nhấn OK.", bold_prefix="Bước 3: ")

add_h2(doc, "2. Chỉnh sửa hình tam giác Op-Amp chuẩn 6 chân và lưu Symbol.")
add_body(doc, "Mặc định Cadence sinh ra hình chữ nhật màu xanh lá. Để có ký hiệu tam giác Op-Amp tiêu chuẩn công nghiệp như Hình 9, thực hiện thêm 3 thao tác ngắn trong cửa sổ Virtuoso Symbol Editor:")
add_dash(doc, "Xóa khung chữ nhật màu xanh mặc định (giữ lại khung chọn đứt nét màu đỏ \"instance/drawing\" và toàn bộ 6 ô vuông chân pin màu đỏ).", bold_prefix="Bước 1: ")
add_dash(doc, "Dùng menu Create => Shape => Polygon vẽ hình tam giác cân hướng đỉnh sang phải (cạnh trái đặt gần VINP/VINN, đỉnh phải nối VOUT); dùng Create => Shape => Line vẽ các đoạn chân ngắn nối từ cạnh tam giác tới đúng 6 ô pin.", bold_prefix="Bước 2: ")
add_dash(doc, "Dùng Create => Label (hoặc giữ nguyên nhãn sinh sẵn) để ghi ký hiệu \"+\" cạnh VINP, \"−\" cạnh VINN, tên \"VDD\", \"VSS\", \"IBIAS\" và tiêu đề \"opamp_2stage\". Nhấn Shift + X (Check and Save) để hoàn tất (Hình 9).", bold_prefix="Bước 3: ")
add_figure(doc, c_sym, 9, "Khối ký hiệu (Symbol) tam giác 6 chân chuẩn của opamp_2stage sau khi đóng gói.", width_in=2.9)

# ==============================================================================
# IV: QUY TRÌNH XÂY DỰNG TESTBENCH VÀ MÔ PHỎNG BẰNG ADE L / SPECTRE.
# ==============================================================================
add_h1(doc, "IV: QUY TRÌNH XÂY DỰNG TESTBENCH VÀ MÔ PHỎNG BẰNG ADE L / SPECTRE.", page_break=True)

add_h2(doc, "1. Thiết lập môi trường ADE L và gắn thư viện mô hình gpdk090.scs.")
add_body(doc, "Mọi testbench trong dự án đều được vẽ dưới dạng một Cell Schematic mới trong thư viện OpAmp_90nm (gọi symbol OpAmp_90nm/opamp_2stage kết hợp các nguồn lý tưởng từ thư viện analogLib như vdc, vpulse, idc, cap, ind, gnd). Sau khi Check and Save sạch testbench, khởi động môi trường mô phỏng theo đúng trình tự 4 bước chuẩn:")
add_cmd(doc, "Launch => ADE L")
add_dash(doc, "Chọn Setup => Simulator/Directory/Host...: chọn Simulator = spectre; đặt Project Directory ở vùng đĩa còn nhiều dung lượng trống (khuyến nghị /dev/shm/opamp_work/sim hoặc thư mục riêng để tránh đầy phân vùng gốc /dev/sda1 khi chạy nhiều góc PVT).", bold_prefix="Bước 1 — Chọn trình mô phỏng & thư mục kết quả: ")
add_dash(doc, "Chọn Setup => Model Libraries...: nhấn nút Browse trỏ tới tệp \"/home/buet/cadence/gpdk090_v4.6/models/spectre/gpdk090.scs\" và chọn Section = NN (danh định). Khi kiểm tra góc quy trình, đổi Section lần lượt sang SS, FF, SF, FS.", bold_prefix="Bước 2 — Gắn tệp model công nghệ gpdk090: ")
add_dash(doc, "Chọn Setup => Temperature...: giữ mặc định 27 (°C); khi khảo sát ma trận PVT, thay đổi lần lượt sang -40 (°C) và 85 (°C).", bold_prefix="Bước 3 — Đặt nhiệt độ mô phỏng: ")
add_dash(doc, "Nếu testbench có dùng biến tham số (ví dụ vdd_val, vcm, vid, cl_val, ac_vin, ac_vdd, ac_vss), chọn Variables => Copy From Cellview để nhập tự động danh sách biến và điền giá trị khởi tạo vào cột Value.", bold_prefix="Bước 4 — Nạp biến thiết kế (Design Variables): ")

add_h2(doc, "2. Testbench 1 — Mô phỏng DC Operating Point và AC vòng hở (opamp_2stage_tb).")
add_body(doc, "Testbench opamp_2stage_tb (Hình 10) dùng để kiểm tra điểm làm việc tĩnh DC và vẽ biểu đồ Bode vòng hở (DC Gain, UGBW, Phase Margin, Gain Margin).")
add_dash(doc, "Tạo Cell opamp_2stage_tb/schematic. Nhấn i gọi symbol opamp_2stage (từ OpAmp_90nm) và các linh kiện từ analogLib: nguồn V0 (vdc = 1.2 V) nối VDD; nguồn V1 (vdc = 0.6 V, acm = 1 V) nối VINP; nguồn dòng I1 (idc = 20u) kéo từ IBIAS xuống gnd; cuộn cảm L0 (ind = 1G H) nối hồi tiếp từ VOUT về VINN; tụ C0 (cap = 1G F) nối từ VINN xuống gnd; tụ tải C1 (cap = 2p F) nối từ VOUT xuống gnd; chân VSS và cực âm các nguồn nối gnd. Cuộn L0 = 1 GH ngắn mạch ở DC giúp tự động cân bằng VOUT = 0.6 V, đồng thời hở mạch hoàn toàn ở AC để đo đúng độ lợi vòng hở. Nhấn Shift+X.", bold_prefix="Bước 1 — Dựng sơ đồ Testbench: ")
add_dash(doc, "Mở Launch => ADE L, gắn model gpdk090.scs (NN). Chọn Analyses => Choose...: (a) tích \"dc\", chọn \"Save DC Operating Point\", nhấn Apply; (b) tích \"ac\", chọn Sweep Variable = Frequency, Start = 1, Stop = 10G, Sweep Type = Logarithmic, Points Per Decade = 50, nhấn OK.", bold_prefix="Bước 2 — Cấu hình phân tích DC & AC: ")
add_dash(doc, "Chọn Outputs => To Be Plotted => Select On Schematic rồi click vào dây VOUT (nhấn Esc kết thúc chọn). Nhấn nút màu xanh Netlist and Run (hoặc Simulation => Netlist and Run).", bold_prefix="Bước 3 — Chọn đầu ra và chạy Spectre: ")
add_dash(doc, "Đọc điểm DC bằng Results => Annotate => DC Node Voltages (kiểm tra VOUT = 0.6000 V, VTAIL = 0.9100 V, N1 = 0.3586 V, N2 = 0.3583 V, IBIAS = 0.8400 V) và Results => Print => DC Operating Points rồi click từng MOSFET để xác nhận cả 8/8 transistor đều ở region = 2 (bão hòa), IDD = 163.54 µA (P = 196.25 µW). Mở Tools => Calculator để vẽ biên độ dB20(VF(\"/VOUT\")), pha phase(VF(\"/VOUT\")) và đo Phase Margin / Gain Margin. Lặp lại cho 2 góc SS và FF thu được biểu đồ Bode ở Hình 11 (NN: 59.62 dB / 42.71 MHz / 65.56°; SS: 59.83 dB / 33.14 MHz / 65.20°; FF: 59.50 dB / 52.45 MHz / 64.31°).", bold_prefix="Bước 4 — Đọc kết quả & kiểm chứng 3 góc: ")

add_figure(doc, c_tb, 10, "Testbench mô phỏng AC/DC vòng hở (opamp_2stage_tb) trên Cadence Virtuoso.", width_in=3.8)
add_figure(doc, p_bode, 11, "Biểu đồ Bode (Độ lợi & Pha) hở vòng đo bằng Spectre ở 3 góc NN, SS, FF.", width_in=5.8)

add_h2(doc, "3. Testbench 2 — Mô phỏng quá độ Transient Unity-Gain (opamp_2stage_tran_tb).")
add_body(doc, "Testbench opamp_2stage_tran_tb (Hình 12) mắc Op-Amp theo cấu hình bộ đệm hệ số 1 để kiểm tra khả năng bám xung, tốc độ Slew Rate, độ vọt lố Overshoot và thời gian xác lập.")
add_dash(doc, "Tạo Cell opamp_2stage_tran_tb/schematic. Gọi symbol opamp_2stage, nối trực tiếp dây VOUT hồi tiếp về VINN. Đặt V0 (vdc = 1.2 V, chú ý xóa trống trường AC Magnitude), I1 (idc = 20u), tải C1 (cap = 2p). Tại VINP, đặt nguồn xung V1 (analogLib/vpulse) với thông số: Voltage 1 = 0.4 V, Voltage 2 = 0.8 V, Delay time td = 200n, Rise time tr = 1n, Fall time tf = 1n, Pulse width pw = 1u, Period per = 2u. Nhấn Shift+X.", bold_prefix="Bước 1 — Dựng Testbench quá độ: ")
add_dash(doc, "Trong ADE L, chọn Analyses => Choose... => tran: nhập Stop Time = 2.5u, Accuracy Defaults = conservative → OK. Chọn plot hai nút VINP và VOUT, chạy mô phỏng lần lượt cho 5 góc NN, SS, FF, SF, FS.", bold_prefix="Bước 2 — Cấu hình phân tích Transient: ")
add_dash(doc, "Dùng Calculator đo slewRate (10%–90%), overshoot và settlingTime (1% và 0.1%). Tại góc NN (Hình 13), mạch xác lập chuẩn tại 0.4001 V và 0.8001 V, đạt SR+ = 27.20 V/µs, SR− = 33.25 V/µs, Overshoot = 8.12% và thời gian xác lập 1% chỉ 26.6 ns (0.1% là 37.4 ns).", bold_prefix="Bước 3 — Phân tích dạng sóng: ")

add_figure(doc, c_tran_tb, 12, "Testbench Transient Unity-Gain (opamp_2stage_tran_tb).", width_in=3.8)
add_figure(doc, p_tran, 13, "Đáp ứng quá độ toàn chu kỳ (trái) và phóng to sườn lên (phải) ở góc NN, 27°C.", width_in=5.8)

add_h2(doc, "4. Testbench 3 & 4 — Đo ICMR, Offset VOS, Output Swing và Pole-Zero thực.")
add_body(doc, "Để đo chính xác dải đồng pha ngõ vào, điện áp lệch DC, biên độ ngõ ra vòng hở và tọa độ cực–không nội tại không bị nhiễu bởi L0/C0, em xây dựng hai testbench độc lập (Hình 14 và Hình 15):")
add_dash(doc, "Tạo Cell opamp_2stage_icmr_tb mắc Unity-Gain (VOUT → VINN), đặt V0 = vdd_val (1.2 V) và V1 = vcm. Trong ADE L bật phân tích dc, tích Sweep Variable = Design Variable (vcm), quét Linear từ 0 đến 1.2 (bước 10m). Quan sát đường VOUT theo VCM và vùng hoạt động region của cả 8 MOSFET: mạch giữ 8/8 MOS bão hòa trong [0.16 V, 0.75 V], bám tuyến tính ≥ 0.99 trong [0.185 V, 1.185 V], và tại VCM = 0.6 V có Offset hệ thống VOS = VOUT − VIN = −9.2 µV.", bold_prefix="Testbench 3 — ICMR & Offset DC (opamp_2stage_icmr_tb): ")
add_dash(doc, "Tạo Cell opamp_2stage_swing_tb vòng hở thuần túy (bỏ hẳn L0, C0), đặt hai nguồn vi sai đối xứng V1 = 0.6 + vid/2 (acm = 1) vào VINP và V2 = 0.6 − vid/2 vào VINN. (a) Chạy dc sweep biến vid từ −5m đến +5m (bước 10u) để vẽ đặc tuyến truyền đạt VOUT(vid) và đạo hàm độ lợi Av = dVOUT/dvid (Hình 16 phải), xác định biên độ tuyến tính [0.2133 V, 1.0079 V] tại −6 dB (66.2% VDD) và [0.1872 V, 1.0312 V] tại Av ≥ 50 dB. (b) Gán vid = 9.2u (đưa VOUT = 0.6000 V), chọn Analyses => pz (Output = voltage, Positive Output Node = /VOUT, Input = voltage source V1) → đọc Results => Print => Pole Zero Summary thu được chính xác: fp1 = −49.74 kHz, fp2 = −83.39 MHz, fz = −482.94 MHz (LHP), fp,mirror = −1.072 GHz.", bold_prefix="Testbench 4 — Output Swing & Pole-Zero thực (opamp_2stage_swing_tb): ")

add_two_figures(
    doc,
    c_icmr_tb, 14, "Testbench đo ICMR & Offset (opamp_2stage_icmr_tb).", 3.1,
    c_sw_tb,   15, "Testbench đo Output Swing & PZ (opamp_2stage_swing_tb).", 3.1
)
add_figure(doc, p_icmr_sw, 16, "Đặc tuyến ICMR Unity-Gain (trái) và Output Swing cùng độ lợi vòng hở (phải) ở góc NN.", width_in=6.0)

add_h2(doc, "5. Testbench 5 & 6 — Đo CMRR, PSRR+/PSRR−, Noise, Quét tải CL và 13 góc PVT.")
add_body(doc, "Hai testbench cuối (Hình 17 và Hình 18) hoàn thiện bức tranh kiểm chứng toàn diện theo tiêu chuẩn thiết kế analog công nghiệp:")
add_dash(doc, "Tạo Cell opamp_2stage_cmrr_tb: đặt nguồn Vcm (vdc = 0.6, acm = 1) vào VINP, nối tụ Ccm = 1G F giữa VINP và VINN để tạo tín hiệu AC đồng pha thuần túy trên cả hai ngõ vào, và nối L0 = 1G H từ VOUT về VINN giữ cân bằng DC. Chạy phân tích ac (1 Hz – 1 GHz) đo độ lợi đồng pha Acm(f), sau đó tính CMRR(f) = 20·log10(|Adm(f)/Acm(f)|) → đạt 66.18 dB phẳng từ DC đến > 1 MHz (Hình 19 trái).", bold_prefix="Testbench 5 — CMRR (opamp_2stage_cmrr_tb): ")
add_dash(doc, "Tạo Cell opamp_2stage_psrr_tb với 3 nguồn AC tham số hóa: V_VDD (vdd_val, ac_vdd), V_VSS (0, ac_vss), V_IN (vcm_val, ac_vin) và tụ tải C1 = cl_val. Thực hiện 4 phép đo liên tiếp trong ADE L:", bold_prefix="Testbench 6 — PSRR+, PSRR−, Noise, CL Sweep & PVT (opamp_2stage_psrr_tb): ")
add_dash(doc, "Chạy ac lần lượt với (ac_vin=1, ac_vdd=0, ac_vss=0) để lấy Adm; (0, 1, 0) lấy Avdd → PSRR+ = |Adm/Avdd| = 83.34 dB @ DC; (0, 0, 1) lấy Avss → PSRR− = |Adm/Avss| = 64.12 dB @ DC (Hình 19 phải).", bold_prefix="Đo PSRR+ và PSRR−: ", level=1)
add_dash(doc, "Giữ ac_vin = 1, bật Analyses => noise (1 Hz – 100 MHz, Output = /VOUT, Input Source = V_IN). Vẽ mật độ nhiễu quy đổi ngõ vào (Hình 20 trái: 159.9 nV/√Hz @ 1 kHz, nền nhiệt 15.56 nV/√Hz, fc ≈ 91 kHz, tích phân 51.92 µVrms) và mở Results => Print => Noise Summary để thấy cặp M3/M4 chiếm 74.37% nhiễu 1/f.", bold_prefix="Phân tích Nhiễu (Noise): ", level=1)
add_dash(doc, "Mở Tools => Parametric Analysis, chọn biến cl_val với danh sách giá trị \"0.5p 1p 2p 5p 10p\" rồi chạy quét AC → biên pha biến thiên từ 83.53° (0.5 pF) đến 65.56° (2 pF) và 48.21° (5 pF) (Hình 20 phải).", bold_prefix="Quét độ nhạy tụ tải CL: ", level=1)
add_dash(doc, "Lần lượt thay đổi tổ hợp Section (NN/SS/FF/SF/FS), vdd_val (1.08 / 1.20 / 1.32 V, vcm_val = vdd_val/2) và Temperature (−40 / 27 / 85°C) trên 13 góc PVT (Hình 21). Trên cả 13 góc, độ lợi DC giữ 59.11–59.86 dB, UGBW đạt 28.60–63.82 MHz, PM luôn > 56° (56.24°–72.75°) và công suất 171.6–222.3 µW.", bold_prefix="Kiểm chứng ma trận 13 góc PVT: ", level=1)

add_two_figures(
    doc,
    c_cmrr_tb, 17, "Testbench đo CMRR (opamp_2stage_cmrr_tb).", 3.1,
    c_psrr_tb, 18, "Testbench đo PSRR+/PSRR−, Noise, CL & PVT (opamp_2stage_psrr_tb).", 3.1
)
add_figure(doc, p_cmrr_psrr, 19, "Đáp ứng tần số của CMRR (trái) và PSRR+ / PSRR− (phải) từ 1 Hz đến 1 GHz (Spectre, NN).", width_in=6.0)
add_figure(doc, p_noise_cl, 20, "Mật độ phổ nhiễu quy đổi ngõ vào (trái) và độ nhạy biên pha theo tụ tải CL (phải).", width_in=6.0)
add_figure(doc, p_pvt_tran, 21, "Đáp ứng quá độ 5 góc quy trình (trái) và tổng hợp UGBW / Phase Margin trên 13 góc PVT (phải).", width_in=6.0)

# ==============================================================================
# V: QUY TRÌNH THIẾT KẾ VẬT LÝ (LAYOUT XL) VÀ KIỂM CHỨNG ASSURA.
# ==============================================================================
add_h1(doc, "V: QUY TRÌNH THIẾT KẾ VẬT LÝ (LAYOUT XL) VÀ KIỂM CHỨNG ASSURA.", page_break=True)

add_h2(doc, "1. Khởi tạo Layout tự động từ Schematic bằng Virtuoso Layout XL.")
add_body(doc, "Khi toàn bộ 6 testbench Schematic đã đạt yêu cầu kỹ thuật, em chuyển sang bước thiết kế mặt nạ vật lý trực tiếp từ cửa sổ opamp_2stage/schematic để đảm bảo đồng bộ kết nối (Connectivity-Driven Layout):")
add_cmd(doc, "Launch => Layout XL => Create New => Connectivity => Generate => All From Source...")
add_dash(doc, "Từ cửa sổ opamp_2stage/schematic, chọn Launch => Layout XL. Ở hộp thoại Startup Option, chọn Layout = Create New, Configuration = Automatic → nhấn OK.", bold_prefix="Bước 1: ")
add_dash(doc, "Ở hộp thoại New File, giữ nguyên Library = OpAmp_90nm, Cell = opamp_2stage, View = layout, Type = layout → nhấn OK để mở cửa sổ Virtuoso Layout Suite XL.", bold_prefix="Bước 2: ")
add_dash(doc, "Trong cửa sổ Layout XL, chọn Connectivity => Generate => All From Source...; tích chọn đầy đủ 3 mục I/O Pins, Instances và PR Boundary rồi nhấn OK. Toàn bộ 8 MOSFET multi-finger, tụ mimcap Cc, điện trở resnsnpoly Rz và 6 chân Pin sẽ tự động xuất hiện dưới khung PR Boundary kèm các đường dẫn hướng kết nối (Flightlines).", bold_prefix="Bước 3: ")
add_dash(doc, "Nhấn tổ hợp phím Shift + F để hiển thị chi tiết toàn bộ các lớp đa giác bên trong từng PCell (Nwell, Oxide, Poly, Cont, Metal1, CapMetal...) và nhấn phím e (Display Options) để đặt lưới vẽ Grid = 0.005 µm đúng chuẩn gpdk090.", bold_prefix="Bước 4: ")

add_h2(doc, "2. Quy hoạch mặt bằng (Floorplanning) và đặt tiếp điểm giếng/đế (Well/Sub Tap).")
add_body(doc, "Sắp xếp hợp lý các khối linh kiện bằng phím m (Move) và r (Rotate) là yếu tố quyết định độ gọn diện tích và tránh xung đột dây dẫn:")
add_dash(doc, "Xếp thẳng hàng 5 transistor PMOS (M8, M5, M1, M2, M7 theo thứ tự từ trái sang phải ở hàng trên Y = 0 µm) để hợp nhất thành một vùng giếng Nwell liên tục, tiết kiệm diện tích và giảm sụt áp nguồn.", bold_prefix="Bước 1 — Dải hàng PMOS phía trên: ")
add_dash(doc, "Xếp thẳng hàng 3 transistor NMOS (M3, M4, M6 ở hàng dưới Y = −11 µm) thẳng cột tương ứng dưới M1, M2 và M7 để rút ngắn tối đa chiều dài đường tín hiệu nhạy cảm N1, N2 và VOUT.", bold_prefix="Bước 2 — Dải hàng NMOS phía dưới: ")
add_dash(doc, "Đặt điện trở Rz (resnsnpoly, xoay R90) ở góc trên bên phải (X = 68 µm, Y = 7 µm) và tách biệt hoàn toàn tụ bù Miller Cc (mimcap kích thước lớn 31.6 × 31.6 µm, xoay R90) xuống góc dưới bên phải (X = 88 µm, Y = −52 µm) nhằm ngăn mọi đường bus Metal3 chạy cắt ngang bản tụ gây lỗi DRC hoặc nhiễu xuyên âm.", bold_prefix="Bước 3 — Bố trí khối thụ động Rz và Cc: ")
add_dash(doc, "Nhấn phím o (Create Via) để đặt 5 tiếp điểm giếng M1_NWELL nằm gọn trong vùng Nwell và nối trực tiếp lên thanh VDD; đặt 4 tiếp điểm đế M1_PSUB gần hàng NMOS và gần cực thân B của Rz rồi nối trực tiếp xuống thanh VSS. Đây là bước bắt buộc để chống khóa chốt (latch-up) và vượt qua kiểm tra Assura LVS.", bold_prefix="Bước 4 — Đặt tiếp điểm giếng N-well và đế P-sub: ")

add_h2(doc, "3. Đi dây đa lớp (Metal1 – Metal3), tạo chân Pin và gom khung prBoundary.")
add_body(doc, "Sử dụng hệ 3 lớp kim loại chuẩn (Metal1, Metal2, Metal3) kết hợp quy tắc trực giao (Metal1 cục bộ, Metal2 chạy dọc, Metal3 chạy ngang) giúp layout sạch tuyệt đối, không chập chéo:")
add_table(
    doc,
    ["Lớp vẽ / Via", "Hướng & Chức năng định tuyến trong opamp_2stage/layout"],
    [
        ["Poly + Via M1_PO", "Gom các ngón cực cổng (Gate fingers) của từng MOSFET ở cạnh trên rồi chuyển lên Metal1 bằng via M1_PO (bên trái mỗi transistor)."],
        ["Metal1 (bề rộng ≥ 0.14–0.24 µm)", "Gom toàn bộ các ngón cực nguồn (Source bus phía trên) và cực máng (Drain bus phía dưới) của từng MOSFET; nối trực tiếp các cụm tap M1_NWELL / M1_PSUB."],
        ["Metal2 + Via M2_M1 & M3_M2", "Đóng vai trò cầu nối dọc (bề rộng 0.24 µm) đưa từng cực S, D, G từ Metal1 lên/xuống đúng rãnh ngang quy định trên Metal3."],
        ["Metal3 (Các rãnh ngang Y cố định)", "Tách riêng 10 rãnh song song không giao cắt: VDD (+5.2 µm), IBIAS (+4.2 µm), VTAIL (−2.2 µm), VINN (−3.2 µm), VINP (−4.2 µm), N1 (−5.2 µm), N2 (−6.2 µm), VOUT (−7.2 µm), NZ (−8.2 µm) và VSS (−14.5 µm)."],
    ],
    col_widths=[1.85, 4.75],
    align_center_from=2,
    font_size=8.6
)
add_dash(doc, "Đặt đủ 6 chân I/O (VDD, VSS, IBIAS, VINP, VINN, VOUT) bằng Create => Pin... (tích Display Pin Name) trên đúng lớp kim loại nối tương ứng (Metal3 pin/drawing), khớp chính xác chính tả tên chân với Schematic.", bold_prefix="Bước 1 — Gắn nhãn chân Pin: ")
add_dash(doc, "Dùng Edit => Stretch (phím s) hoặc cập nhật khung prBoundary bao gọn toàn bộ thiết kế với kích thước cuối cùng 92.0 × 62.5 µm (Hình 22). Chọn File => Save để lưu layout.", bold_prefix="Bước 2 — Gom khung prBoundary và lưu: ")
add_figure(doc, c_lay, 22, "Layout hoàn chỉnh của opamp_2stage (92.0 × 62.5 µm, 3 lớp kim loại) trên Virtuoso Layout XL.", width_in=4.0)

add_h2(doc, "4. Kiểm tra quy tắc thiết kế (Assura DRC).")
add_body(doc, "Sau khi hoàn thiện layout, bắt buộc phải kiểm tra toàn bộ 6.800 luật hình học của công nghệ 90 nm bằng Assura DRC:")
add_cmd(doc, "Assura => Run DRC...")
add_dash(doc, "Trong cửa sổ Layout, chọn Assura => Run DRC... (nếu thanh menu chưa có mục Assura, vào Launch => Plugins => Assura).", bold_prefix="Bước 1: ")
add_dash(doc, "Điền Run Name = opamp_drc, Run Directory = /tmp/assura_drc (hoặc thư mục làm việc), chọn Technology = gpdk090 (tự động nạp Rules File \"/home/buet/cadence/gpdk090_v4.6/assura/drc.rul\"), tích kiểm tra lưới 0.005 µm (flagOffGrid) và góc không phải 45° (flagNon45), rồi nhấn OK.", bold_prefix="Bước 2: ")
add_dash(doc, "Khi quá trình hoàn tất, nhấn Yes để mở cửa sổ báo lỗi Error Layer Window (ELW). Nếu có lỗi, chọn từng luật và nhấn mũi tên zoom tới vị trí vi phạm để nới khoảng cách/mở rộng kim loại, lưu layout và chạy lại DRC cho đến khi thông báo \"No DRC errors found\" (thực tế dự án đạt PASS: 0 lỗi trên 6.800 luật, tệp opamp_drc.err = 0 byte).", bold_prefix="Bước 3: ")

add_h2(doc, "5. Kiểm tra đối chiếu Layout với Schematic (Assura LVS).")
add_body(doc, "DRC sạch chỉ đảm bảo đúng luật hình học; bước Assura LVS xác minh mạch vật lý khớp 100% về sơ đồ kết nối và kích thước với Schematic:")
add_cmd(doc, "Assura => Run LVS...")
add_dash(doc, "Chọn Assura => Run LVS... từ cửa sổ Layout.", bold_prefix="Bước 1: ")
add_dash(doc, "Nhập Run Name = opamp_lvs, chọn Technology = gpdk090 (tự động nạp extract.rul, compare.rul và bind.rul từ /home/buet/cadence/gpdk090_v4.6/assura/). Kiểm tra nguồn Schematic = OpAmp_90nm / opamp_2stage / schematic và Layout = OpAmp_90nm / opamp_2stage / layout → nhấn OK.", bold_prefix="Bước 2: ")
add_dash(doc, "Mở cửa sổ LVS Debug / tệp báo cáo opamp_lvs.cls: xác nhận kết quả \"Schematic and Layout Match\" với 0 lỗi Net, 0 lỗi Device, 0 lỗi Pin và 0 lỗi Parameter (thực tế dự án đạt MATCH 100%).", bold_prefix="Bước 3: ")

add_h2(doc, "6. Trích xuất ký sinh hậu layout (Assura QRC / RCX) — Bước mở rộng.")
add_body(doc, "Sau khi cả DRC và LVS đều sạch tuyệt đối, quy trình chuẩn tiếp theo để hoàn thiện tape-out (hiện đang ở trạng thái sẵn sàng thực hiện mở rộng cho dự án) gồm 2 bước:")
add_cmd(doc, "Assura => Run QRC (hoặc Run RCX) => Output: av_extracted")
add_dash(doc, "Chạy trích xuất ký sinh: mở Assura => Run QRC..., chọn Run Name = opamp_lvs (kế thừa dữ liệu LVS vừa chạy), tab Output chọn Extracted View = av_extracted, tab Extraction chọn kiểu R + C + CC (điện trở dây, tụ nền và tụ ghép chéo) với Ref Node = VSS → nhấn OK để sinh view opamp_2stage/av_extracted.", bold_prefix="Bước 1 — Trích xuất mạng RC ký sinh: ")
add_dash(doc, "Mô phỏng hậu layout (Post-Layout Simulation): tạo Cell View kiểu config cho testbench (ví dụ opamp_2stage_tb/config) bằng Hierarchy Editor, đổi View To Use của cell opamp_2stage từ \"schematic\" sang \"av_extracted\", lưu config rồi mở ADE L chạy lại AC/Transient để so sánh trực tiếp độ suy giảm UGBW và Phase Margin do ký sinh dây dẫn gây ra.", bold_prefix="Bước 2 — Chạy mô phỏng hậu layout bằng Hierarchy Editor: ")

# ==============================================================================
# VI: CHECKLIST TỔNG HỢP VÀ XỬ LÝ LỖI THƯỜNG GẶP.
# ==============================================================================
add_h1(doc, "VI: CHECKLIST TỔNG HỢP VÀ XỬ LÝ LỖI THƯỜNG GẶP.", page_break=True)

add_h2(doc, "1. Checklist 12 bước kiểm tra nhanh quy trình thiết kế trên Cadence Virtuoso:")
add_table(
    doc,
    ["Bước", "Giai đoạn thực hiện", "Thao tác / Lệnh chính", "Tiêu chí hoàn thành (Dự án OpAmp_90nm)"],
    [
        ["01", "Khởi động Virtuoso", "Open in Terminal → virtuoso &", "Mở CIW & Library Manager không lỗi license"],
        ["02", "Tạo thư viện & gắn PDK", "File => New => Library → gpdk090", "Thư viện OpAmp_90nm gắn thành công gpdk090"],
        ["03", "Vẽ Schematic lõi", "i, q, p, w, l, Shift+X", "opamp_2stage đủ 10 linh kiện, 6 pin, 0 lỗi schCheck"],
        ["04", "Đóng gói Symbol", "Create => Cellview => From Cellview", "Symbol tam giác chuẩn 6 chân, 0 lỗi"],
        ["05", "Cấu hình ADE L", "Setup => Model Libraries (gpdk090.scs)", "Nạp đúng các góc NN, SS, FF, SF, FS"],
        ["06", "Mô phỏng DC & AC", "opamp_2stage_tb (dc + ac)", "8/8 MOS bão hòa; 59.62 dB / 42.71 MHz / 65.56°"],
        ["07", "Mô phỏng Transient", "opamp_2stage_tran_tb (tran 5 góc)", "SR+ 27.2 / SR− 33.25 V/µs; OS 8.12%; ts 26.6 ns"],
        ["08", "Đo ICMR, Swing & PZ", "icmr_tb & swing_tb (dc sweep + pz)", "ICMR 0.16–0.75 V; VOS −9.2 µV; fp2 −83.4 MHz"],
        ["09", "Đo CMRR/PSRR/Noise/PVT", "cmrr_tb & psrr_tb (13 góc PVT)", "CMRR 66.2 dB; PSRR+ 83.3 dB; PM > 56° mọi PVT"],
        ["10", "Bố trí Layout XL", "Launch => Layout XL → Generate All", "3 lớp kim loại, 92.0 × 62.5 µm, đủ tap & pin"],
        ["11", "Kiểm chứng DRC & LVS", "Assura => Run DRC / Run LVS", "DRC PASS (0/6.800 luật); LVS MATCH 100%"],
        ["12", "Hậu layout (Mở rộng)", "Assura => Run QRC + Hierarchy Editor", "Sẵn sàng trích xuất av_extracted & post-layout sim"],
    ],
    col_widths=[0.48, 1.38, 2.04, 2.70],
    align_center_from=0,
    font_size=8.2
)

add_h2(doc, "2. Các lỗi thực tế thường gặp và cách khắc phục:")
add_body(doc, "Trong quá trình trực tiếp thực hành dự án opamp_2stage trên Cadence Virtuoso IC6.1.5, em đã tổng hợp 6 lỗi phổ biến nhất kèm cách xử lý dứt điểm:", space_after=3)
add_dash(doc, "Không tự ghi đè biến CDS_LIC_FILE bằng giá trị lạ; luôn chạy \"source ~/.bashrc\" trước khi gọi \"virtuoso\" để nạp đúng tệp bản quyền /home/buet/cadence/IC615/ic6151license.dat.", bold_prefix="Lỗi không mở được Schematic/Layout (License DB-320001): ")
add_dash(doc, "Các thư mục dữ liệu mô phỏng Spectre (~/simulation/*) phình rất nhanh khi chạy nhiều góc PVT/Transient. Hãy chuyển Project Directory trong ADE L sang vùng đĩa rộng (như /dev/shm/opamp_work/sim) và dọn định kỳ các tệp psf cũ.", bold_prefix="Lỗi \"No space left on device\" do đầy ổ đĩa gốc /dev/sda1: ")
add_dash(doc, "Khi sửa Total Width trực tiếp, hàm callback của gpdk090 dễ tự đặt lại số ngón fingers hoặc diện tích tiếp giáp ad/as. Luôn nhập theo thứ tự L → fw → fingers → tích editAreaPerim rồi kiểm tra lại toàn bộ thông số bằng phím q.", bold_prefix="Lỗi tự reset kích thước MOSFET trong gpdk090: ")
add_dash(doc, "Nếu nguồn DC cấp VDD (V0) vẫn còn giá trị AC Magnitude = 1 từ lần sao chép trước, tín hiệu gợn nguồn sẽ cộng lẫn vào phép đo AC/PSRR. Cần kiểm tra kỹ chỉ duy nhất 1 nguồn đang khảo sát có trường acm khác 0.", bold_prefix="Lỗi sai số đo AC/PSRR do sót giá trị AC Magnitude trên nguồn VDD: ")
add_dash(doc, "Bỏ quên chân thân B của resnsnpoly (không nối VSS) hoặc quên đặt tiếp điểm M1_NWELL (lên VDD) và M1_PSUB (xuống VSS) là nguyên nhân hàng đầu khiến Assura LVS báo lỗi \"Substrate/Bulk net mismatch\".", bold_prefix="Lỗi LVS do thiếu chân thân Rz hoặc thiếu tiếp điểm giếng/đế: ")
add_dash(doc, "Tụ mimcap sử dụng lớp kim loại trên cùng (CapMetal/Metal3–Metal4); tuyệt đối không kéo dây bus Metal3 chạy đè ngang qua vùng tụ Cc mà phải quy hoạch đặt tụ Cc tách riêng hẳn ở góc phải dưới của floorplan.", bold_prefix="Lỗi DRC ngắn mạch trên tụ bù Miller mimcap: ")

# ==============================================================================
# TÀI LIỆU THAM KHẢO.
# ==============================================================================
add_h1(doc, "TÀI LIỆU THAM KHẢO.", page_break=False)

refs = [
    'Tài liệu hướng dẫn thực hành nội bộ. "Hướng dẫn sử dụng phần mềm Cadence Virtuoso (IC6.1.5 — gpdk090)." Tài liệu môn Thiết kế vi mạch, 2026.',
    'Cadence Design Systems, Inc. "Virtuoso Schematic Editor L/XL, Analog Design Environment (ADE L), Virtuoso Layout Suite XL & Assura Physical Verification User Guides." Cadence Design Systems, IC6.1.5 / gpdk090 v4.6.',
    'Behzad Razavi. "Design of Analog CMOS Integrated Circuits." McGraw-Hill Education, 2nd Edition, 2017, ISBN: 978-0-07-252493-2.',
    'Phillip E. Allen và Douglas R. Holberg. "CMOS Analog Circuit Design." Oxford University Press, 3rd Edition, 2011, ISBN: 978-0-19-976507-2.',
    'R. Jacob Baker. "CMOS: Circuit Design, Layout, and Simulation." Wiley-IEEE Press, 4th Edition, 2019, ISBN: 978-1-119-48151-5.',
]
for ref in refs:
    add_dash(doc, ref)

doc.save(OUT_DOCX)
print("CREATED_STEP_GUIDE_OK:", OUT_DOCX, "SIZE:", os.path.getsize(OUT_DOCX))
print("PARAGRAPHS:", len(doc.paragraphs), "TABLES:", len(doc.tables))
