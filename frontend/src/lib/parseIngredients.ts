/** Split on commas/newlines, but keep "biscuits (flour, sugar)" together. */
export function parseIngredients(text: string): string[] {
  const parts: string[] = [];
  let depth = 0;
  let current = "";
  for (const ch of text) {
    if (ch === "(") depth++;
    if (ch === ")") depth = Math.max(0, depth - 1);
    if (ch === "\n" || (ch === "," && depth === 0)) {
      parts.push(current);
      current = "";
      if (ch === "\n") depth = 0;
    } else current += ch;
  }
  parts.push(current);
  return parts.map((p) => p.trim()).filter(Boolean);
}
