#!/usr/bin/env python3
"""
PDF Toolkit Handler - Core PDF processing engine for OpenClaw PDF Skill.

Usage:
    python pdf_handler.py <operation> <json_params>

Operations:
    extract_text   - Extract text from PDF
    extract_tables - Extract tables from PDF
    extract_images - Extract images from PDF
    create_pdf     - Create a new PDF
    merge_pdfs     - Merge multiple PDFs
    split_pdf      - Split a PDF into parts
    fill_form      - Fill PDF form fields
    add_watermark  - Add watermark to PDF
    pdf_info       - Get PDF metadata and info
    convert_pdf    - Convert PDF to other formats
"""

import sys
import os
import json
import subprocess
import tempfile
from pathlib import Path


def ensure_dependencies():
    """Auto-install required Python packages if missing."""
    packages = {
        "pdfplumber": "pdfplumber",
        "PyPDF2": "PyPDF2",
        "fitz": "PyMuPDF",
        "reportlab": "reportlab",
        "pdfrw": "pdfrw",
    }

    missing = []
    for module_name, package_name in packages.items():
        try:
            __import__(module_name)
        except ImportError:
            missing.append(package_name)

    if missing:
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "--break-system-packages"] + missing,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )


# Lazy imports after dependency check
def get_pdfplumber():
    import pdfplumber
    return pdfplumber


def get_pypdf():
    from PyPDF2 import PdfReader, PdfWriter, PdfMerger
    return PdfReader, PdfWriter, PdfMerger


def get_fitz():
    import fitz
    return fitz


def get_reportlab():
    from reportlab.lib.pagesizes import A4, letter
    from reportlab.pdfgen import canvas
    from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image as RLImage
    from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
    from reportlab.lib.units import inch, cm
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT, TA_JUSTIFY
    return {
        "A4": A4, "letter": letter, "canvas": canvas,
        "SimpleDocTemplate": SimpleDocTemplate, "Paragraph": Paragraph,
        "Spacer": Spacer, "Table": Table, "TableStyle": TableStyle,
        "Image": RLImage, "getSampleStyleSheet": getSampleStyleSheet,
        "ParagraphStyle": ParagraphStyle, "inch": inch, "cm": cm,
        "colors": colors, "TA_CENTER": TA_CENTER, "TA_LEFT": TA_LEFT,
        "TA_RIGHT": TA_RIGHT, "TA_JUSTIFY": TA_JUSTIFY,
    }


def parse_pages(page_str, total_pages):
    """Parse page specification string into list of 0-based page indices."""
    if not page_str or page_str.lower() == "all":
        return list(range(total_pages))

    pages = []
    for part in page_str.split(","):
        part = part.strip()
        if "-" in part:
            start, end = part.split("-", 1)
            start = int(start) - 1
            end = int(end) - 1
            pages.extend(range(max(0, start), min(total_pages, end + 1)))
        else:
            idx = int(part) - 1
            if 0 <= idx < total_pages:
                pages.append(idx)
    return sorted(set(pages))


def extract_text(params):
    """Extract text from PDF file."""
    file_path = params.get("file_path", "")
    pages = params.get("pages", "all")
    layout = params.get("layout", False)

    if not file_path or not os.path.exists(file_path):
        return {"success": False, "error": f"File not found: {file_path}"}

    pdfplumber = get_pdfplumber()
    result_text = ""

    with pdfplumber.open(file_path) as pdf:
        page_indices = parse_pages(pages, len(pdf.pages))
        for idx in page_indices:
            page = pdf.pages[idx]
            text = page.extract_text(layout=layout) or ""
            if result_text:
                result_text += "\n\n"
            result_text += f"--- Page {idx + 1} ---\n{text}"

    return {"success": True, "data": {"text": result_text, "pages_extracted": len(parse_pages(pages, 0))}}


