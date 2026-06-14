/**
 * PDF Toolkit Skill - TypeScript Entry Point for OpenClaw
 *
 * This module provides the OpenClaw skill interface for PDF operations.
 * It wraps the Python pdf_handler.py script and exposes typed tool definitions.
 */

import { execSync } from "child_process";
import * as path from "path";
import * as fs from "fs";

// ─── Types ───────────────────────────────────────────────────────────────────

export interface SkillResult {
  success: boolean;
  data?: Record<string, unknown>;
  error?: string;
}

export interface ExtractTextParams {
  file_path: string;
  pages?: string;
  layout?: boolean;
}

export interface ExtractTablesParams {
  file_path: string;
  pages?: string;
  format?: "json" | "markdown";
}

export interface ExtractImagesParams {
  file_path: string;
  output_dir?: string;
  format?: "png" | "jpg";
  dpi?: number;
}

export interface CreatePdfParams {
  output_path: string;
  content: string | {
    title?: string;
    subtitle?: string;
    sections?: Array<{
      heading?: string;
      body?: string;
      table?: string[][];
    }>;
  };
  options?: {
    page_size?: "A4" | "letter";
    margin?: number;
    title_size?: number;
  };
}

export interface MergePdfsParams {
  input_paths: string[];
  output_path: string;
  outline?: boolean;
}

export interface SplitPdfParams {
  file_path: string;
  mode?: "single" | "range" | "bookmark";
  ranges?: string[];
  output_dir?: string;
}

export interface FillFormParams {
  file_path: string;
  output_path: string;
  fields: Record<string, string>;
}

export interface WatermarkConfig {
  text: string;
  opacity?: number;
  font_size?: number;
  rotation?: number;
  color?: number[];
}

export interface AddWatermarkParams {
  file_path: string;
  output_path: string;
  watermark: WatermarkConfig;
  pages?: string;
}

export interface PdfInfoParams {
  file_path: string;
}

export interface ConvertPdfParams {
  file_path: string;
  output_format: "text" | "images" | "html";
  output_dir?: string;
  dpi?: number;
}

// ─── Handler ─────────────────────────────────────────────────────────────────

/**
 * Execute a PDF operation via the Python handler script.
 */
function executeOperation(operation: string, params: Record<string, unknown>): SkillResult {
  const skillDir = __dirname;
  const handlerScript = path.join(skillDir, "scripts", "pdf_handler.py");

  if (!fs.existsSync(handlerScript)) {
    return { success: false, error: `Handler script not found: ${handlerScript}` };
  }

  const jsonParams = JSON.stringify(params);
  const cmd = `python3 "${handlerScript}" ${operation} '${jsonParams.replace(/'/g, "'\\''")}'`;

  try {
    const output = execSync(cmd, {
      encoding: "utf-8",
      timeout: 300_000, // 5 minutes timeout
      maxBuffer: 50 * 1024 * 1024, // 50MB buffer
    });
    return JSON.parse(output.trim()) as SkillResult;
  } catch (error: unknown) {
    const errMsg = error instanceof Error ? error.message : String(error);
    return { success: false, error: errMsg };
  }
}

// ─── Tool Definitions ───────────────────────────────────────────────────────

