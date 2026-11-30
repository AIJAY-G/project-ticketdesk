import os
import re
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls

def set_cell_background(cell, hex_color):
    shading_elm = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{hex_color}"/>')
    cell._tc.get_or_add_tcPr().append(shading_elm)

def set_cell_margins(cell, top=100, bottom=100, left=150, right=150):
    tcPr = cell._tc.get_or_add_tcPr()
    tcMar = parse_xml(
        f'<w:tcMar {nsdecls("w")}>'
        f'<w:top w:w="{top}" w:type="dxa"/>'
        f'<w:bottom w:w="{bottom}" w:type="dxa"/>'
        f'<w:left w:w="{left}" w:type="dxa"/>'
        f'<w:right w:w="{right}" w:type="dxa"/>'
        f'</w:tcMar>'
    )
    tcPr.append(tcMar)

def set_table_borders(table, color="D1D5DB", sz="4", val="single"):
    tblPr = table._tbl.tblPr
    borders = parse_xml(f'''
        <w:tblBorders {nsdecls("w")}>
            <w:top w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>
            <w:bottom w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>
            <w:insideH w:val="{val}" w:sz="{sz}" w:space="0" w:color="{color}"/>
            <w:insideV w:val="none"/>
            <w:left w:val="none"/>
            <w:right w:val="none"/>
        </w:tblBorders>
    ''')
    tblPr.append(borders)