def extract_tables(params):
    """Extract tables from PDF file."""
    file_path = params.get("file_path", "")
    pages = params.get("pages", "all")
    fmt = params.get("format", "json")

    if not file_path or not os.path.exists(file_path):
        return {"success": False, "error": f"File not found: {file_path}"}

    pdfplumber = get_pdfplumber()
    tables = []

    with pdfplumber.open(file_path) as pdf:
        page_indices = parse_pages(pages, len(pdf.pages))
        for idx in page_indices:
            page = pdf.pages[idx]
            page_tables = page.extract_tables()
            for t_idx, table in enumerate(page_tables):
                if table:
                    entry = {
                        "page": idx + 1,
                        "table_index": t_idx + 1,
                        "rows": len(table),
                        "cols": len(table[0]) if table else 0,
                        "data": table,
                    }
                    if fmt == "markdown":
                        md_lines = []
                        if table:
                            # Header
                            md_lines.append("| " + " | ".join(str(c or "") for c in table[0]) + " |")
                            md_lines.append("| " + " | ".join("---" for _ in table[0]) + " |")
                            for row in table[1:]:
                                md_lines.append("| " + " | ".join(str(c or "") for c in row) + " |")
                        entry["markdown"] = "\n".join(md_lines)
                    tables.append(entry)

    return {"success": True, "data": {"tables": tables, "total_tables": len(tables)}}


def extract_images(params):
    """Extract images from PDF file."""
    file_path = params.get("file_path", "")
    output_dir = params.get("output_dir", "")
    fmt = params.get("format", "png").lower().replace("jpg", "jpeg")
    dpi = params.get("dpi", 200)

    if not file_path or not os.path.exists(file_path):
        return {"success": False, "error": f"File not found: {file_path}"}

    if not output_dir:
        output_dir = os.path.dirname(file_path)
    os.makedirs(output_dir, exist_ok=True)

    fitz = get_fitz()
    doc = fitz.open(file_path)
    extracted = []

    for page_num in range(len(doc)):
        page = doc[page_num]
        image_list = page.get_images(full=True)

        for img_idx, img_info in enumerate(image_list):
            xref = img_info[0]
            try:
                base_image = doc.extract_image(xref)
                if base_image:
                    img_bytes = base_image["image"]
                    img_ext = base_image.get("ext", fmt)
                    img_filename = f"page{page_num + 1}_img{img_idx + 1}.{img_ext}"
                    img_path = os.path.join(output_dir, img_filename)
                    with open(img_path, "wb") as f:
                        f.write(img_bytes)
                    extracted.append({"page": page_num + 1, "image_index": img_idx + 1, "path": img_path, "size": len(img_bytes)})
            except Exception:
                continue

    # Also render full pages as images if no embedded images found
    if not extracted:
        for page_num in range(len(doc)):
            page = doc[page_num]
            mat = fitz.Matrix(dpi / 72, dpi / 72)
            pix = page.get_pixmap(matrix=mat)
            img_filename = f"page{page_num + 1}_rendered.{fmt}"
            img_path = os.path.join(output_dir, img_filename)
            pix.save(img_path)
            extracted.append({"page": page_num + 1, "image_index": 0, "path": img_path, "size": os.path.getsize(img_path), "note": "rendered from page"})

    doc.close()
    return {"success": True, "data": {"images": extracted, "total_images": len(extracted), "output_dir": output_dir}}