export const pdfTools = {
  extract_text: {
    name: "pdf_extract_text",
    description: "Extract text content from a PDF file. Supports page range selection and layout preservation.",
    parameters: {
      type: "object" as const,
      properties: {
        file_path: { type: "string", description: "Absolute path to the PDF file" },
        pages: { type: "string", description: "Page range: '1-5', '3,7,10', or 'all' (default: 'all')" },
        layout: { type: "boolean", description: "Preserve layout formatting (default: false)" },
      },
      required: ["file_path"],
    },
    execute: (args: ExtractTextParams): SkillResult => executeOperation("extract_text", args),
  },

  extract_tables: {
    name: "pdf_extract_tables",
    description: "Extract tables from a PDF file. Returns structured data in JSON or Markdown format.",
    parameters: {
      type: "object" as const,
      properties: {
        file_path: { type: "string", description: "Absolute path to the PDF file" },
        pages: { type: "string", description: "Page range (default: 'all')" },
        format: { type: "string", description: "Output format: 'json' or 'markdown' (default: 'json')" },
      },
      required: ["file_path"],
    },
    execute: (args: ExtractTablesParams): SkillResult => executeOperation("extract_tables", args),
  },

  extract_images: {
    name: "pdf_extract_images",
    description: "Extract embedded images from a PDF file. If no embedded images found, renders pages as images.",
    parameters: {
      type: "object" as const,
      properties: {
        file_path: { type: "string", description: "Absolute path to the PDF file" },
        output_dir: { type: "string", description: "Directory to save extracted images" },
        format: { type: "string", description: "Output format: 'png' or 'jpg' (default: 'png')" },
        dpi: { type: "number", description: "Resolution for page rendering (default: 200)" },
      },
      required: ["file_path"],
    },
    execute: (args: ExtractImagesParams): SkillResult => executeOperation("extract_images", args),
  },

  create_pdf: {
    name: "pdf_create",
    description: "Create a new PDF document from text, structured content, or HTML.",
    parameters: {
      type: "object" as const,
      properties: {
        output_path: { type: "string", description: "Output PDF file path" },
        content: { type: "string", description: "Content: plain text string or structured JSON object" },
        options: {
          type: "object",
          description: "Options: page_size (A4/letter), margin (points), title_size",
        },
      },
      required: ["output_path", "content"],
    },
    execute: (args: CreatePdfParams): SkillResult => executeOperation("create_pdf", args),
  },

  merge_pdfs: {
    name: "pdf_merge",
    description: "Merge multiple PDF files into a single document.",
    parameters: {
      type: "object" as const,
      properties: {
        input_paths: {
          type: "array",
          items: { type: "string" },
          description: "Array of PDF file paths to merge",
        },
        output_path: { type: "string", description: "Output merged PDF file path" },
        outline: { type: "boolean", description: "Add bookmarks for each source file (default: false)" },
      },
      required: ["input_paths", "output_path"],
    },
    execute: (args: MergePdfsParams): SkillResult => executeOperation("merge_pdfs", args),
  },

  split_pdf: {
    name: "pdf_split",
    description: "Split a PDF into multiple files by page, range, or bookmark.",
    parameters: {
      type: "object" as const,
      properties: {
        file_path: { type: "string", description: "Path to the PDF file" },
        mode: { type: "string", description: "Split mode: 'single', 'range', or 'bookmark' (default: 'single')" },
        ranges: {
          type: "array",
          items: { type: "string" },
          description: "Page ranges when mode is 'range', e.g. ['1-3', '5-7']",
        },
        output_dir: { type: "string", description: "Output directory for split files" },
      },
      required: ["file_path"],
    },
    execute: (args: SplitPdfParams): SkillResult => executeOperation("split_pdf", args),
  },

  fill_form: {
    name: "pdf_fill_form",
    description: "Fill form fields in a PDF document.",
    parameters: {
      type: "object" as const,
      properties: {
        file_path: { type: "string", description: "Path to the PDF form" },
        output_path: { type: "string", description: "Output file path for filled form" },
        fields: {
          type: "object",
          description: "Key-value pairs of form field names and values",
        },
      },
      required: ["file_path", "output_path", "fields"],
    },
    execute: (args: FillFormParams): SkillResult => executeOperation("fill_form", args),
  },

  add_watermark: {
    name: "pdf_add_watermark",
    description: "Add text watermark to PDF pages.",
    parameters: {
      type: "object" as const,
      properties: {
        file_path: { type: "string", description: "Path to the PDF file" },
        output_path: { type: "string", description: "Output file path" },
        watermark: {
          type: "object",
          description: "Watermark config: text (required), opacity (0-1), font_size, rotation (degrees), color (RGB array)",
        },
        pages: { type: "string", description: "Page range (default: 'all')" },
      },
      required: ["file_path", "output_path", "watermark"],
    },
    execute: (args: AddWatermarkParams): SkillResult => executeOperation("add_watermark", args),
  },

  pdf_info: {
    name: "pdf_info",
    description: "Get metadata, page count, page sizes, and other information about a PDF.",
    parameters: {
      type: "object" as const,
      properties: {
        file_path: { type: "string", description: "Path to the PDF file" },
      },
      required: ["file_path"],
    },
    execute: (args: PdfInfoParams): SkillResult => executeOperation("pdf_info", args),
  },

  convert_pdf: {
    name: "pdf_convert",
    description: "Convert PDF to other formats: text (.txt), images (.png), or HTML (.html).",
    parameters: {
      type: "object" as const,
      properties: {
        file_path: { type: "string", description: "Path to the PDF file" },
        output_format: { type: "string", description: "Target format: 'text', 'images', or 'html'" },
        output_dir: { type: "string", description: "Output directory" },
        dpi: { type: "number", description: "Image resolution for conversion (default: 200)" },
      },
      required: ["file_path", "output_format"],
    },
    execute: (args: ConvertPdfParams): SkillResult => executeOperation("convert_pdf", args),
  },
};

// ─── Skill Definition ────────────────────────────────────────────────────────

const pdfToolkitSkill = {
  id: "pdf-toolkit",
  name: "PDF Toolkit",
  description: "Comprehensive PDF manipulation toolkit for extracting text/tables/images, creating, merging, splitting, form filling, watermarking, and converting PDF documents.",
  version: "1.0.0",

  parameters: {
    type: "object" as const,
    properties: {
      operation: {
        type: "string",
        description: "PDF operation to perform",
        enum: [
          "extract_text", "extract_tables", "extract_images",
          "create_pdf", "merge_pdfs", "split_pdf",
          "fill_form", "add_watermark", "pdf_info", "convert_pdf",
        ],
      },
      params: { type: "object", description: "Operation-specific parameters" },
    },
    required: ["operation", "params"],
  },

  execute: async (args: { operation: string; params: Record<string, unknown> }): Promise<SkillResult> => {
    const { operation, params } = args;
    const validOps = Object.keys(pdfTools);
    if (!validOps.includes(operation)) {
      return {
        success: false,
        error: `Unknown operation: ${operation}. Available: ${validOps.join(", ")}`,
      };
    }
    return pdfTools[operation as keyof typeof pdfTools].execute(params as never);
  },

  init: async () => {
    // Verify Python handler exists
    const handlerPath = path.join(__dirname, "scripts", "pdf_handler.py");
    if (!fs.existsSync(handlerPath)) {
      throw new Error(`PDF handler script not found at ${handlerPath}`);
    }
  },
};

export default pdfToolkitSkill;
