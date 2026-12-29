import os
import sys
from PIL import Image
from docx import Document
from docx.shared import Inches, Pt, RGBColor, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

PROJ_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LDO_FIGS = os.path.join(PROJ_DIR, "figures")
OUT_DOCX = sys.argv[1] if len(sys.argv) > 1 else os.path.join(PROJ_DIR, "Bao_Cao_LDO_90nm.docx")

# ------------------------------------------------------------------
# 1. Crop Virtuoso GUI screenshots cleanly (or reuse already-cropped PNGs)
# ------------------------------------------------------------------
def crop_img(src, dst, box_frac):
    if not os.path.exists(src) and os.path.exists(dst):
        return dst
    im = Image.open(src)
    w, h = im.size
    l, t, r, b = box_frac
    cropped = im.crop((int(w * l), int(h * t), int(w * r), int(h * b)))
    cropped.save(dst, "PNG")
    return dst

c_sch       = crop_img(os.path.join(LDO_FIGS, "raw_ldo_shot_sch.png"),          os.path.join(LDO_FIGS, "ldo_shot_sch.png"),          (0.13, 0.21, 0.51, 0.69))
c_sym       = crop_img(os.path.join(LDO_FIGS, "raw_ldo_shot_sym.png"),          os.path.join(LDO_FIGS, "ldo_shot_sym.png"),          (0.17, 0.21, 0.47, 0.68))
c_dc_tb     = crop_img(os.path.join(LDO_FIGS, "raw_ldo_shot_dc_tb.png"),        os.path.join(LDO_FIGS, "ldo_shot_dc_tb.png"),        (0.21, 0.24, 0.94, 0.87))
c_stb_tb    = crop_img(os.path.join(LDO_FIGS, "raw_ldo_shot_stb_tb.png"),       os.path.join(LDO_FIGS, "ldo_shot_stb_tb.png"),       (0.16, 0.27, 0.49, 0.62))
c_ltran_tb  = crop_img(os.path.join(LDO_FIGS, "raw_ldo_shot_load_tran_tb.png"), os.path.join(LDO_FIGS, "ldo_shot_load_tran_tb.png"), (0.21, 0.24, 0.94, 0.87))
c_vtran_tb  = crop_img(os.path.join(LDO_FIGS, "raw_ldo_shot_line_tran_tb.png"), os.path.join(LDO_FIGS, "ldo_shot_line_tran_tb.png"), (0.21, 0.24, 0.94, 0.87))
c_psrr_tb   = crop_img(os.path.join(LDO_FIGS, "raw_ldo_shot_psrr_tb.png"),      os.path.join(LDO_FIGS, "ldo_shot_psrr_tb.png"),      (0.21, 0.24, 0.94, 0.87))
c_lay       = crop_img(os.path.join(LDO_FIGS, "raw_ldo_shot_lay.png"),          os.path.join(LDO_FIGS, "ldo_shot_lay.png"),          (0.12, 0.24, 0.51, 0.63))

p_dc_reg    = os.path.join(LDO_FIGS, "ldo_plot_dc_reg.png")
p_stb       = os.path.join(LDO_FIGS, "ldo_plot_stb_bode.png")
p_ltran     = os.path.join(LDO_FIGS, "ldo_plot_load_tran.png")
p_line_psrr = os.path.join(LDO_FIGS, "ldo_plot_line_tran_psrr.png")
p_noise_pvt = os.path.join(LDO_FIGS, "ldo_plot_noise_pvt.png")

# ------------------------------------------------------------------
# 2. Formatting helpers strictly following `my-report-word` skill:
#    - H1: UPPERCASE, Bold, Centered, Dark Teal #0E4D64
#    - H2/H3: Bold, Left-aligned, Black
#    - Body: Calibri 11pt, Justify, line_spacing 1.3, first-line indent 0.8cm
#    - Bullets: LITERAL "- " dash bullets (NEVER List Bullet, ZERO "•")
#    - Figures: Centered, continuous Hình 1..13 with caption below
#    - Tables: Clean borders, cantSplit + tblHeader
#    - Footer: Centered page number
#    - NO cover page, NO acknowledgements, NO declaration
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