def create_pdf(params):
    """Create a new PDF document."""
    output_path = params.get("output_path", "")
    content = params.get("content", "")
    options = params.get("options", {})

    if not output_path:
        return {"success": False, "error": "output_path is required"}

    rl = get_reportlab()
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)

    page_size_name = options.get("page_size", "A4")
    page_size = rl.get(page_size_name, rl["A4"])
    margin = options.get("margin", 72)

    doc = rl["SimpleDocTemplate"](
        output_path,
        pagesize=page_size,
        leftMargin=margin,
        rightMargin=margin,
        topMargin=margin,
        bottomMargin=margin,
    )

    styles = rl["getSampleStyleSheet"]()
    elements = []

    if isinstance(content, str):
        # Plain text or simple content
        for line in content.split("\n"):
            if line.strip():
                elements.append(rl["Paragraph"](line, styles["Normal"]))
            else:
                elements.append(rl["Spacer"](1, rl["cm"](0.5)))
    elif isinstance(content, dict):
        # Structured content
        if "title" in content:
            title_style = rl["ParagraphStyle"](
                "CustomTitle", parent=styles["Title"],
                fontSize=options.get("title_size", 24),
                alignment=rl["TA_CENTER"],
                spaceAfter=rl["cm"](1),
            )
            elements.append(rl["Paragraph"](content["title"], title_style))

        if "subtitle" in content:
            elements.append(rl["Paragraph"](content["subtitle"], styles["Heading2"]))

        if "sections" in content:
            for section in content["sections"]:
                if section.get("heading"):
                    elements.append(rl["Paragraph"](section["heading"], styles["Heading2"]))
                if section.get("body"):
                    elements.append(rl["Paragraph"](section["body"], styles["Normal"]))
                if section.get("table"):
                    table_data = section["table"]
                    t = rl["Table"](table_data)
                    t.setStyle(rl["TableStyle"]([
                        ("BACKGROUND", (0, 0), (-1, 0), rl["colors"].hex2color("#4472C4")),
                        ("TEXTCOLOR", (0, 0), (-1, 0), rl["colors"].white),
                        ("GRID", (0, 0), (-1, -1), 0.5, rl["colors"].grey),
                        ("FONTSIZE", (0, 0), (-1, -1), 10),
                        ("TOPPADDING", (0, 0), (-1, -1), 6),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                    ]))
                    elements.append(t)
                elements.append(rl["Spacer"](1, rl["cm"](0.5)))

    doc.build(elements)
    return {"success": True, "data": {"output_path": output_path, "size": os.path.getsize(output_path)}}


def merge_pdfs(params):
    """Merge multiple PDF files into one."""
    input_paths = params.get("input_paths", [])
    output_path = params.get("output_path", "")
    outline = params.get("outline", False)

    if not input_paths or len(input_paths) < 2:
        return {"success": False, "error": "At least 2 input PDFs required"}
    if not output_path:
        return {"success": False, "error": "output_path is required"}

    for p in input_paths:
        if not os.path.exists(p):
            return {"success": False, "error": f"File not found: {p}"}

    PdfReader, PdfWriter, _ = get_pypdf()
    writer = PdfWriter()

    for idx, path in enumerate(input_paths):
        reader = PdfReader(path)
        for page in reader.pages:
            writer.add_page(page)
        if outline:
            writer.add_outline_item(os.path.basename(path), idx * len(reader.pages))

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    with open(output_path, "wb") as f:
        writer.write(f)

    return {"success": True, "data": {"output_path": output_path, "files_merged": len(input_paths), "size": os.path.getsize(output_path)}}


def split_pdf(params):
    """Split a PDF into multiple files."""
    file_path = params.get("file_path", "")
    mode = params.get("mode", "single")
    ranges = params.get("ranges", [])
    output_dir = params.get("output_dir", "")

    if not file_path or not os.path.exists(file_path):
        return {"success": False, "error": f"File not found: {file_path}"}

    if not output_dir:
        output_dir = os.path.dirname(file_path)
    os.makedirs(output_dir, exist_ok=True)

    PdfReader, PdfWriter, _ = get_pypdf()
    reader = PdfReader(file_path)
    total = len(reader.pages)
    base_name = Path(file_path).stem
    output_files = []

    if mode == "single":
        for i in range(total):
            writer = PdfWriter()
            writer.add_page(reader.pages[i])
            out = os.path.join(output_dir, f"{base_name}_page{i + 1}.pdf")
            with open(out, "wb") as f:
                writer.write(f)
            output_files.append(out)

    elif mode == "range" and ranges:
        for range_str in ranges:
            parts = range_str.split("-")
            start = int(parts[0]) - 1
            end = int(parts[1]) - 1 if len(parts) > 1 else start
            writer = PdfWriter()
            for i in range(max(0, start), min(total, end + 1)):
                writer.add_page(reader.pages[i])
            out = os.path.join(output_dir, f"{base_name}_p{start + 1}-{end + 1}.pdf")
            with open(out, "wb") as f:
                writer.write(f)
            output_files.append(out)

    return {"success": True, "data": {"output_files": output_files, "total_splits": len(output_files)}}


