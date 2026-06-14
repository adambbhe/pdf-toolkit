/**
 * PDF Toolkit - Tool Definitions for OpenClaw Registration
 *
 * This file exports tool definitions that can be registered with
 * the OpenClaw agent for AI-driven PDF operations.
 */

import { pdfTools } from "./index";

export type PdfToolName = keyof typeof pdfTools;

export interface ToolDefinition {
  name: string;
  description: string;
  parameters: {
    type: "object";
    properties: Record<string, Record<string, unknown>>;
    required: string[];
  };
  execute: (args: Record<string, unknown>) => Promise<import("./types").PdfOperationResult>;
}

/**
 * Get all available PDF tool definitions.
 */
export function getAllTools(): ToolDefinition[] {
  return Object.values(pdfTools) as unknown as ToolDefinition[];
}

/**
 * Get a specific PDF tool by name.
 */
export function getTool(name: string): ToolDefinition | undefined {
  const tool = Object.values(pdfTools).find((t) => t.name === name);
  return tool as unknown as ToolDefinition | undefined;
}

/**
 * Get the list of available operation names.
 */
export function getAvailableOperations(): string[] {
  return Object.keys(pdfTools);
}

export { pdfTools };
