# PDF Toolkit - OpenClaw Skill

Comprehensive PDF manipulation toolkit for OpenClaw AI agents. Extract text, tables, and images from PDFs; create, merge, split, watermark, fill forms, and convert PDF documents.

## Features

| Operation | Description |
|-----------|-------------|
| **Extract Text** | Extract text content with page range selection and layout preservation |
| **Extract Tables** | Extract tables as JSON or Markdown |
| **Extract Images** | Extract embedded images or render pages as images |
| **Create PDF** | Generate new PDFs from text, structured content, or HTML |
| **Merge PDFs** | Combine multiple PDFs into one with optional bookmarks |
| **Split PDF** | Split PDF by page, range, or bookmark |
| **Fill Forms** | Fill interactive PDF form fields |
| **Add Watermark** | Add text watermarks with customizable opacity, size, rotation |
| **PDF Info** | Get metadata, page count, page sizes, encryption status |
| **Convert** | Convert PDF to text, images, or HTML |

## Installation

### Via OpenClaw CLI

```bash
# Copy skill to workspace
mkdir -p ~/.openclaw/workspace/skills
cp -r pdf-toolkit ~/.openclaw/workspace/skills/

# Or install from ClawHub (if published)
openclaw skills install pdf-toolkit
```

### Manual Installation

1. Copy the `pdf-toolkit` directory to your OpenClaw skills folder:
   ```bash
   cp -r pdf-toolkit ~/.openclaw/workspace/skills/
   ```

2. Install Python dependencies:
   ```bash
   cd ~/.openclaw/workspace/skills/pdf-toolkit
   npm run install-deps
   ```

3. Build TypeScript:
   ```bash
   npm install && npm run build
   ```

4. Restart OpenClaw gateway:
   ```bash
   openclaw gateway restart
   ```

5. Verify installation:
   ```bash
   openclaw skills list
   ```

## Dependencies

### Python (auto-installed on first use)
- `pdfplumber>=0.11.0` - Text/table extraction
- `PyPDF2>=3.0.0` - Basic PDF operations
- `PyMuPDF>=1.24.0` - Image extraction, rendering
- `reportlab>=4.1.0` - PDF generation
- `pdfrw>=0.5` - Form filling

### Node.js
- Node.js >= 18.0.0
- TypeScript >= 5.4.0 (dev)

## Usage Examples

### Extract text from PDF
```
"Extract all text from /path/to/document.pdf"
```

### Extract tables
```
"Extract tables from pages 1-5 of /path/to/report.pdf as markdown"
```

### Create PDF
```
"Create a PDF report at /path/to/output.pdf with title 'Monthly Report' and sections for Q1-Q4"
```

### Merge PDFs
```
"Merge these 3 PDF files into one: file1.pdf, file2.pdf, file3.pdf"
```

### Split PDF
```
"Split /path/to/large.pdf into individual pages"
```

### Add watermark
```
"Add a 'CONFIDENTIAL' watermark to all pages of /path/to/document.pdf"
```

### Fill form
```
"Fill the PDF form at /path/to/form.pdf with name='John', date='2025-01-01'"
```

### Convert PDF
```
"Convert /path/to/document.pdf to text"
```

## Project Structure

```
pdf-toolkit/
├── SKILL.md              # Skill metadata and AI instructions (required)
├── README.md             # User documentation
├── package.json          # Node.js configuration
├── tsconfig.json         # TypeScript configuration
├── src/
│   ├── index.ts          # Core logic and skill definition
│   ├── tools.ts          # Tool definitions for registration
│   └── types.ts          # Shared type definitions
├── scripts/
│   └── pdf_handler.py    # Python PDF processing engine
└── tests/
    └── (test files)
```

## Configuration

You can configure the skill in `~/.openclaw/openclaw.json`:

```json
{
  "skills": {
    "entries": {
      "pdf-toolkit": {
        "enabled": true
      }
    }
  }
}
```

## License

MIT