def fill_form(params):
    """Fill form fields in a PDF."""
    file_path = params.get("file_path", "")
    output_path = params.get("output_path", "")
    fields = params.get("fields", {})

    if not file_path or not os.path.exists(file_path):
        return {"success": False, "error": f"File not found: {file_path}"}
    if not output_path:
        return {"success": False, "error": "output_path is required"}
    if not fields:
        return {"success": False, "error": "fields is required"}

    try:
        import pdfrw
    except ImportError:
        return {"success": False, "error": "pdfrw package is required for form filling"}

    PdfReader, PdfWriter, _ = get_pypdf()
    reader = PdfReader(file_path)
    writer = PdfWriter()

    # Copy all pages
    for page in reader.pages:
        writer.add_page(page)

    # Fill form fields if they exist
    if reader.get_fields():
        for field_name, field_value in fields.items():
            try:
                writer.update_page_form_field_values(
                    writer.pages[0], {field_name: str(field_value)}
                )
            except Exception:
                continue

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    with open(output_path, "wb") as f:
        writer.write(f)

    return {"success": True, "data": {"output_path": output_path, "fields_filled": len(fields)}}


def add_watermark(params):
    """Add watermark to PDF pages."""
    file_path = params.get("file_path", "")
    output_path = params.get("output_path", "")
    watermark_config = params.get("watermark", {})
    pages = params.get("pages", "all")

    if not file_path or not os.path.exists(file_path):
        return {"success": False, "error": f"File not found: {file_path}"}
    if not output_path:
        return {"success": False, "error": "output_path is required"}

    wm_text = watermark_config.get("text", "WATERMARK")
    wm_opacity = watermark_config.get("opacity", 0.3)
    wm_font_size = watermark_config.get("font_size", 50)
    wm_rotation = watermark_config.get("rotation", 45)
    wm_color = watermark_config.get("color", [0.5, 0.5, 0.5])

    fitz = get_fitz()
    doc = fitz.open(file_path)
    page_indices = parse_pages(pages, len(doc))

    for idx in page_indices:
        page = doc[idx]
        rect = page.rect
        text_point = fitz.Point(rect.width / 2, rect.height / 2)

        # Create watermark text with low opacity
        shape = page.new_shape()
        shape.insert_text(
            text_point,
            wm_text,
            fontsize=wm_font_size,
            fontname="helv",
            color=fitz.Color(wm_color[0], wm_color[1], wm_color[2]),
            rotate=wm_rotation,
        )
        shape.finish(width=0.5, color=fitz.Color(wm_color[0], wm_color[1], wm_color[2], wm_opacity))
        shape.commit()

    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    doc.save(output_path)
    doc.close()

    return {"success": True, "data": {"output_path": output_path, "pages_watermarked": len(page_indices)}}


def pdf_info(params):
    """Get PDF metadata and information."""
    file_path = params.get("file_path", "")

    if not file_path or not os.path.exists(file_path):
        return {"success": False, "error": f"File not found: {file_path}"}

    PdfReader, _, _ = get_pypdf()
    reader = PdfReader(file_path)
    meta = reader.metadata or {}

    page_sizes = []
    for page in reader.pages:
        box = page.mediabox
        page_sizes.append({
            "width": float(box.width),
            "height": float(box.height),
        })

    info = {
        "title": meta.get("/Title", ""),
        "author": meta.get("/Author", ""),
        "subject": meta.get("/Subject", ""),
        "creator": meta.get("/Creator", ""),
        "producer": meta.get("/Producer", ""),
        "creation_date": str(meta.get("/CreationDate", "")),
        "modification_date": str(meta.get("/ModDate", "")),
        "pages": len(reader.pages),
        "page_sizes": page_sizes,
        "is_encrypted": reader.is_encrypted,
        "file_size": os.path.getsize(file_path),
    }

    return {"success": True, "data": info}