def add_bullet(doc, text, bold_prefix=None):
    """Literal '- ' dash bullet with hanging indent (strict my-report-word rule)."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.left_indent = Cm(1.0)
    p.paragraph_format.first_line_indent = Cm(-0.35)
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(3)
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

def add_formula(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(5)
    r = p.add_run(text)
    r.font.name = "Cambria Math"
    r.font.size = Pt(10.5)
    r.font.bold = True
    r.font.color.rgb = TEAL
    return p

def add_menu_path(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(5)
    r = p.add_run(text)
    r.font.name = "Consolas"
    r.font.size = Pt(10)
    r.font.bold = True
    r.font.color.rgb = TEAL
    return p

def add_figure(doc, img_path, fig_num, caption, width_in=5.6):
    p_img = doc.add_paragraph()
    p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_img.paragraph_format.space_before = Pt(6)
    p_img.paragraph_format.space_after = Pt(2)
    p_img.paragraph_format.keep_with_next = True
    p_img.add_run().add_picture(img_path, width=Inches(width_in))

    p_cap = doc.add_paragraph()
    p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p_cap.paragraph_format.space_before = Pt(1)
    p_cap.paragraph_format.space_after = Pt(7)
    rb = p_cap.add_run(f"Hình {fig_num}: ")
    rb.font.name = "Calibri"
    rb.font.size = Pt(10)
    rb.font.bold = True
    rb.font.color.rgb = TEAL
    rc = p_cap.add_run(caption)
    rc.font.name = "Calibri"
    rc.font.size = Pt(10)
    rc.font.italic = True
    rc.font.color.rgb = GRAY

def add_styled_table(doc, headers, rows, col_widths_cm=None, font_size=9.5, center_cols=None):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_borders(table)
    center_cols = set(center_cols or [])

    # Header row
    hdr_row = table.rows[0]
    trPr = hdr_row._tr.get_or_add_trPr()
    trPr.append(parse_xml(f'<w:tblHeader {nsdecls("w")}/>'))
    trPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
    for j, h in enumerate(headers):
        cell = hdr_row.cells[j]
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
        if col_widths_cm:
            cell.width = Cm(col_widths_cm[j])

    # Data rows
    for i, row_data in enumerate(rows):
        row = table.rows[i + 1]
        rPr = row._tr.get_or_add_trPr()
        rPr.append(parse_xml(f'<w:cantSplit {nsdecls("w")}/>'))
        fill = "F3F8FA" if i % 2 == 1 else "FFFFFF"
        for j, val in enumerate(row_data):
            cell = row.cells[j]
            set_cell_shading(cell, fill)
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            p = cell.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER if j in center_cols else WD_ALIGN_PARAGRAPH.LEFT
            p.paragraph_format.space_before = Pt(2.5)
            p.paragraph_format.space_after = Pt(2.5)
            r = p.add_run(str(val))
            r.font.name = "Calibri"
            r.font.size = Pt(font_size)
            if str(val).startswith("PASS") or str(val).startswith("ĐẠT") or str(val).startswith("Match"):
                r.font.bold = True
                r.font.color.rgb = RGBColor(0x13, 0x7A, 0x3D)
            else:
                r.font.color.rgb = DARK
            if col_widths_cm:
                cell.width = Cm(col_widths_cm[j])

    sp = doc.add_paragraph()
    sp.paragraph_format.space_before = Pt(0)
    sp.paragraph_format.space_after = Pt(4)
    return table


def build_report():
    doc = Document()

    # Page setup: A4, clean margins
    for sec in doc.sections:
        sec.page_width = Cm(21.0)
        sec.page_height = Cm(29.7)
        sec.top_margin = Cm(2.0)
        sec.bottom_margin = Cm(2.0)
        sec.left_margin = Cm(2.2)
        sec.right_margin = Cm(2.0)
        sec.footer.is_linked_to_previous = False
        pf = sec.footer.paragraphs[0]
        pf.alignment = WD_ALIGN_PARAGRAPH.CENTER
        rf = pf.add_run()
        rf.font.name = "Calibri"
        rf.font.size = Pt(10)
        rf.font.color.rgb = GRAY
        add_page_number(rf)

    # Normal style defaults
    normal = doc.styles["Normal"]
    normal.font.name = "Calibri"
    normal.font.size = Pt(11)

    # =========================================================================
    # MỤC LỤC (Không đưa Lời cảm ơn và Lời cam đoan)
    # =========================================================================
    add_h1(doc, "MỤC LỤC", page_break=False)
    toc_items = [
        ("TÓM TẮT", True, 0.0),
        ("I: TỔNG QUAN.", True, 0.0),
        ("1: Tổng quan về mạch ổn áp sụt áp thấp (LDO) CMOS.", False, 0.6),
        ("2: Tầm quan trọng của thiết kế layout trong công nghiệp vi mạch.", False, 0.6),
        ("II: GIỚI THIỆU CHUNG VỀ MẠCH ỔN ÁP LDO 0.9 V / 10 mA TRÊN CÔNG NGHỆ CMOS 90nm.", True, 0.0),
        ("1. Giới thiệu chung.", False, 0.6),
        ("2. Nguyên lý hoạt động và phân tích tính toán kích thước (Sizing).", False, 0.6),
        ("3. Kiến trúc mạch LDO phân cấp sử dụng khối opamp_2stage.", False, 0.6),
        ("4. Điểm làm việc DC và chế độ hoạt động của các transistor.", False, 0.6),
        ("III. THỰC HÀNH THIẾT KẾ MẠCH.", True, 0.0),
        ("1. Tái sử dụng khối Error Amplifier và khảo sát đặc tính linh kiện gpdk090.", False, 0.6),
        ("2. Sơ đồ mạch nguyên lý (Schematic).", False, 0.6),
        ("3. Đóng gói (symbol).", False, 0.6),
        ("4. Kiểm tra lại mạch và mô phỏng kiểm chứng toàn diện trên Spectre.", False, 0.6),
        ("5. Thiết kế vật lý (layout) và kiểm tra Assura DRC/LVS.", False, 0.6),
        ("IV: KẾT LUẬN.", True, 0.0),
        ("1. Kết luận:", False, 0.6),
        ("2. Những khó khăn trong thời gian làm báo cáo:", False, 0.6),
        ("TÀI LIỆU THAM KHẢO.", True, 0.0),
    ]
    for title, is_bold, ind in toc_items:
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(ind)
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        r = p.add_run(title)
        r.font.name = "Calibri"
        r.font.size = Pt(10.5)
        r.font.bold = is_bold
        r.font.color.rgb = TEAL if is_bold else DARK

    # =========================================================================
    # TÓM TẮT
    # =========================================================================
    add_h1(doc, "TÓM TẮT", page_break=True)
    add_body(
        doc,
        "Báo cáo này trình bày quy trình thiết kế, tính toán kích thước linh kiện (sizing), mô phỏng kiểm chứng đa góc trên Spectre và hiện thực mặt nạ vật lý phân cấp (hierarchical Layout XL) cho mạch ổn áp tuyến tính sụt áp thấp (Low-Dropout Regulator - LDO) 0.9 V / 10 mA trên nền công nghệ CMOS 90nm (gpdk090). Điểm nổi bật của thiết kế là tái sử dụng trực tiếp khối khuếch đại thuật toán hai tầng bù Miller (opamp_2stage) đã được kiểm chứng DRC/LVS trước đó làm tầng khuếch đại sai số (Error Amplifier), kết hợp transistor công suất PMOS nhiều ngón (MPASS, W/L = 320 µm / 200 nm) và cầu phân áp phản hồi đối xứng bằng ba điện trở đơn vị resnsppoly giống hệt nhau (10 kΩ × 3)."
    )
    add_body(
        doc,
        "Kết quả mô phỏng Spectre tại điều kiện chuẩn (VIN = 1.2 V, VREF = 0.6 V, CL = 1 µF, RESR = 1.0 Ω, góc NN, 27°C) cho thấy mạch LDO đạt điện áp ngõ ra ổn định VOUT = 0.90006 V tại tải 10 mA, điện áp sụt áp cực thấp VDO = 79.7 mV, dòng tiêu thụ tĩnh IQ = 183.8–193.0 µA (hiệu suất dòng đạt 98.11%), độ điều chỉnh tải Load Regulation = 0.057 mV/mA và độ điều chỉnh nguồn Line Regulation = 2.02 mV/V. Phân tích độ ổn định vòng kín (Spectre STB qua iprobe) xác nhận biên độ pha PM đạt 67.73°–86.96° trên toàn dải tải 0–10 mA và giữ trên 76.33° trên toàn bộ ma trận PVT 13 góc. Quá độ tải 0.1 ↔ 10 mA (tr = tf = 100 ns) chỉ gây sụt áp -8.90 mV và vọt lố +6.13 mV; PSRR đạt 54.66 dB tại 1 kHz và 48.13 dB tại 100 kHz; tổng nhiễu ngõ ra tích phân (10 Hz – 10 MHz) chỉ 51.49 µVrms. Mặt nạ vật lý phân cấp ldo_90nm có kích thước gọn 128.0 × 70.0 µm (0.00896 mm²), vượt qua Assura DRC với 0 lỗi trên 6.800 luật và Assura LVS Match 100% ở cả hai cấp phân cấp."
    )

    # =========================================================================
    # I: TỔNG QUAN.
    # =========================================================================
    add_h1(doc, "I: TỔNG QUAN.", page_break=False)

    add_h2(doc, "1: Tổng quan về mạch ổn áp sụt áp thấp (LDO) CMOS.")
    add_body(
        doc,
        "Công nghệ CMOS (Complementary Metal-Oxide-Semiconductor) là nền tảng của các hệ thống vi mạch tích hợp hiện đại (SoC), nơi hàng chục miền nguồn tương tự, RF và số hoạt động song song với yêu cầu khắt khe về nhiễu nguồn và hiệu suất năng lượng. Trong hệ thống quản lý nguồn (PMIC), bộ ổn áp tuyến tính sụt áp thấp (Low-Dropout Regulator - LDO) đóng vai trò tạo ra mức điện áp một chiều sạch, ít gợn sóng và ổn định trước biến thiên của điện áp nguồn vào (VIN), dòng tải (IL), quá trình chế tạo và nhiệt độ (PVT)."
    )
    add_body(
        doc,
        "Khác với bộ ổn áp tuyến tính truyền thống dùng transistor lưỡng cực NPN cần chênh lệch điện áp vào-ra (dropout voltage) lớn hơn 1.5–2 V, LDO CMOS sử dụng transistor công suất PMOS mắc cực nguồn chung (Common-Source) cho phép duy trì khả năng ổn áp ngay cả khi hiệu điện áp VIN - VOUT chỉ còn khoảng 80–200 mV. Nhờ ưu điểm không sinh nhiễu chuyển mạch, không cần cuộn cảm cồng kềnh và khả năng khử nhiễu nguồn (PSRR) cao, LDO luôn được đặt ở tầng sau cùng để cấp nguồn cho các khối nhạy cảm như bộ dao động PLL, bộ chuyển đổi ADC/DAC, mạch cảm biến tương tự và lõi vi xử lý điện áp thấp."
    )
    add_body(doc, "Mạch ổn áp LDO (ldo_90nm) được thiết kế trong báo cáo này bao gồm 5 chân giao tiếp chính:", indent=False, space_after=2)
    add_bullet(doc, "Chân nguồn đầu vào (1.10 V – 1.32 V, danh định 1.20 V), cấp điện cho cả khối khuếch đại sai số và cực nguồn của transistor công suất PMOS.", bold_prefix="VIN (inputOutput): ")
    add_bullet(doc, "Chân điện áp chuẩn đầu vào (0.60 V), có thể lấy từ mạch Bandgap Reference trên chip, nằm đúng tâm vùng làm việc tuyến tính của tầng vi sai PMOS.", bold_prefix="VREF (input): ")
    add_bullet(doc, "Chân dòng phân cực tham chiếu (20 µA) cấp vào gương dòng bias của khối khuếch đại sai số opamp_2stage.", bold_prefix="IBIAS (input): ")
    add_bullet(doc, "Chân điện áp ngõ ra đã được ổn áp (0.90 V danh định, dòng tải 0–10 mA, mắc tụ tải ngoài CL = 1 µF có điện trở nối tiếp tương đương RESR = 1.0 Ω).", bold_prefix="VOUT (output): ")
    add_bullet(doc, "Chân đất chuẩn (0 V), nối đế bán dẫn (substrate) và đầu dưới của cầu phân áp phản hồi.", bold_prefix="VSS (inputOutput): ")

    add_h2(doc, "2: Tầm quan trọng của thiết kế layout trong công nghiệp vi mạch.")

    add_h3(doc, "2.1. Layout là bước cuối then chốt trước khi chế tạo.")
    add_bullet(doc, "Layout (thiết kế mặt nạ vật lý) chuyển đổi sơ đồ nguyên lý (schematic) thành các lớp hình học quang khắc (lithography masks) dùng để chế tạo trực tiếp chip trên tấm silicon.")
    add_bullet(doc, "Với mạch nguồn tương tự như LDO, mọi chi tiết từ số ngón transistor công suất, độ rộng dây dẫn dòng tải lớn, mảng via song song đến vị trí đặt khối khuếch đại sai số và điện trở phản hồi đều quyết định độ chính xác và độ bền thực tế của chip.")

    add_h3(doc, "2.2. Ảnh hưởng trực tiếp đến các yếu tố quan trọng.")
    add_h4(doc, "a. Hiệu suất mạch (performance)")
    add_bullet(doc, "Điện trở đường dây kim loại trên tuyến VIN -> MPASS -> VOUT gây sụt áp ký sinh (IR-drop), làm tăng trực tiếp điện áp dropout và suy giảm Load Regulation khi dòng tải đạt 10 mA.")
    add_bullet(doc, "Sự khớp nhau (matching) về hướng đặt và kích thước giữa các điện trở R1 và R2 quyết định trực tiếp độ chính xác của điện áp ngõ ra VOUT trên toàn bộ wafer.")

    add_h4(doc, "b. Diện tích và chi phí")
    add_bullet(doc, "Bố trí phân cấp gọn gàng giữa khối opamp_2stage, transistor công suất nhiều ngón MPASS và cụm điện trở phản hồi giúp tiết kiệm diện tích silicon và giảm chi phí chế tạo trên mỗi đế chip.")
    add_bullet(doc, "Trong báo cáo này, toàn bộ mạch LDO hoàn chỉnh chỉ chiếm diện tích 128.0 × 70.0 µm (0.00896 mm²), rất nhỏ gọn để tích hợp làm LDO cục bộ trong SoC.")

    add_h4(doc, "c. Công suất tiêu thụ")
    add_bullet(doc, "Tối ưu bố trí dây dẫn và phân tầng kim loại giúp giảm điện dung ký sinh tại nút cực cổng VG của MPASS, giảm dòng nạp/xả động trong quá trình quá độ tải và giữ ổn định biên độ pha.")

    add_h4(doc, "d. Độ tin cậy và sản xuất hàng loạt")
    add_bullet(doc, "Với dòng tải lớn 10 mA ở công nghệ 90nm, đường kim loại mảnh hoặc via đơn dễ bị hiện tượng dịch chuyển điện tử (electromigration - EM) và vi phạm luật via rộng (VIA1.X.1, VIA2.X.2) của nhà máy.")
    add_bullet(doc, "Sử dụng dây nguồn rộng (1.6 µm), mảng via 2×2 dự phòng và vòng tiếp xúc giếng Nwell/Psub mật độ cao giúp mạch vượt qua hoàn toàn kiểm tra DRC/LVS và đảm bảo tỷ lệ sản phẩm đạt (yield) cao khi sản xuất hàng loạt.")

    add_h3(doc, "2.3. Liên kết giữa thiết kế logic và chế tạo.")
    add_bullet(doc, "Một mạch LDO hoạt động lý tưởng ở mức schematic vẫn có thể dao động hoặc lệch điện áp ngõ ra nếu layout bị nối nhầm chân, thiếu tiếp xúc thân (body tie) hoặc xảy ra ghép nhiễu giữa đường nguồn công suất và nút phản hồi nhạy cảm VFB.")
    add_bullet(doc, "Thiết kế layout phân cấp là cầu nối bắt buộc biến thiết kế tương tự trên máy tính thành sản phẩm silicon có thể chế tạo được.")

    add_h3(doc, "2.4. Tối ưu hoá thông qua EDA.")
    add_bullet(doc, "Quy trình thiết kế sử dụng trọn bộ công cụ EDA của Cadence: Virtuoso Schematic Editor L, ADE L / OCEAN (Spectre), Virtuoso Layout Suite XL và Assura Physical Verification.")
    add_bullet(doc, "Mỗi bước kiểm chứng vật lý tự động đóng một vai trò không thể thiếu trước khi tape-out:")
    add_styled_table(
        doc,
        ["Chức năng", "Mô tả"],
        [
            ["DRC (Design Rule Check)", "Kiểm tra toàn bộ hình học layout theo 6.800 luật công nghệ gpdk090 (độ rộng tối thiểu, khoảng cách kim loại, luật mảng via trên dây rộng VIA1.X.1/VIA2.X.2, bao phủ giếng Nwell...)."],
            ["LVS (Layout Versus Schematic)", "Trích xuất netlist từ mặt nạ vật lý và đối chiếu với sơ đồ nguyên lý ở cả cấp khối con (opamp_2stage) lẫn cấp đỉnh (ldo_90nm) để đảm bảo khớp 100% thiết bị, kích thước và kết nối."],
            ["RCX (Resistance-Capacitance Extraction)", "Trích xuất điện trở và điện dung ký sinh của dây kim loại và tiếp xúc tạo view av_extracted nhằm chạy mô phỏng hậu layout (Post-Layout Simulation)."],
        ],
        col_widths_cm=[5.2, 11.4],
        font_size=9.5,
    )

    add_h3(doc, "2.5. Ví dụ thực tiễn.")
    add_bullet(doc, "Trong các chip di động và IoT (SoC 90nm/65nm/28nm), các khối thu phát RF và ADC thường dùng LDO tích hợp tại chỗ (point-of-load LDO) để cách ly nhiễu từ nguồn chuyển mạch DC-DC chính; chỉ cần sai lệch 5% tỷ số R1/R2 do layout không đối xứng sẽ làm lệch ngưỡng cấp nguồn cho toàn bộ lõi số.")
    add_bullet(doc, "Trên thực tế, các hãng bán dẫn luôn áp dụng kỹ thuật nhân bản khối khuếch đại sai số theo dạng phân cấp (hierarchical reuse) kết hợp mảng via 2×2 cho transistor công suất để vừa rút ngắn thời gian thiết kế vừa đảm bảo độ tin cậy dòng điện cao.")

    # =========================================================================
    # II: GIỚI THIỆU CHUNG VỀ MẠCH ỔN ÁP LDO 0.9 V / 10 mA TRÊN CÔNG NGHỆ CMOS 90nm.
    # =========================================================================
    add_h1(doc, "II: GIỚI THIỆU CHUNG VỀ MẠCH ỔN ÁP LDO 0.9 V / 10 mA TRÊN CÔNG NGHỆ CMOS 90nm.", page_break=True)

    add_h2(doc, "1. Giới thiệu chung.")
    add_body(
        doc,
        "Trong báo cáo này, em trình bày quá trình thiết kế hoàn chỉnh mạch ổn áp tuyến tính sụt áp thấp LDO 0.9 V / 10 mA trên thư viện công nghệ gpdk090 (CMOS 90nm) của Cadence Virtuoso, sử dụng nguồn đầu vào danh định VIN = 1.2 V (dải hoạt động 1.10 V – 1.32 V). Thay vì thiết kế lại bộ khuếch đại sai số từ đầu, em tái sử dụng nguyên bản khối khuếch đại thuật toán hai tầng bù Miller opamp_2stage đã thiết kế và kiểm chứng trước đó, qua đó minh họa quy trình thiết kế vi mạch tương tự phân cấp chuẩn công nghiệp."
    )
    add_body(doc, "Bảng các chỉ tiêu kỹ thuật mục tiêu do em thiết lập cho mạch ldo_90nm:", indent=False, space_after=3)
    add_styled_table(
        doc,
        ["Thông số kỹ thuật", "Ký hiệu", "Điều kiện", "Chỉ tiêu mục tiêu"],
        [
            ["Công nghệ chế tạo", "PDK", "Cadence Virtuoso IC6.1.5", "gpdk090 (CMOS 90nm)"],
            ["Điện áp nguồn vào", "VIN", "Hoạt động ổn áp", "1.10 V – 1.32 V (danh định 1.20 V)"],
            ["Điện áp chuẩn đầu vào", "VREF", "Tâm ICMR của opamp_2stage", "0.60 V"],
            ["Điện áp ngõ ra ổn áp", "VOUT", "IL = 0 – 10 mA", "0.90 V (±1%)"],
            ["Dải dòng tải", "IL", "Liên tục", "0 mA – 10 mA"],
            ["Tụ tải ngoài & ESR", "CL / RESR", "Tụ ceramic/tantalum ngoài chip", "1 µF / 1.0 Ω"],
            ["Điện áp sụt áp (Dropout)", "VDO", "IL = 10 mA (-1% VOUT)", "≤ 150 mV"],
            ["Dòng tiêu thụ tĩnh", "IQ", "Không tải (IL = 0 mA)", "≤ 200 µA (ηI ≥ 98% tại 10 mA)"],
            ["Độ điều chỉnh nguồn", "Line Reg", "VIN = 1.10 – 1.32 V, IL = 10 mA", "≤ 2.5 mV/V"],
            ["Độ điều chỉnh tải", "Load Reg", "IL = 0.1 – 10 mA, VIN = 1.2 V", "≤ 0.20 mV/mA"],
            ["Độ lợi vòng kín DC & PM", "DC LG / PM", "STB (IL = 0.1 – 10 mA)", "≥ 65 dB / ≥ 60°"],
            ["Quá độ tải (Load Transient)", "ΔVunder / ΔVover", "0.1 ↔ 10 mA, tr = tf = 100 ns", "≤ 50 mV"],
            ["Quá độ nguồn (Line Transient)", "ΔVline", "1.10 ↔ 1.32 V, tr = tf = 1 µs", "≤ 15 mV"],
            ["Hệ số khử nhiễu nguồn", "PSRR", "IL = 10 mA @ 1 kHz / 100 kHz", "≥ 50 dB / ≥ 35 dB"],
            ["Nhiễu ngõ ra tích phân", "Vno,rms", "10 Hz – 10 MHz, IL = 10 mA", "≤ 150 µVrms"],
            ["Kiểm tra vật lý Assura", "DRC / LVS", "Layout XL phân cấp", "0 lỗi DRC / 100% Match LVS"],
        ],
        col_widths_cm=[4.8, 2.7, 4.9, 4.2],
        font_size=9.0,
        center_cols=[1],
    )

    add_h2(doc, "2. Nguyên lý hoạt động và phân tích tính toán kích thước (Sizing).")
    add_body(
        doc,
        "Mạch LDO hoạt động theo nguyên lý vòng phản hồi âm nối tiếp-song song gồm ba khối chính: tầng khuếch đại sai số (Error Amplifier - opamp_2stage), transistor công suất PMOS (MPASS) và cầu phân áp phản hồi (R1, R2 = R2a + R2b). Dưới đây là phân tích định lượng từng bước tính chọn kích thước linh kiện."
    )

    add_h3(doc, "2.1. Phân cực phản hồi âm và tương thích với opamp_2stage.")
    add_body(
        doc,
        "Khối opamp_2stage đã thiết kế sử dụng cặp vi sai ngõ vào PMOS (M1, M2), đạt độ lợi vòng hở 59.62 dB, băng thông UGBW = 42.71 MHz, biên độ pha PM = 65.56°, vùng làm việc bão hòa 8/8 MOSFET với ICMR = [0.16 V, 0.75 V], điện áp offset hệ thống -9.2 µV tại VCM = 0.60 V và dải dao động ngõ ra tuyến tính [0.213 V, 1.008 V]. Việc chọn VREF = 0.60 V đưa khối opamp_2stage làm việc chính xác tại điểm ngọt tối ưu nhất về độ lợi và độ đối xứng."
    )
    add_body(
        doc,
        "Một điểm cực kỳ quan trọng về cực tính vòng phản hồi: transistor công suất MPASS mắc cực nguồn chung (Source nối VIN, Drain nối VOUT) là một tầng khuếch đại ĐẢO pha (khi VG tăng thì |VGS,pass| giảm, kéo dòng tải và VOUT giảm). Do opamp_2stage là khối không đảo từ chân VINP (+) đến ngõ ra VG, để toàn vòng LDO tạo thành phản hồi ÂM ổn định, ta BẮT BUỘC phải nối điện áp phản hồi VFB vào chân không đảo VINP (+) và điện áp chuẩn VREF vào chân đảo VINN (-). Khi VOUT tăng nhẹ -> VFB tăng -> VG tăng -> |VGS,pass| giảm -> dòng qua MPASS giảm -> VOUT được kéo trở về đúng 0.90 V."
    )

    add_h3(doc, "2.2. Tính toán cầu phân áp phản hồi khớp tỷ số (R1, R2a, R2b).")
    add_body(
        doc,
        "Với độ lợi vòng hở lớn, vòng phản hồi ép VFB ≈ VREF = 0.60 V. Điện áp ngõ ra VOUT được xác định bởi công thức:"
    )
    add_formula(doc, "VOUT = VREF × (1 + R1 / R2) = 0.60 × (1 + R1 / R2) = 0.90 V  ⇒  R1 / R2 = 0.5  ⇒  R2 = 2 × R1")
    add_body(
        doc,
        "Qua khảo sát mô hình điện trở trong gpdk090.scs, điện trở polysilicon P+ không silicide (resnsppoly) có điện trở vuông danh định rnspp = 400 Ω/□ (cao gấp 4 lần resnsnpoly = 100 Ω/□), giúp tiết kiệm mạnh diện tích mặt nạ. Để đạt tỷ số R1/R2 chính xác tuyệt đối và không phụ thuộc vào sai số ăn mòn biên (poly etch) hay biến thiên nhiệt độ, em thiết kế cầu phân áp từ 3 phần tử điện trở đơn vị giống hệt nhau (segW = 1.5 µm, segL = 37.5 µm, R_unit = 400 × 37.5 / 1.5 = 10 kΩ):"
    )
    add_bullet(doc, "R1 = 1 phần tử đơn vị = 10 kΩ (nối giữa VOUT và VFB).", bold_prefix="Nhánh trên: ")
    add_bullet(doc, "R2 = R2a + R2b = 2 phần tử đơn vị mắc nối tiếp = 20 kΩ (nối giữa VFB -> VMID -> VSS). Toàn bộ cực thân B của ba điện trở nối về VSS.", bold_prefix="Nhánh dưới: ")
    add_bullet(doc, "Hệ số phản hồi β = R2 / (R1 + R2) = 2/3 ≈ 0.6667 (-3.52 dB). Dòng chảy qua cầu phân áp IFB = 0.90 V / 30 kΩ = 30 µA, giữ tổng dòng tĩnh không tải IQ ≈ 163.5 µA (EA) + 30 µA (FB) ≈ 193 µA < 200 µA.", bold_prefix="Hệ số phản hồi và dòng tĩnh: ")

    add_h3(doc, "2.3. Tính chọn kích thước transistor công suất MPASS (pmos1v).")
    add_body(
        doc,
        "Transistor công suất MPASS vừa phải cung cấp đủ dòng cực đại IL,max = 10 mA tại điện áp sụt áp thấp VDO ≤ 150 mV, vừa phải có điện trở ngõ ra r_o đủ lớn để duy trì độ lợi vòng và PSRR cao, đồng thời giữ điện dung cực cổng C_gg hợp lý để không kéo cực ký sinh tại nút VG xuống quá thấp. Em chọn chiều dài kênh L = 200 nm (gấp 2 lần chiều dài tối thiểu 100 nm để giảm hiệu ứng điều biến chiều dài kênh λ và tăng r_o)."
    )
    add_body(
        doc,
        "Ở vùng tuyến tính sát ngưỡng bão hòa (dropout), điện trở dẫn kênh Ron của PMOS thỏa mãn:"
    )
    add_formula(doc, "VDO ≈ IL,max × Ron ≈ IL,max / [ µp·Cox · (W/L) · (VIN,min - VG,min - |Vthp|) ]")
    add_body(
        doc,
        "Kết quả khảo sát đặc tuyến dòng ID(VG) của pmos1v (L = 200 nm, VIN = 1.2 V, VOUT = 0.9 V) bằng Spectre cho mật độ dòng ~36.8 µA/µm tại VG = 0.60 V. Chọn tổng độ rộng kênh W = 320 µm (bố trí thành 40 ngón song song, mỗi ngón fw = 8 µm, L = 200 nm, diện tích/chu vi vùng cực ad = as = 2.24 µm², pd = ps = 16.56 µm):"
    )
    add_bullet(doc, "Tại tải cực đại IL = 10 mA (VIN = 1.2 V), điện áp điều khiển cực cổng nằm tại VG = 0.633 V — ngay giữa vùng tuyến tính có độ lợi cao nhất [0.213 V, 1.008 V] của opamp_2stage.", bold_prefix="Điểm làm việc toàn tải: ")
    add_bullet(doc, "Tại trạng thái không tải (IL = 0 mA, chỉ còn dòng phản hồi 30 µA), VG tăng lên 1.025 V, vẫn nằm trong vùng điều khiển hiệu quả của tầng ra opamp_2stage và đảm bảo 8/8 MOSFET của bộ khuếch đại sai số ở chế độ bão hòa.", bold_prefix="Điểm làm việc không tải: ")
    add_bullet(doc, "Tại chế độ sụt áp (VG kéo xuống gần ~0.15 V), điện trở dẫn Ron ≈ 7.9 Ω cho điện áp sụt áp thực tế VDO = 79.7 mV tại 10 mA (góc NN) và 123.3 mV tại góc chậm nhất SS — vượt xa chỉ tiêu ≤ 150 mV.", bold_prefix="Khả năng chịu sụt áp thấp: ")

    add_h3(doc, "2.4. Phân tích ổn định vòng kín và bù điểm không ESR.")
    add_body(
        doc,
        "Hệ thống LDO dùng opamp_2stage (vốn đã có 2 tầng khuếch đại bù Miller) nối tiếp với MPASS tạo thành hệ 3 tầng có các cực và điểm không chính như sau:"
    )
    add_bullet(doc, "Cực chủ đạo tại ngõ ra VOUT: fp,out = 1 / [2π · (r_o,pass || R_L) · CL]. Tại IL = 10 mA (r_o,pass ≈ 162 Ω, R_L = 90 Ω -> R_out ≈ 58 Ω, CL = 1 µF), fp,out ≈ 2.7 kHz; tại IL = 0.1 mA, fp,out dịch xuống rất thấp khoảng ~40 Hz.", bold_prefix="Cực thứ nhất (fp,out): ")
    add_bullet(doc, "Cực nội bộ của khối opamp_2stage (nút N2 bù Miller): fp1,EA ≈ 49.7 kHz (gần như cố định theo tải).", bold_prefix="Cực thứ hai (fp1,EA): ")
    add_bullet(doc, "Cực ký sinh tại nút cực cổng MPASS (nút VG): với C_gg,pass ≈ 1.1 pF (tương đương tải 2 pF khi thiết kế opamp_2stage), cực này nằm cao ở khoảng 10–30 MHz.", bold_prefix="Cực thứ ba (fp,gate): ")
    add_bullet(doc, "Điểm không bù từ điện trở nối tiếp tương đương (ESR) của tụ tải CL: fz,ESR = 1 / (2π · RESR · CL). Khi chọn CL = 1 µF và RESR = 1.0 Ω, điểm không nằm chính xác tại fz,ESR = 159.15 kHz, ngay phía trên fp1,EA = 49.7 kHz để bù +90° pha, giữ pha vòng kín cao vững chắc trước khi biên độ cắt trục 0 dB trên toàn bộ dải tải từ 0 mA đến 10 mA.", bold_prefix="Điểm không bù pha (fz,ESR): ")

    add_body(doc, "Bảng tổng hợp kích thước toàn bộ linh kiện trong thiết kế ldo_90nm (bao gồm cả khối con opamp_2stage):", indent=False, space_after=3)
    add_styled_table(
        doc,
        ["Khối / Linh kiện", "Loại (gpdk090)", "Vai trò", "Kích thước (W / L / fw / fingers)", "Giá trị / Dòng"],
        [
            ["I_EA (M8)", "pmos1v", "Diode gương dòng bias EA", "4 µm / 400 nm (2×2 µm)", "ID = 20 µA"],
            ["I_EA (M5)", "pmos1v", "Nguồn dòng đuôi tầng 1 EA", "8 µm / 400 nm (4×2 µm)", "ID = 40 µA"],
            ["I_EA (M1, M2)", "pmos1v", "Cặp vi sai ngõ vào EA", "12 µm / 400 nm (6×2 µm)", "ID = 20 µA/nhánh"],
            ["I_EA (M3, M4)", "nmos1v", "Gương dòng tải chủ động EA", "2 µm / 400 nm (2×1 µm)", "ID = 20 µA/nhánh"],
            ["I_EA (M7, M6)", "pmos1v / nmos1v", "Tầng khuếch đại CS thứ 2 EA", "20 µm & 10 µm / 400 nm", "ID = 100 µA"],
            ["I_EA (Cc, Rz)", "mimcap / resnsnpoly", "Mạch bù Miller nội bộ EA", "31.6×31.6 µm / 1.5×18 µm", "1.01 pF / 1.2 kΩ"],
            ["MPASS", "pmos1v", "Transistor công suất LDO", "320 µm / 200 nm (40×8 µm)", "IL = 0 – 10 mA"],
            ["R1", "resnsppoly", "Điện trở phản hồi nhánh trên", "segW=1.5 µm, segL=37.5 µm", "10 kΩ (1 unit)"],
            ["R2a, R2b", "resnsppoly", "Điện trở phản hồi nhánh dưới", "2 × (segW=1.5 µm, segL=37.5 µm)", "20 kΩ (2 units)"],
            ["CL, RESR (ngoài)", "cap / res", "Tụ ổn định ngõ ra & bù ESR", "Linh kiện ngoài chip", "1 µF / 1.0 Ω"],
        ],
        col_widths_cm=[2.8, 2.7, 4.3, 4.1, 2.7],
        font_size=8.8,
    )

    add_h2(doc, "3. Kiến trúc mạch LDO phân cấp sử dụng khối opamp_2stage.")
    add_body(
        doc,
        "Mạch ldo_90nm được tổ chức theo cấu trúc hai cấp phân cấp (hierarchical design) trong cùng thư viện OpAmp_90nm: cấp con là khối opamp_2stage (gồm 8 MOSFET, 1 tụ mimcap Cc và 1 điện trở resnsnpoly Rz đã đóng gói symbol và hoàn thiện layout 92.0 × 62.5 µm), còn cấp đỉnh ldo_90nm chỉ gọi trực tiếp symbol I_EA và kết nối với transistor công suất MPASS cùng cụm điện trở chia áp đối xứng R1, R2a, R2b. Kiến trúc này vừa đảm bảo sự sạch sẽ trong sơ đồ nguyên lý, vừa cho phép tái sử dụng nguyên khối mặt nạ vật lý của opamp_2stage trong Virtuoso Layout XL mà không phải định tuyến lại tầng khuếch đại sai số."
    )

    add_h2(doc, "4. Điểm làm việc DC và chế độ hoạt động của các transistor.")
    add_body(
        doc,
        "Trước khi chạy các phân tích động, em kiểm tra điểm làm việc tĩnh DC (dcOp và dcOpInfo) trên toàn dải dòng tải từ không tải (0 mA) đến toàn tải (10 mA) tại góc NN, 27°C, VIN = 1.20 V. Kết quả bảng dưới đây khẳng định toàn bộ 8/8 transistor trong khối opamp_2stage đều duy trì vững chắc trong vùng bão hòa (region = 2) trên toàn bộ dải tải, trong khi MPASS chuyển mượt từ vùng dưới ngưỡng (region = 3 tại tải siêu nhẹ ≤ 0.1 mA) sang vùng bão hòa mạnh (region = 2 tại 1–10 mA) với hiệu suất dòng cực đại đạt 98.11% và hiệu suất công suất đạt 73.58% (rất sát giới hạn lý thuyết VOUT/VIN = 75.0%)."
    )
    add_styled_table(
        doc,
        ["IL (mA)", "VOUT (V)", "VG (V)", "IQ (µA)", "ηI (%)", "ηP (%)", "MPASS (reg / gm / gds)", "EA 8 MOS (reg)"],
        [
            ["0.00", "0.90078", "1.0250", "183.76", "0.00%", "0.00%", "reg=3 / 0.90 mS / 0.04 mS", "2,2,2,2,2,2,2,2"],
            ["0.10", "0.90062", "0.9720", "186.49", "34.91%", "26.20%", "reg=3 / 3.32 mS / 0.13 mS", "2,2,2,2,2,2,2,2"],
            ["1.00", "0.90044", "0.8745", "188.82", "84.12%", "63.12%", "reg=2 / 17.22 mS / 0.77 mS", "2,2,2,2,2,2,2,2"],
            ["5.00", "0.90023", "0.7395", "191.22", "96.32%", "72.26%", "reg=2 / 40.66 mS / 2.59 mS", "2,2,2,2,2,2,2,2"],
            ["10.00", "0.90006", "0.6328", "193.03", "98.11%", "73.58%", "reg=2 / 51.92 mS / 6.18 mS", "2,2,2,2,2,2,2,2"],
        ],
        col_widths_cm=[1.5, 1.8, 1.6, 1.6, 1.5, 1.5, 4.3, 2.8],
        font_size=8.6,
        center_cols=[0, 1, 2, 3, 4, 5, 7],
    )

    # =========================================================================
    # III. THỰC HÀNH THIẾT KẾ MẠCH.
    # =========================================================================
    add_h1(doc, "III. THỰC HÀNH THIẾT KẾ MẠCH.", page_break=True)

    add_h2(doc, "1. Tái sử dụng khối Error Amplifier và khảo sát đặc tính linh kiện gpdk090.")
    add_body(
        doc,
        "Bước đầu tiên trong thực hành là khảo sát đặc tính thực tế của các linh kiện thuộc thư viện gpdk090 bằng bộ mô phỏng Spectre (tệp mô hình gpdk090.scs, góc NN, 27°C) nhằm đối chiếu với tính toán lý thuyết trước khi ghép mạch:"
    )
    add_bullet(doc, "Kiểm tra tham số mô hình điện trở cho thấy resnsppoly có điện trở vuông rnspp = 400 Ω/□ (±15% qua góc SS/FF), cho phép tạo điện trở 10 kΩ gọn chỉ với kích thước 1.5 µm × 37.5 µm.")
    add_bullet(doc, "Quét đặc tuyến ID(VG) của transistor công suất pmos1v (L = 200 nm, VIN = 1.2 V, VOUT = 0.9 V) xác nhận kích thước W = 320 µm (40 ngón × 8 µm) cung cấp dòng tải 10 mA tại VG = 0.633 V và dòng tối đa > 30 mA khi VG kéo xuống 0.2 V.")
    add_bullet(doc, "Tái sử dụng trực tiếp cell OpAmp_90nm/opamp_2stage làm bộ khuếch đại sai số I_EA với nguồn cấp VDD nối VIN và dòng phân cực IBIAS = 20 µA.")

    add_h2(doc, "2. Sơ đồ mạch nguyên lý (Schematic).")
    add_body(
        doc,
        "Trong Cadence Virtuoso Schematic Editor L, em tạo cell mới OpAmp_90nm/ldo_90nm (view schematic), gọi instance I_EA (OpAmp_90nm/opamp_2stage/symbol), transistor công suất MPASS (gpdk090/pmos1v, W = 320 µm, L = 200 nm, fw = 8 µm, fingers = 40, bật editAreaPerim = t) và ba điện trở phản hồi đối xứng R1, R2a, R2b (gpdk090/resnsppoly, 10 kΩ mỗi phần tử, cực thân B nối về đường đất VSS). Toàn bộ dây nối được vẽ trực giao rõ ràng, không chồng chéo và đã vượt qua lệnh Check and Save (schCheck) với 0 lỗi và 0 cảnh báo."
    )
    add_figure(doc, c_sch, 1, "Sơ đồ mạch nguyên lý LDO phân cấp (OpAmp_90nm/ldo_90nm/schematic) tái sử dụng khối opamp_2stage.", width_in=5.3)

    add_h2(doc, "3. Đóng gói (symbol).")
    add_body(
        doc,
        "Sau khi mạch nguyên lý hoàn tất và không còn lỗi kết nối, em tiến hành đóng gói thành khối biểu tượng (symbol) gọn gàng gồm 5 chân (VIN, VREF, IBIAS bên trái; VOUT bên phải; VSS phía dưới) để dễ dàng gọi vào các mạch kiểm thử testbench:"
    )
    add_menu_path(doc, "Create => Cellview => From Cellview => đóng gói")
    add_figure(doc, c_sym, 2, "Khối biểu tượng đóng gói của mạch ổn áp LDO (OpAmp_90nm/ldo_90nm/symbol).", width_in=4.0)

    add_h2(doc, "4. Kiểm tra lại mạch và mô phỏng kiểm chứng toàn diện trên Spectre.")
    add_body(
        doc,
        "Để đánh giá đầy đủ mọi đặc tính tĩnh, động, độ ổn định vòng kín, khả năng khử nhiễu nguồn, nhiễu nội tại và độ bền PVT của mạch LDO, em xây dựng 5 mạch testbench đi dây thực hoàn chỉnh trong thư viện OpAmp_90nm (toàn bộ đều đạt schCheck = 0 lỗi / 0 cảnh báo) và chạy mô phỏng tự động bằng Spectre (MMSIM121) qua OCEAN."
    )

    add_h3(doc, "4.1. Kiểm tra DC, điện áp sụt áp (Dropout), Line Regulation và Load Regulation.")
    add_body(
        doc,
        "Mạch kiểm thử ldo_90nm_dc_tb (Hình 3) gắn nguồn DC biến thiên vin_val vào chân VIN, VREF = 0.60 V, dòng phân cực IBIAS = 20 µA, tụ tải CL = 1 µF nối tiếp điện trở RESR = 1.0 Ω và nguồn dòng tải iload_val có thể quét từ 0 mA đến 10 mA."
    )
    add_figure(doc, c_dc_tb, 3, "Sơ đồ mạch testbench đo đặc tính DC, Dropout, Line và Load Regulation (ldo_90nm_dc_tb).", width_in=5.5)
    add_figure(doc, p_dc_reg, 4, "Kết quả mô phỏng Spectre: (a) Đặc tuyến Dropout & Line Regulation theo VIN; (b) Load Regulation & dòng tĩnh IQ theo IL.", width_in=6.2)
    add_body(
        doc,
        "Từ Hình 4 và bảng tổng hợp dưới đây, tại tải cực đại 10 mA điện áp sụt áp VDO (-1% VOUT) chỉ đạt 79.7 mV ở góc NN, 57.0 mV ở góc FF và 123.3 mV ở góc chậm SS (đều nhỏ hơn đáng kể so với chỉ tiêu ≤ 150 mV). Trong vùng làm việc danh định VIN ∈ [1.10 V, 1.32 V], độ điều chỉnh nguồn Line Regulation đạt 2.02 mV/V (NN) và 1.77 mV/V (FF). Khi dòng tải biến thiên từ 0.1 mA đến 10 mA, tổng độ sụt áp ngõ ra chỉ 0.562 mV ở góc NN, tương ứng Load Regulation = 0.0568 mV/mA (tốt hơn 3.5 lần chỉ tiêu ≤ 0.20 mV/mA)."
    )
    add_styled_table(
        doc,
        ["Góc công nghệ", "VOUT @ 0.1 mA", "VOUT @ 10 mA", "Load Reg (mV/mA)", "Line Reg (mV/V)", "VDO (-1%) @ 10 mA", "IQ (0–10 mA)"],
        [
            ["NN (27°C)", "0.90062 V", "0.90006 V", "0.0568", "2.016", "79.7 mV", "183.8 – 193.0 µA"],
            ["SS (27°C)", "0.90046 V", "0.89979 V", "0.0680", "3.309", "123.3 mV", "178.6 – 188.4 µA"],
            ["FF (27°C)", "0.90073 V", "0.90024 V", "0.0502", "1.766", "57.0 mV", "189.9 – 199.0 µA"],
        ],
        col_widths_cm=[2.3, 2.3, 2.3, 2.4, 2.3, 2.5, 2.5],
        font_size=8.8,
        center_cols=[0, 1, 2, 3, 4, 5, 6],
    )

    add_h3(doc, "4.2. Phân tích độ ổn định vòng kín (Spectre STB qua iprobe).")
    add_body(
        doc,
        "Để đo chính xác tuyệt đối độ lợi vòng kín (Loop Gain), băng thông cắt 0 dB (UGBW) và biên độ pha (Phase Margin) mà không làm sai lệch điểm phân cực DC hay tải trở kháng của vòng phản hồi, em xây dựng mạch kiểm thử ldo_90nm_stb_tb (Hình 5) chèn phần tử chuẩn analogLib/iprobe (IPRB0) trực tiếp trên tuyến phản hồi giữa nút VFB và chân vào VINP (+) của opamp_2stage, rồi chạy phân tích Spectre stb (phương pháp Tian/Middlebrook) từ 1 Hz đến 100 MHz."
    )
    add_figure(doc, c_stb_tb, 5, "Sơ đồ mạch testbench phân tích độ ổn định vòng kín STB dùng phần tử iprobe (ldo_90nm_stb_tb).", width_in=5.2)
    add_figure(doc, p_stb, 6, "Đồ thị Bode độ lợi vòng và pha của LDO theo các mức dòng tải 0 – 10 mA (góc NN, CL = 1 µF, RESR = 1.0 Ω).", width_in=6.0)
    add_body(
        doc,
        "Đồ thị Bode trên Hình 6 minh họa rất rõ vai trò bù pha của điểm không fz,ESR = 159 kHz: ở mọi mức dòng tải từ không tải (0 mA) đến toàn tải (10 mA), đường pha không bao giờ chạm biên mất ổn định 0°. Ngay tại điểm nhạy cảm nhất là tải nhẹ IL = 0.1 mA (nơi UGBW = 141 kHz nằm sát dưới fz,ESR), biên độ pha vẫn đạt 67.73° (góc NN) và 62.06° (góc SS). Khi dòng tải tăng lên 10 mA, băng thông vòng mở rộng tới 1.653 MHz với biên độ pha tăng vững chắc lên 85.07° (bảng dưới đây). Đồng thời, khảo sát quét RESR xác nhận vùng ổn định an toàn (PM ≥ 50°) trải rộng liên tục từ RESR = 0.5 Ω đến 5.0 Ω."
    )
    add_styled_table(
        doc,
        ["Chế độ khảo sát (CL = 1 µF)", "Dòng tải IL", "DC Loop Gain", "UGBW", "Phase Margin (PM)", "Đánh giá"],
        [
            ["NN, 27°C, RESR = 1.0 Ω", "0.00 mA", "69.88 dB", "33.77 kHz", "86.96°", "PASS"],
            ["NN, 27°C, RESR = 1.0 Ω", "0.10 mA", "79.01 dB", "141.04 kHz", "67.73°", "PASS"],
            ["NN, 27°C, RESR = 1.0 Ω", "1.00 mA", "82.30 dB", "566.65 kHz", "79.23°", "PASS"],
            ["NN, 27°C, RESR = 1.0 Ω", "5.00 mA", "79.83 dB", "1.302 MHz", "84.30°", "PASS"],
            ["NN, 27°C, RESR = 1.0 Ω", "10.00 mA", "74.45 dB", "1.653 MHz", "85.07°", "PASS"],
            ["SS, 27°C, RESR = 1.0 Ω", "0.10 mA / 10 mA", "78.63 / 67.46 dB", "113.5 / 927.9 kHz", "62.06° / 81.92°", "PASS"],
            ["FF, 27°C, RESR = 1.0 Ω", "0.10 mA / 10 mA", "78.98 / 77.43 dB", "171.4 / 2503.4 kHz", "73.51° / 86.18°", "PASS"],
            ["Quét ESR (NN, RESR = 0.2 Ω)", "0.10 mA / 10 mA", "79.01 / 74.45 dB", "120.6 / 567.6 kHz", "38.54° / 40.24°", "Biên dưới ESR"],
            ["Quét ESR (NN, RESR = 0.5 Ω)", "0.10 mA / 10 mA", "79.01 / 74.45 dB", "124.8 / 877.0 kHz", "50.49° / 72.75°", "PASS"],
            ["Quét ESR (NN, RESR = 2.0 Ω)", "0.10 mA / 10 mA", "79.01 / 74.45 dB", "211.7 / 3271.2 kHz", "87.46° / 87.10°", "PASS"],
        ],
        col_widths_cm=[4.2, 2.5, 2.7, 2.7, 2.6, 1.9],
        font_size=8.6,
        center_cols=[1, 2, 3, 4, 5],
    )

    add_h3(doc, "4.3. Đáp ứng quá độ tải (Load Transient 0.1 mA ↔ 10 mA trên 5 góc công nghệ).")
    add_body(
        doc,
        "Mạch kiểm thử ldo_90nm_load_tran_tb (Hình 7) sử dụng nguồn xung dòng ipulse chuyển bước cực nhanh giữa 0.1 mA và 10 mA với thời gian lên/xuống tr = tf = 100 ns, độ rộng xung 25 µs và chu kỳ 50 µs, mô phỏng với độ chính xác errpreset = conservative trên đủ 5 góc công nghệ (NN, SS, FF, SF, FS)."
    )
    add_figure(doc, c_ltran_tb, 7, "Sơ đồ mạch testbench kiểm tra quá độ tải 0.1 mA ↔ 10 mA (ldo_90nm_load_tran_tb).", width_in=5.5)
    add_figure(doc, p_ltran, 8, "Đáp ứng quá độ tải VOUT(t) trên 5 góc công nghệ (NN, SS, FF, SF, FS) và điện áp cực cổng VG(t) của MPASS.", width_in=6.0)
    add_body(
        doc,
        "Kết quả trên Hình 8 chứng minh đáp ứng quá độ cực kỳ êm ái, hoàn toàn không có dao động tắt dần (zero ringing), khớp hoàn toàn với biên độ pha cao đã đo ở phân tích STB. Tại góc chuẩn NN, khi tải nhảy đột ngột từ 0.1 mA lên 10 mA trong 100 ns, điện áp VOUT chỉ sụt -8.90 mV (0.99% giá trị danh định) và phục hồi rất nhanh trong chưa tới 1.2 µs nhờ tốc độ slew rate cao của opamp_2stage kéo nhanh điện áp VG từ 0.972 V xuống 0.633 V. Khi tải ngắt về 0.1 mA, đỉnh vọt lố chỉ đạt +6.13 mV (0.68%). Trên cả 5 góc công nghệ, độ lệch cực đại đều nhỏ hơn 9.3 mV — tốt hơn gấp 5 lần so với chỉ tiêu ≤ 50 mV."
    )
    add_styled_table(
        doc,
        ["Góc công nghệ", "VOUT @ 0.1 mA", "VOUT @ 10 mA", "Vmin khi tăng tải", "Độ sụt áp (Undershoot)", "Vmax khi giảm tải", "Độ vọt lố (Overshoot)"],
        [
            ["NN", "0.90062 V", "0.90006 V", "0.89116 V", "-8.90 mV (-0.99%)", "0.90676 V", "+6.13 mV (+0.68%)"],
            ["SS", "0.90046 V", "0.89979 V", "0.89056 V", "-9.23 mV (-1.03%)", "0.90770 V", "+7.24 mV (+0.80%)"],
            ["FF", "0.90073 V", "0.90024 V", "0.89198 V", "-8.26 mV (-0.92%)", "0.90590 V", "+5.17 mV (+0.57%)"],
            ["SF", "0.90057 V", "0.90007 V", "0.89140 V", "-8.66 mV (-0.96%)", "0.90607 V", "+5.50 mV (+0.61%)"],
            ["FS", "0.90068 V", "0.89998 V", "0.89090 V", "-9.08 mV (-1.01%)", "0.90765 V", "+6.98 mV (+0.78%)"],
        ],
        col_widths_cm=[1.7, 2.2, 2.2, 2.3, 2.9, 2.3, 3.0],
        font_size=8.6,
        center_cols=[0, 1, 2, 3, 4, 5, 6],
    )

    add_h3(doc, "4.4. Đáp ứng quá độ nguồn (Line Transient) và PSRR.")
    add_body(
        doc,
        "Em sử dụng hai mạch testbench riêng biệt là ldo_90nm_line_tran_tb (Hình 9, nguồn xung vpulse nhảy giữa 1.10 V và 1.32 V với tr = tf = 1 µs tại tải toàn phần 10 mA) và ldo_90nm_psrr_tb (Hình 10, chồng tín hiệu xoay chiều acm = 1 V lên nguồn DC VIN = 1.2 V để quét PSRR(f) = -20·log10|VOUT/VIN| từ 10 Hz đến 100 MHz)."
    )
    add_figure(doc, c_vtran_tb, 9, "Sơ đồ mạch testbench kiểm tra quá độ nguồn VIN: 1.10 V ↔ 1.32 V (ldo_90nm_line_tran_tb).", width_in=5.4)
    add_figure(doc, c_psrr_tb, 10, "Sơ đồ mạch testbench đo PSRR và phổ nhiễu ngõ ra (ldo_90nm_psrr_tb).", width_in=5.4)
    add_figure(doc, p_line_psrr, 11, "Kết quả mô phỏng: (a) Đáp ứng quá độ nguồn tại 10 mA; (b) Hệ số khử nhiễu nguồn PSRR theo tần số, dòng tải và góc công nghệ.", width_in=6.2)
    add_body(
        doc,
        "Trên Hình 11(a), khi nguồn vào VIN nhảy đột biến 220 mV (1.10 V ↔ 1.32 V) trong 1 µs tại tải 10 mA, ngõ ra VOUT chỉ dao động cực nhỏ +1.13 mV / -1.41 mV ở góc NN (+1.92 mV / -2.09 mV ở góc SS và +0.89 mV / -1.02 mV ở góc FF), tốt hơn 10 lần chỉ tiêu ≤ 15 mV. Trên Hình 11(b), PSRR tại tải 10 mA đạt 54.66 dB ở dải tần thấp (10 Hz – 1 kHz), duy trì tới 48.13 dB tại 100 kHz và 30.27 dB tại 1 MHz nhờ độ lợi vòng cao kết hợp khả năng lọc thông thấp tự nhiên của tụ tải 1 µF."
    )
    add_styled_table(
        doc,
        ["Điều kiện đo", "PSRR @ 10 Hz", "PSRR @ 1 kHz", "PSRR @ 10 kHz", "PSRR @ 100 kHz", "PSRR @ 1 MHz", "PSRR @ 10 MHz"],
        [
            ["NN, IL = 0.1 mA", "55.26 dB", "55.26 dB", "55.10 dB", "48.47 dB", "49.57 dB", "49.72 dB"],
            ["NN, IL = 1.0 mA", "55.32 dB", "55.31 dB", "55.17 dB", "48.47 dB", "35.87 dB", "35.24 dB"],
            ["NN, IL = 10.0 mA", "54.66 dB", "54.66 dB", "54.51 dB", "48.13 dB", "30.27 dB", "25.04 dB"],
            ["SS, IL = 10.0 mA", "51.60 dB", "51.60 dB", "51.45 dB", "44.64 dB", "28.74 dB", "26.71 dB"],
            ["FF, IL = 10.0 mA", "55.34 dB", "55.34 dB", "55.24 dB", "49.99 dB", "31.91 dB", "23.68 dB"],
        ],
        col_widths_cm=[3.2, 2.2, 2.2, 2.2, 2.4, 2.2, 2.2],
        font_size=8.6,
        center_cols=[1, 2, 3, 4, 5, 6],
    )

    add_h3(doc, "4.5. Phân tích nhiễu ngõ ra (Output Noise) và ma trận góc PVT 13 điểm.")
    add_body(
        doc,
        "Phân tích nhiễu Spectre (noise analysis, 10 Hz – 10 MHz tại tải 10 mA, góc NN, 27°C) cho mật độ phổ nhiễu ngõ ra 240.3 nV/√Hz tại 1 kHz, 36.8 nV/√Hz tại 100 kHz và 26.0 nV/√Hz tại 1 MHz. Tổng điện áp nhiễu tích phân chỉ đạt 24.66 µVrms trên dải 10 Hz – 100 kHz và 51.49 µVrms trên toàn dải rộng 10 Hz – 10 MHz (nhỏ hơn gần 3 lần chỉ tiêu ≤ 150 µVrms). Bảng đóng góp nhiễu (noiseSummary) chỉ ra ba nguồn chính: nhiễu nhiệt cặp vi sai M1/M2 (33.80%), nhiễu 1/f và nhiệt của gương dòng NMOS M3/M4 (37.84%) và nhiễu nhiệt của cầu điện trở R1/R2a/R2b (23.71%)."
    )
    add_figure(doc, p_noise_pvt, 12, "Kết quả mô phỏng: (a) Mật độ phổ nhiễu ngõ ra 10 Hz – 10 MHz; (b) Tổng hợp độ ổn định PM và VOUT trên ma trận PVT 13 góc.", width_in=6.2)
    add_body(
        doc,
        "Để kiểm chứng độ bền vững trước mọi biến thiên chế tạo, nguồn và nhiệt độ, em chạy ma trận PVT 13 góc đầy đủ (NN/SS/FF/SF/FS × VIN = 1.10 / 1.20 / 1.32 V × T = -40°C / 27°C / 85°C tại toàn tải 10 mA). Như thể hiện ở bảng dưới đây, trên toàn bộ 13 góc, điện áp ngõ ra giữ cực kỳ ổn định trong dải hẹp 0.89900 V – 0.90047 V (sai số cực đại chỉ ±0.11%), dòng tĩnh luôn dưới 200 µA (186.5 – 199.99 µA) và biên độ pha PM luôn đạt từ 76.33° đến 86.87°. Ngay tại góc khắc nghiệt nhất SS / 1.10 V / +85°C (khi MPASS bắt đầu đi vào vùng tuyến tính cận dropout với VG = 0.294 V), mạch vẫn ổn áp chuẩn xác tại 0.89900 V với PM = 76.33°."
    )
    add_styled_table(
        doc,
        ["Góc", "VIN (V)", "T (°C)", "VOUT (V)", "VG (V)", "IQ (µA)", "DC LG (dB)", "UGBW (kHz)", "PM (°)", "MPASS reg"],
        [
            ["NN", "1.20", "27", "0.90006", "0.633", "193.03", "74.45", "1653.0", "85.07°", "2 (Sat)"],
            ["NN", "1.10", "27", "0.89982", "0.506", "192.43", "60.63", "1245.6", "84.26°", "1 (Tri)"],
            ["NN", "1.32", "27", "0.90026", "0.763", "193.67", "79.52", "1769.1", "85.23°", "2 (Sat)"],
            ["NN", "1.20", "-40", "0.90011", "0.656", "193.13", "76.96", "2375.5", "86.35°", "2 (Sat)"],
            ["NN", "1.20", "85", "0.90003", "0.614", "192.99", "71.16", "1289.9", "83.88°", "2 (Sat)"],
            ["SS", "1.20", "27", "0.89979", "0.531", "188.37", "67.46", "927.9", "81.92°", "1 (Tri)"],
            ["FF", "1.20", "27", "0.90024", "0.698", "198.97", "77.43", "2503.4", "86.18°", "2 (Sat)"],
            ["SF", "1.20", "27", "0.90007", "0.698", "193.64", "77.45", "2220.8", "85.28°", "2 (Sat)"],
            ["FS", "1.20", "27", "0.89998", "0.531", "192.33", "66.96", "1029.3", "83.18°", "1 (Tri)"],
            ["SS", "1.10", "85", "0.89900", "0.294", "186.47", "46.57", "410.4", "76.33°", "1 (Tri)"],
            ["SS", "1.10", "-40", "0.89955", "0.442", "187.09", "58.98", "1019.4", "83.27°", "1 (Tri)"],
            ["FF", "1.32", "-40", "0.90047", "0.838", "199.99", "80.29", "3646.5", "86.87°", "2 (Sat)"],
            ["FF", "1.32", "85", "0.90042", "0.817", "199.50", "80.30", "2150.6", "85.65°", "2 (Sat)"],
        ],
        col_widths_cm=[1.1, 1.4, 1.2, 1.8, 1.4, 1.6, 1.8, 2.0, 1.6, 2.1],
        font_size=8.3,
        center_cols=[0, 1, 2, 3, 4, 5, 6, 7, 8, 9],
    )

    # =========================================================================
    # III.5. THIẾT KẾ VẬT LÝ (LAYOUT) & ASSURA DRC/LVS
    # =========================================================================
    add_h2(doc, "5. Thiết kế vật lý (layout) và kiểm tra Assura DRC/LVS.")
    add_body(doc, "Thiết kế layout cho ldo_90nm được triển khai theo phương pháp phân cấp trên công nghệ CMOS gpdk090 với các tiêu chí kỹ thuật chặt chẽ:", indent=False, space_after=2)
    add_bullet(doc, "Tái sử dụng nguyên khối layout phân cấp của opamp_2stage (đặt tại tọa độ gốc (0, 0), chiếm vùng X = [-2.5, 89.5] µm, Y = [-53.5, 9.0] µm) mà không làm biến dạng hay vi phạm bất kỳ cấu trúc nào bên trong bộ khuếch đại sai số.")
    add_bullet(doc, "Đặt transistor công suất 40 ngón MPASS (21.3 × 8.4 µm) tại góc trên bên trái (-32.0, +2.0) trong một giếng Nwell độc lập kèm dãy 7 tiếp xúc giếng M1_NWELL nối trực tiếp lên ray nguồn VIN. Toàn bộ các thanh nguồn VIN và VOUT của MPASS sử dụng thanh kim loại rộng Metal1/Metal2 (1.0 µm) và Metal3 (1.6 µm), liên kết qua chuỗi mảng via 2×2 dự phòng nhằm đảm bảo chịu dòng 10 mA không sụt áp và đáp ứng nghiêm ngặt các luật via rộng (VIA1.X.1, VIA2.X.1, VIA2.X.2) của gpdk090.")
    add_bullet(doc, "Bố trí ba điện trở phản hồi R1, R2a, R2b song song thẳng đứng cùng hướng R0 ngay bên dưới MPASS (tại X = -30, -25, -20 µm, bước đều 5.0 µm) để tối đa hóa độ khớp tỷ số R1 : R2 = 1 : 2, kèm cột 5 tiếp xúc đế Psub (M1_PSUB) tại X = -16.0 µm nối chặt xuống thanh đất Metal3 VSS.")
    add_bullet(doc, "Định tuyến 3 lớp kim loại trực giao (Metal1 cục bộ, Metal2 đứng trong rãnh định tuyến X = [-12.5, -5.0] µm, Metal3 ngang tách biệt rõ các đường nguồn công suất VIN/VOUT khỏi các nút tín hiệu nhạy cảm VFB, VREF, VG, IBIAS). Toàn bộ 5 chân I/O cấp đỉnh được đưa gọn ra cạnh trái tại X = -36.0 µm bằng lớp Metal3 pin + label.")
    add_body(doc, "Quy trình khởi tạo trong Cadence Virtuoso:", indent=False, space_after=2)
    add_menu_path(doc, "Launch => Layout XL => setup các chế độ => thiết kế")
    add_figure(doc, c_lay, 13, "Mặt nạ vật lý phân cấp OpAmp_90nm/ldo_90nm/layout (128.0 × 70.0 µm, hiển thị đầy đủ 32 cấp phân cấp).", width_in=5.8)

    add_body(doc, "Kết quả kiểm tra vật lý tự động bằng bộ công cụ Assura 4.1 (quy tắc gpdk090_v4.6/assura):", indent=False, space_after=3)
    add_styled_table(
        doc,
        ["Hạng mục kiểm tra", "Công cụ / Bộ luật", "Kết quả thực tế", "Trạng thái"],
        [
            ["Kích thước mặt nạ (prBoundary)", "Virtuoso Layout XL", "128.0 µm × 70.0 µm (0.00896 mm²)", "Hoàn tất"],
            ["Kiểm tra luật thiết kế (DRC)", "Assura DRC (drc.rul, 6.800 luật)", "0 lỗi thực tế (ldo_drc.err = 0 bytes)", "PASS (0 lỗi)"],
            ["So sánh mặt nạ - nguyên lý (LVS)", "Assura LVS (extract/compare/bind.rul)", "Cả opamp_2stage và ldo_90nm đều matched", "Match 100%"],
            ["Trích xuất ký sinh (RCX / QRC)", "Assura QRC / RCX (hướng mở rộng)", "Chưa chạy av_extracted trong phạm vi báo cáo này", "Bước kế tiếp"],
        ],
        col_widths_cm=[4.4, 4.6, 4.9, 2.7],
        font_size=9.0,
        center_cols=[3],
    )

    # =========================================================================
    # IV: KẾT LUẬN.
    # =========================================================================
    add_h1(doc, "IV: KẾT LUẬN.", page_break=True)

    add_h2(doc, "1. Kết luận:")
    add_body(
        doc,
        "Báo cáo đã hoàn thành trọn vẹn chu trình thiết kế một mạch ổn áp tuyến tính sụt áp thấp LDO 0.9 V / 10 mA trên công nghệ CMOS 90nm (gpdk090) bằng phương pháp tái sử dụng phân cấp khối Two-Stage Miller Op-Amp (opamp_2stage). Toàn bộ các chỉ tiêu kỹ thuật mục tiêu đều đạt và vượt xa yêu cầu trên Spectre cũng như vượt qua kiểm chứng vật lý Assura DRC/LVS (bảng tổng kết bên dưới):"
    )
    add_styled_table(
        doc,
        ["Thông số", "Chỉ tiêu mục tiêu", "Kết quả đạt được (NN, 27°C)", "Đánh giá"],
        [
            ["Điện áp ngõ ra VOUT (10 mA)", "0.900 V ± 1%", "0.90006 V (PVT 13 góc: 0.8990–0.9005 V)", "ĐẠT"],
            ["Điện áp sụt áp VDO (10 mA)", "≤ 150 mV", "79.7 mV (SS: 123.3 mV, FF: 57.0 mV)", "ĐẠT"],
            ["Dòng tĩnh không tải IQ", "≤ 200 µA", "183.76 µA (10 mA: 193.03 µA, ηI = 98.11%)", "ĐẠT"],
            ["Độ điều chỉnh nguồn (Line Reg)", "≤ 2.5 mV/V", "2.02 mV/V (1.10 – 1.32 V)", "ĐẠT"],
            ["Độ điều chỉnh tải (Load Reg)", "≤ 0.20 mV/mA", "0.0568 mV/mA (ΔV = 0.562 mV)", "ĐẠT"],
            ["Độ lợi vòng DC & Phase Margin", "≥ 65 dB / ≥ 60°", "74.45 dB / 85.07° (0–10 mA: 67.7°–87.0°)", "ĐẠT"],
            ["Biên độ pha trên 13 góc PVT", "≥ 60°", "76.33° – 86.87° (toàn bộ 13/13 góc)", "ĐẠT"],
            ["Load Transient (0.1 ↔ 10 mA)", "≤ 50 mV", "-8.90 mV / +6.13 mV (5 góc < 9.3 mV)", "ĐẠT"],
            ["Line Transient (1.10 ↔ 1.32 V)", "≤ 15 mV", "+1.13 mV / -1.41 mV", "ĐẠT"],
            ["PSRR @ 1 kHz / 100 kHz (10 mA)", "≥ 50 dB / ≥ 35 dB", "54.66 dB / 48.13 dB", "ĐẠT"],
            ["Nhiễu ngõ ra (10 Hz – 10 MHz)", "≤ 150 µVrms", "51.49 µVrms (10 Hz–100 kHz: 24.66 µVrms)", "ĐẠT"],
            ["Assura DRC & LVS (128×70 µm)", "0 lỗi / Match 100%", "0 lỗi / 6.800 luật & Match 100% (2 cấp)", "ĐẠT"],
        ],
        col_widths_cm=[4.5, 3.2, 6.9, 2.0],
        font_size=8.8,
        center_cols=[1, 3],
    )
    add_body(
        doc,
        "Qua quá trình thực hiện, em đã tích lũy được kinh nghiệm thực tế về thiết kế hệ thống tương tự phân cấp, kiểm chứng vòng ổn định bằng Spectre STB (iprobe) và xử lý các luật thiết kế mặt nạ dòng lớn trên Cadence Virtuoso. Hướng phát triển tiếp theo của đề tài bao gồm: chạy trích xuất ký sinh Assura QRC/RCX (view av_extracted) để mô phỏng hậu layout kiểm chứng ảnh hưởng điện trở đường dây thực tế lên VDO và Load Regulation; tích hợp thêm khối điện áp chuẩn Bandgap 0.6 V và mạch bảo vệ quá dòng trên chip; đồng thời nghiên cứu kiến trúc LDO không tụ ngoài (output-capacitorless LDO) cho các khối số tốc độ cao."
    )

    add_h2(doc, "2. Những khó khăn trong thời gian làm báo cáo:")
    add_body(doc, "Trong quá trình thiết kế và kiểm chứng mạch ldo_90nm, em đã gặp và trực tiếp khắc phục một số thách thức kỹ thuật sau:", indent=False, space_after=2)
    add_bullet(doc, "Xác định đúng cực tính phản hồi âm khi ghép khối khuếch đại sai số opamp_2stage với transistor công suất PMOS đảo pha: phải đảo vị trí đưa VFB vào ngõ vào không đảo VINP (+) và VREF vào ngõ vào đảo VINN (-), ngược với cấu hình bộ đệm op-amp thông thường.")
    add_bullet(doc, "Ổn định hệ ba tầng (2 tầng của opamp_2stage nối tiếp với tầng công suất MPASS): phải khảo sát kỹ dải RESR từ 0.1 Ω đến 5.0 Ω trên toàn dải tải 0–10 mA bằng phân tích Spectre stb qua iprobe và hiểu đúng quy ước dấu của loopGain (-T(s)) khi đọc phaseMargin từ stb_margin.")
    add_bullet(doc, "Xử lý vi phạm luật via trên dây kim loại rộng khi chạy Assura DRC lần đầu (41 lỗi thuộc các luật VIA1.X.1, VIA2.X.1, VIA2.X.2 và 1 lỗi khoảng cách METAL2.SP.1.1): em đã nâng cấp toàn bộ tiếp xúc dây nguồn lớn và đầu điện trở lên mảng via 2×2 dự phòng, đồng thời dịch ray nguồn VOUT lên Y = -1.1 µm để tách hoàn toàn khỏi tuyến VREF (Y = -3.2 µm), đưa DRC về đúng 0 lỗi.")
    add_bullet(doc, "Thiết lập đúng tệp .vlr và cấu trúc avCompareRules cho Assura LVS phân cấp trên nền Virtuoso IC6.1.5 để công cụ đối chiếu chính xác cả hai cấp opamp_2stage và ldo_90nm, đồng thời quản lý dữ liệu mô phỏng trong /dev/shm để không làm đầy ổ đĩa hệ thống.")

    # =========================================================================
    # TÀI LIỆU THAM KHẢO.
    # =========================================================================
    add_h1(doc, "TÀI LIỆU THAM KHẢO.", page_break=False)
    refs = [
        'Gabriel A. Rincón-Mora, "Analog IC Design with Low-Dropout Regulators", 2nd Edition, McGraw-Hill Education, 2014, ISBN 978-0-07-182663-1.',
        'Behzad Razavi, "Design of Analog CMOS Integrated Circuits", 2nd Edition, McGraw-Hill Education, 2017, ISBN 978-0-07-252493-2.',
        'Phillip E. Allen and Douglas R. Holberg, "CMOS Analog Circuit Design", 3rd Edition, Oxford University Press, 2011, ISBN 978-0-19-976507-2.',
        'R. Jacob Baker, "CMOS: Circuit Design, Layout, and Simulation", 4th Edition, IEEE Press / Wiley, 2019, ISBN 978-1-119-48151-5.',
        'Cadence Design Systems, "Generic 90nm Process Design Kit (gpdk090 v4.6) Reference Manual & Assura DRC/LVS Rules", Cadence Design Systems, Inc., 2011.',
        'Cadence Design Systems, "Virtuoso Spectre Circuit Simulator Reference (MMSIM 12.1) — Stability Analysis (stb) and Noise Analysis", Cadence Design Systems, Inc., 2012.',
    ]
    for ref in refs:
        add_bullet(doc, ref)

    doc.save(OUT_DOCX)
    print(f"SAVED_REPORT: {OUT_DOCX}")

if __name__ == "__main__":
    build_report()
