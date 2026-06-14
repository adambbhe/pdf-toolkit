/**
 * PDF Toolkit - Shared Type Definitions
 */

export interface PdfOperationResult {
  success: boolean;
  data?: Record<string, unknown>;
  error?: string;
}

export interface PdfPageInfo {
  width: number;
  height: number;
}

export interface PdfMetadata {
  title: string;
  author: string;
  subject: string;
  creator: string;
  producer: string;
  creation_date: string;
  modification_date: string;
  pages: number;
  page_sizes: PdfPageInfo[];
  is_encrypted: boolean;
  file_size: number;
}

export interface ExtractedImage {
  page: number;
  image_index: number;
  path: string;
  size: number;
  note?: string;
}

export interface ExtractedTable {
  page: number;
  table_index: number;
  rows: number;
  cols: number;
  data: string[][];
  markdown?: string;
}

export type PageRange = "all" | string;

export type SplitMode = "single" | "range" | "bookmark";

export type OutputFormat = "text" | "images" | "html";

export type ImageFormat = "png" | "jpg";

export type PageSize = "A4" | "letter";

export interface WatermarkOptions {
  text: string;
  opacity?: number;
  font_size?: number;
  rotation?: number;
  color?: number[];
}