def build_docx(md_path, docx_path):
    with open(md_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    doc = Document()

    # Configure Margins (0.8 inch)
    for section in doc.sections:
        section.top_margin = Inches(0.8)
        section.bottom_margin = Inches(0.8)
        section.left_margin = Inches(0.8)
        section.right_margin = Inches(0.8)
        section.page_width = Inches(8.5)
        section.page_height = Inches(11.0)

    # Base styling
    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Calibri"
    normal_style.font.size = Pt(10.5)
    normal_style.font.color.rgb = RGBColor(31, 41, 55)

    i = 0
    total_lines = len(lines)

    in_code_block = False
    code_lines = []

    in_table = False
    table_lines = []

    in_callout = False
    callout_lines = []

    while i < total_lines:
        line = lines[i].rstrip("\r\n")

        # 1. Code Block detection
        if line.startswith("```"):
            if not in_code_block:
                in_code_block = True
                code_lines = []
            else:
                in_code_block = False
                table = doc.add_table(rows=1, cols=1)
                table.alignment = WD_TABLE_ALIGNMENT.CENTER
                cell = table.cell(0, 0)
                set_cell_background(cell, "F3F4F6")
                set_cell_margins(cell, top=120, bottom=120, left=180, right=180)

                tcPr = cell._tc.get_or_add_tcPr()
                borders = parse_xml(f'''
                    <w:tcBorders {nsdecls("w")}>
                        <w:left w:val="single" w:sz="24" w:space="0" w:color="2563EB"/>
                        <w:top w:val="single" w:sz="4" w:space="0" w:color="E5E7EB"/>
                        <w:right w:val="single" w:sz="4" w:space="0" w:color="E5E7EB"/>
                        <w:bottom w:val="single" w:sz="4" w:space="0" w:color="E5E7EB"/>
                    </w:tcBorders>
                ''')
                tcPr.append(borders)

                p = cell.paragraphs[0]
                p.paragraph_format.space_before = Pt(0)
                p.paragraph_format.space_after = Pt(0)
                p.paragraph_format.line_spacing = 1.15
                run = p.add_run("\n".join(code_lines))
                run.font.name = "Consolas"
                run.font.size = Pt(8.5)
                run.font.color.rgb = RGBColor(31, 41, 55)

                sp = doc.add_paragraph()
                sp.paragraph_format.space_before = Pt(0)
                sp.paragraph_format.space_after = Pt(4)

            i += 1
            continue

        if in_code_block:
            code_lines.append(line)
            i += 1
            continue

        # 2. Callout / Image Placeholder detection
        if line.startswith(">"):
            callout_text = line.lstrip("> ").strip()
            if not in_callout:
                in_callout = True
                callout_lines = [callout_text] if callout_text else []
            else:
                if callout_text:
                    callout_lines.append(callout_text)
            i += 1
            continue
        elif in_callout:
            in_callout = False
            full_callout = " ".join(callout_lines)
            is_image_placeholder = "IMAGE PLACEHOLDER" in full_callout

            table = doc.add_table(rows=1, cols=1)
            table.alignment = WD_TABLE_ALIGNMENT.CENTER
            cell = table.cell(0, 0)

            if is_image_placeholder:
                set_cell_background(cell, "F0F7FF")
                border_color = "1D4ED8"
            else:
                set_cell_background(cell, "F9FAFB")
                border_color = "4B5563"

            set_cell_margins(cell, top=140, bottom=140, left=180, right=180)
            tcPr = cell._tc.get_or_add_tcPr()
            borders = parse_xml(f'''
                <w:tcBorders {nsdecls("w")}>
                    <w:left w:val="single" w:sz="32" w:space="0" w:color="{border_color}"/>
                    <w:top w:val="single" w:sz="6" w:space="0" w:color="DBEAFE"/>
                    <w:right w:val="single" w:sz="6" w:space="0" w:color="DBEAFE"/>
                    <w:bottom w:val="single" w:sz="6" w:space="0" w:color="DBEAFE"/>
                </w:tcBorders>
            ''')
            tcPr.append(borders)

            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(2)

            for c_line in callout_lines:
                if not c_line or c_line.startswith("[!NOTE]"):
                    continue
                cp = cell.add_paragraph() if p.text else p
                cp.paragraph_format.space_before = Pt(2)
                cp.paragraph_format.space_after = Pt(2)

                if "IMAGE PLACEHOLDER" in c_line:
                    clean_header = c_line.replace("### ", "").replace("[", "").replace("]", "")
                    run = cp.add_run(clean_header)
                    run.bold = True
                    run.font.name = "Calibri"
                    run.font.size = Pt(11)
                    run.font.color.rgb = RGBColor(29, 78, 216)
                elif c_line.startswith("**Suggested") or c_line.startswith("**Dimensions") or c_line.startswith("**Location"):
                    run = cp.add_run(c_line.replace("**", ""))
                    run.font.size = Pt(9.5)
                    run.font.color.rgb = RGBColor(55, 65, 81)
                else:
                    run = cp.add_run(c_line)
                    run.font.size = Pt(9.5)
                    run.font.italic = True
                    run.font.color.rgb = RGBColor(107, 114, 128)

            if is_image_placeholder:
                box_p = cell.add_paragraph()
                box_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                box_p.paragraph_format.space_before = Pt(14)
                box_p.paragraph_format.space_after = Pt(14)
                box_run = box_p.add_run("[ PASTE / INSERT SCREENSHOT HERE ]\n(Press Ctrl+V to paste screenshot into this placeholder)")
                box_run.font.name = "Calibri"
                box_run.font.size = Pt(9.5)
                box_run.font.italic = True
                box_run.font.color.rgb = RGBColor(156, 163, 175)

            sp = doc.add_paragraph()
            sp.paragraph_format.space_before = Pt(0)
            sp.paragraph_format.space_after = Pt(4)

        # 3. Table detection
        if "|" in line and "-|-" not in line:
            if not in_table:
                in_table = True
                table_lines = [line]
            else:
                table_lines.append(line)
            i += 1
            continue
        elif line.startswith("|") and ("-|-" in line or "|---" in line):
            i += 1
            continue
        elif in_table:
            in_table = False
            if len(table_lines) > 0:
                rows_data = []
                for tl in table_lines:
                    cols = [c.strip() for c in tl.strip("|").split("|")]
                    rows_data.append(cols)

                num_rows = len(rows_data)
                num_cols = max(len(r) for r in rows_data) if num_rows > 0 else 0

                if num_rows > 0 and num_cols > 0:
                    tbl = doc.add_table(rows=num_rows, cols=num_cols)
                    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
                    set_table_borders(tbl)

                    for r_idx, row in enumerate(rows_data):
                        for c_idx in range(num_cols):
                            cell = tbl.cell(r_idx, c_idx)
                            val = row[c_idx] if c_idx < len(row) else ""
                            val_clean = re.sub(r"\*\*([^*]+)\*\*", r"\1", val)
                            val_clean = val_clean.replace("`", "")

                            p = cell.paragraphs[0]
                            p.paragraph_format.space_before = Pt(3)
                            p.paragraph_format.space_after = Pt(3)
                            p.paragraph_format.line_spacing = 1.05

                            if r_idx == 0:
                                set_cell_background(cell, "1E3A8A")
                                set_cell_margins(cell, top=100, bottom=100, left=120, right=120)
                                run = p.add_run(val_clean)
                                run.bold = True
                                run.font.name = "Calibri"
                                run.font.size = Pt(9.5)
                                run.font.color.rgb = RGBColor(255, 255, 255)
                            else:
                                bg_color = "F9FAFB" if r_idx % 2 == 1 else "FFFFFF"
                                set_cell_background(cell, bg_color)
                                set_cell_margins(cell, top=70, bottom=70, left=100, right=100)
                                run = p.add_run(val_clean)
                                run.font.name = "Calibri"
                                run.font.size = Pt(9.0)
                                run.font.color.rgb = RGBColor(31, 41, 55)
                                if "**" in val:
                                    run.bold = True

                    sp = doc.add_paragraph()
                    sp.paragraph_format.space_before = Pt(0)
                    sp.paragraph_format.space_after = Pt(4)

        # 4. Horizontal Rule
        if line.strip() in ("---", "***", "___"):
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(6)
            p.paragraph_format.space_after = Pt(6)
            pBdr = parse_xml(f'<w:pBdr {nsdecls("w")}><w:bottom w:val="single" w:sz="8" w:space="1" w:color="E5E7EB"/></w:pBdr>')
            p._p.get_or_add_pPr().append(pBdr)
            i += 1
            continue

        # 5. Headings
        if line.startswith("# "):
            h_text = line[2:].strip()
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(16)
            p.paragraph_format.space_after = Pt(6)
            p.paragraph_format.keep_with_next = True
            run = p.add_run(h_text)
            run.bold = True
            run.font.name = "Calibri"
            run.font.size = Pt(20)
            run.font.color.rgb = RGBColor(30, 58, 138)
            i += 1
            continue

        if line.startswith("## "):
            h_text = line[3:].strip()
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(14)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.keep_with_next = True
            run = p.add_run(h_text)
            run.bold = True
            run.font.name = "Calibri"
            run.font.size = Pt(14)
            run.font.color.rgb = RGBColor(30, 58, 138)
            i += 1
            continue

        if line.startswith("### "):
            h_text = line[4:].strip()
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(10)
            p.paragraph_format.space_after = Pt(3)
            p.paragraph_format.keep_with_next = True
            run = p.add_run(h_text)
            run.bold = True
            run.font.name = "Calibri"
            run.font.size = Pt(12)
            run.font.color.rgb = RGBColor(37, 99, 235)
            i += 1
            continue

        if line.startswith("#### "):
            h_text = line[5:].strip()
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(8)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.keep_with_next = True
            run = p.add_run(h_text)
            run.bold = True
            run.font.name = "Calibri"
            run.font.size = Pt(11)
            run.font.color.rgb = RGBColor(55, 65, 81)
            i += 1
            continue

        # 6. List items
        is_bullet = line.startswith("- ") or line.startswith("* ")
        is_number = bool(re.match(r"^\d+\.\s", line))

        if is_bullet or is_number:
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(1)
            p.paragraph_format.space_after = Pt(2)
            p.paragraph_format.line_spacing = 1.15

            if is_bullet:
                raw_item = line[2:].strip()
                p.paragraph_format.left_indent = Inches(0.25)
                b_run = p.add_run("- ")
                b_run.bold = True
                b_run.font.color.rgb = RGBColor(37, 99, 235)
            else:
                m = re.match(r"^(\d+\.)\s*(.*)", line)
                num_prefix = m.group(1)
                raw_item = m.group(2)
                p.paragraph_format.left_indent = Inches(0.25)
                n_run = p.add_run(num_prefix + " ")
                n_run.bold = True
                n_run.font.color.rgb = RGBColor(30, 58, 138)

            parts = re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", raw_item)
            for part in parts:
                if part.startswith("**") and part.endswith("**"):
                    r = p.add_run(part[2:-2])
                    r.bold = True
                elif part.startswith("`") and part.endswith("`"):
                    r = p.add_run(part[1:-1])
                    r.font.name = "Consolas"
                    r.font.size = Pt(9.5)
                    r.font.color.rgb = RGBColor(185, 28, 28)
                else:
                    p.add_run(part)
            i += 1
            continue

        # 7. Standard Paragraphs
        if line.strip():
            p = doc.add_paragraph()
            p.paragraph_format.space_before = Pt(2)
            p.paragraph_format.space_after = Pt(4)
            p.paragraph_format.line_spacing = 1.15

            parts = re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", line)
            for part in parts:
                if part.startswith("**") and part.endswith("**"):
                    r = p.add_run(part[2:-2])
                    r.bold = True
                elif part.startswith("`") and part.endswith("`"):
                    r = p.add_run(part[1:-1])
                    r.font.name = "Consolas"
                    r.font.size = Pt(9.5)
                    r.font.color.rgb = RGBColor(185, 28, 28)
                else:
                    p.add_run(part)

        i += 1

    doc.save(docx_path)
    print(f"SUCCESS: Saved {docx_path}")

if __name__ == "__main__":
    build_docx("docs/ticketdesk-poc-complete-project-documentation.md", "docs/TicketDesk_POC_Complete_Documentation.docx")

