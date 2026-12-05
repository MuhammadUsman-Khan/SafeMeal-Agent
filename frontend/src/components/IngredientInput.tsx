import { X } from "lucide-react";
import type { RefObject } from "react";
import { parseIngredients } from "../lib/parseIngredients";
import { t } from "../strings";

interface Props {
  value: string;
  onChange: (value: string) => void;
  inputRef: RefObject<HTMLTextAreaElement>;
}

export default function IngredientInput({ value, onChange, inputRef }: Props) {
  const parsed = parseIngredients(value);
  return (
    <>
      <label htmlFor="ingredients" className="mb-1 block text-sm font-semibold text-muted">{t.ingredientsLabel}</label>
      <textarea id="ingredients" ref={inputRef} rows={3} maxLength={1000} value={value}
        placeholder={t.ingredientsPlaceholder} onChange={(e) => onChange(e.target.value)}
        className="w-full rounded-xl border-2 border-stone-200 p-3 focus:border-brand" />
      {parsed.length > 0 && (
        <ul className="mt-2 flex flex-wrap gap-2">
          {parsed.map((name, i) => (
            <li key={`${name}-${i}`}>
              <button type="button" aria-label={`Remove ${name}`}
                onClick={() => onChange(parsed.filter((_, j) => j !== i).join(", "))}
                className="flex min-h-11 items-center gap-1 rounded-full bg-safe-bg px-3 text-left text-sm font-medium text-brand">
                {name}<X className="size-4 shrink-0" aria-hidden />
              </button>
            </li>
          ))}
        </ul>
      )}
    </>
  );
}
