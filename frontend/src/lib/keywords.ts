export const MAX_KEYWORDS = 15;
const MAX_LENGTH = 40;

/** Add comma / semicolon / newline separated words, without duplicates. */
export function mergeKeywords(current: string[], text: string): string[] {
  const out = [...current];
  for (const part of text.split(/[,;\n\u060C]/)) {
    const word = part.trim().replace(/\s+/g, " ").slice(0, MAX_LENGTH).toLowerCase();
    if (word && !out.includes(word)) out.push(word);
  }
  return out.slice(0, MAX_KEYWORDS);
}