def convert_pdf(params):
    """Convert PDF to other formats."""
    file_path = params.get("file_path", "")
    output_format = params.get("output_format", "text")
    output_dir = params.get("output_dir", "")
    dpi = params.get("dpi", 200)

    if not file_path or not os.path.exists(file_path):
        return {"success": False, "error": f"File not found: {file_path}"}

    if not output_dir:
        output_dir = os.path.dirname(file_path)
    os.makedirs(output_dir, exist_ok=True)

    base_name = Path(file_path).stem
    output_files = []

    if output_format == "text":
        pdfplumber = get_pdfplumber()
        text = ""
        with pdfplumber.open(file_path) as pdf:
            for page in pdf.pages:
                t = page.extract_text()
                if t:
                    text += t + "\n\n"
        out = os.path.join(output_dir, f"{base_name}.txt")
        with open(out, "w", encoding="utf-8") as f:
            f.write(text)
        output_files.append(out)

    elif output_format == "images":
        fitz = get_fitz()
        doc = fitz.open(file_path)
        mat = fitz.Matrix(dpi / 72, dpi / 72)
        for page_num in range(len(doc)):
            page = doc[page_num]
            pix = page.get_pixmap(matrix=mat)
            out = os.path.join(output_dir, f"{base_name}_page{page_num + 1}.png")
            pix.save(out)
            output_files.append(out)
        doc.close()

    elif output_format == "html":
        pdfplumber = get_pdfplumber()
        html_parts = ["<!DOCTYPE html><html><head><meta charset='utf-8'><title>PDF Content</title></head><body>"]
        with pdfplumber.open(file_path) as pdf:
            for page_num, page in enumerate(pdf.pages):
                text = page.extract_text() or ""
                html_parts.append(f"<div class='page'><h2>Page {page_num + 1}</h2><pre>{text}</pre></div>")
        html_parts.append("</body></html>")
        out = os.path.join(output_dir, f"{base_name}.html")
        with open(out, "w", encoding="utf-8") as f:
            f.write("\n".join(html_parts))
        output_files.append(out)

    return {"success": True, "data": {"output_files": output_files, "format": output_format, "total_files": len(output_files)}}


# Operation dispatcher
OPERATIONS = {
    "extract_text": extract_text,
    "extract_tables": extract_tables,
    "extract_images": extract_images,
    "create_pdf": create_pdf,
    "merge_pdfs": merge_pdfs,
    "split_pdf": split_pdf,
    "fill_form": fill_form,
    "add_watermark": add_watermark,
    "pdf_info": pdf_info,
    "convert_pdf": convert_pdf,
}


def main():
    if len(sys.argv) < 3:
        result = {
            "success": False,
            "error": "Usage: python pdf_handler.py <operation> <json_params>",
            "available_operations": list(OPERATIONS.keys()),
        }
        print(json.dumps(result, ensure_ascii=False))
        sys.exit(1)

    operation = sys.argv[1]
    try:
        params = json.loads(sys.argv[2])
    except json.JSONDecodeError as e:
        result = {"success": False, "error": f"Invalid JSON params: {e}"}
        print(json.dumps(result, ensure_ascii=False))
        sys.exit(1)

    if operation not in OPERATIONS:
        result = {
            "success": False,
            "error": f"Unknown operation: {operation}",
            "available_operations": list(OPERATIONS.keys()),
        }
        print(json.dumps(result, ensure_ascii=False))
        sys.exit(1)

    try:
        ensure_dependencies()
        result = OPERATIONS[operation](params)
        print(json.dumps(result, ensure_ascii=False))
    except Exception as e:
        result = {"success": False, "error": f"Operation failed: {str(e)}"}
        print(json.dumps(result, ensure_ascii=False))
        sys.exit(1)


if __name__ == "__main__":
    main()
