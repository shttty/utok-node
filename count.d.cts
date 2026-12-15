export type Encoding = 'claude-v3' | 'claude-v47' | 'claude-v5' | 'claude-v5-sonnet' | 'qwen3' | 'deepseek-v3' | 'kimi-k2' | 'glm5' | 'qwen2' | 'minimax' | 'llama4' | 'gemma3' | 'gemma4' | 'gemini4' | 'cl100k' | 'o200k' | 'jev';
export type Target = Encoding | { model: string; provider?: string };
export type Image = { type: 'image'; data?: string; mimeType?: string };
export type Block = { type: 'text'; text: string } | { type: 'thinking'; thinking: string }
  | { type: 'toolCall'; name: string; arguments: unknown } | Image;
export interface Message { role?: string; content: string | readonly Block[] }
export function encodingForModel(model: string, provider?: string): Encoding;
export function countTokens(input: string | readonly string[], target: Target): number;
export function countMessages(messages: readonly Message[], target: Target,
  options?: { imageTokens?: number | ((block: Image) => number) }): number;
