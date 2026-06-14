---
name: pdf-toolkit
description: Comprehensive PDF manipulation toolkit for extracting text and tables, creating new PDFs, merging/splitting documents, extracting images, filling forms, and batch processing PDF files at scale.
user-invocable: true
metadata: {"openclaw":{"emoji":"📄","requires":{"bins":["node"],"env":[]},"install":[{"id":"node-pdf-toolkit","kind":"node","bins":["pdf-toolkit"],"label":"Install PDF Toolkit dependencies (npm)"}]}}
---

# PDF Toolkit Skill

Comprehensive PDF manipulation toolkit. Use this skill when the user needs to work with PDF (.pdf) files for any purpose: (1) Extracting text, tables, or images from PDFs, (2) Creating new PDF documents, (3) Merging or splitting PDF documents, (4) Filling PDF forms, (5) Batch processing PDF files, (6) Converting PDFs to other formats, (7) Adding watermarks, headers, footers, or page numbers to PDFs.

## Trigger Scenarios

Activate this skill when the user mentions:
- "extract text from PDF", "read PDF content", "parse PDF"
- "create PDF", "generate PDF", "write PDF"
- "merge PDFs", "split PDF", "combine PDF"
- "PDF form filling", "fill PDF form"
- "extract images from PDF", "PDF images"
- "add watermark to PDF", "PDF watermark"
- "convert PDF", "PDF to text", "PDF to image"
- "batch process PDF", "PDF batch"

## Architecture

This skill uses a Python backend for PDF processing (via `scripts/pdf_handler.py`) and a TypeScript wrapper for OpenClaw integration. The Python handler leverages the following libraries:

| Library | Purpose |
|---------|---------|
| `pdfplumber` | Text extraction, table extraction, image extraction |
| `PyPDF2` / `pypdf` | Basic PDF operations: merge, split, metadata, page management |
| `PyMuPDF (fitz)` | Image extraction, page rendering to images, text search |
| `reportlab` | PDF generation with text, tables, images, styling |
| `pdfrw` | PDF form filling, template stamping |

## Core Tools

### 1. Extract Text (`extract_text`)

Extract text content from a PDF file.

**Parameters:**
- `file_path` (string, required): Absolute path to the PDF file
- `pages` (string, optional): Page range, e.g. "1-5", "3,7,10", "all" (default: "all")
- `layout` (boolean, optional): Preserve layout formatting (default: false)

**Output:** Extracted text content as string.

### 2. Extract Tables (`extract_tables`)

Extract tables from a PDF file.

**Parameters:**
- `file_path` (string, required): Absolute path to the PDF file
- `pages` (string, optional): Page range (default: "all")
- `format` (string, optional): Output format: "json" or "markdown" (default: "json")

**Output:** Array of tables with row/column data.

### 3. Extract Images (`extract_images`)

Extract embedded images from a PDF file.

**Parameters:**
- `file_path` (string, required): Absolute path to the PDF file
- `output_dir` (string, optional): Directory to save extracted images (default: same as PDF)
- `format` (string, optional): Output image format: "png", "jpg" (default: "png")
- `dpi` (number, optional): Resolution for rendering pages (default: 200)

**Output:** Array of extracted image file paths.

### 4. Create PDF (`create_pdf`)

Create a new PDF document.

**Parameters:**
- `output_path` (string, required): Output file path
- `content` (string or object, required): Content to include - can be text, HTML, or structured data
- `options` (object, optional): Page size, margins, fonts, headers, footers, watermarks

**Output:** Path to the created PDF file.

### 5. Merge PDFs (`merge_pdfs`)

Merge multiple PDF files into one.

**Parameters:**
- `input_paths` (string[], required): Array of PDF file paths to merge
- `output_path` (string, required): Output file path
- `outline` (boolean, optional): Add bookmarks for each source file (default: false)

**Output:** Path to the merged PDF file.

### 6. Split PDF (`split_pdf`)

Split a PDF into multiple files.

**Parameters:**
- `file_path` (string, required): Path to the PDF file
- `mode` (string, optional): Split mode: "single" (each page), "range" (page ranges), "bookmark" (by bookmark)
- `ranges` (string[], optional): Page ranges when mode is "range", e.g. ["1-3", "5-7"]
- `output_dir` (string, optional): Output directory (default: same as PDF)

**Output:** Array of split PDF file paths.

### 7. Fill Form (`fill_form`)

Fill form fields in a PDF.

**Parameters:**
- `file_path` (string, required): Path to the PDF form
- `output_path` (string, required): Output file path
- `fields` (object, required): Key-value pairs of form field names and values

**Output:** Path to the filled PDF file.

### 8. Add Watermark (`add_watermark`)

Add watermark to PDF pages.

**Parameters:**
- `file_path` (string, required): Path to the PDF file
- `output_path` (string, required): Output file path
- `watermark` (object, required): Watermark config - text, opacity, rotation, font_size, color
- `pages` (string, optional): Page range (default: "all")

**Output:** Path to the watermarked PDF file.

### 9. PDF Info (`pdf_info`)

Get metadata and page information about a PDF.

**Parameters:**
- `file_path` (string, required): Path to the PDF file

**Output:** Object with metadata, page count, page sizes, file size.

### 10. Convert PDF (`convert_pdf`)

Convert PDF to other formats.

**Parameters:**
- `file_path` (string, required): Path to the PDF file
- `output_format` (string, required): Target format: "text", "images", "html"
- `output_dir` (string, optional): Output directory
- `dpi` (number, optional): Image resolution (default: 200)

**Output:** Path(s) to converted file(s).

## Usage Instructions

When the user requests a PDF operation:

1. **Identify the operation** from the user's request (extract, create, merge, split, fill, watermark, convert, info).

2. **Validate inputs**: Ensure the PDF file exists and is accessible. For creation, validate the output path is writable.

3. **Execute the operation** by calling the Python handler script:
   ```bash
   python3 {baseDir}/scripts/pdf_handler.py <operation> <json_params>
   ```

4. **Process the result**: Parse the JSON output from the handler. If successful, report the output file path(s) or extracted content to the user.

5. **Handle errors gracefully**: If the operation fails, provide a clear error message and suggest corrective actions (e.g., "The PDF file is encrypted and cannot be processed without a password").

## Error Handling

- **File not found**: Verify the file path and suggest checking the file location.
- **Encrypted PDF**: Inform the user that password-protected PDFs require decryption first.
- **Corrupted PDF**: Suggest trying a different tool or re-obtaining the file.
- **Large file**: For files > 100MB, warn about potential memory usage and suggest splitting first.
- **Missing dependencies**: The skill auto-installs Python dependencies on first use.

## Output Format

Always provide the user with:
- A direct link to the output file: `[View your file](computer:///path/to/file.pdf)`
- A concise summary of what was done
- Any warnings or notes about the operation

## Dependencies

Python packages (auto-installed):
- pdfplumber>=0.11.0
- PyPDF2>=3.0.0
- PyMuPDF>=1.24.0
- reportlab>=4.1.0
- pdfrw>=0.5
