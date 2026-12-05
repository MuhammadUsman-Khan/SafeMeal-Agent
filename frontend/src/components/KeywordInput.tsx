import { Plus, X } from "lucide-react";
import { MAX_KEYWORDS, mergeKeywords } from "../lib/keywords";
import { t } from "../strings";

interface Props {
  keywords: string[];
  draft: string;
  onKeywords: (keywords: string[]) => void;
  onDraft: (draft: string) => void;
}

export default function KeywordInput({ keywords, draft, onKeywords, onDraft }: Props) {
  const full = keywords.length >= MAX_KEYWORDS;
  function add(text: string) {
    onKeywords(mergeKeywords(keywords, text));
    onDraft("");
  }

  return (
    <div className="mt-4">
      <label htmlFor="keyword" className="block text-sm font-semibold text-muted">{t.otherNeed}</label>
      <div className="mt-1 flex gap-2">
        <input id="keyword" value={draft} maxLength={200} disabled={full} placeholder={t.otherPlaceholder}
          enterKeyHint="done" aria-describedby="keyword-hint"
          onChange={(e) => (/[,;\n]/.test(e.target.value) ? add(e.target.value) : onDraft(e.target.value))}
          onKeyDown={(e) => { if (e.key === "Enter") { e.preventDefault(); add(draft); } }}
          className="min-h-11 min-w-0 flex-1 rounded-xl border-2 border-stone-200 px-3 focus:border-brand" />
        <button type="button" onClick={() => add(draft)} disabled={!draft.trim() || full}
          className="flex min-h-11 items-center gap-1 rounded-xl bg-brand px-4 font-semibold text-white disabled:bg-stone-300 disabled:text-stone-600">
          <Plus className="size-4" aria-hidden />{t.add}
        </button>
      </div>
      <p id="keyword-hint" className="mt-1 text-xs text-muted">{t.keywordHint}</p>
      {keywords.length > 0 && (
        <ul className="mt-2 flex flex-wrap gap-2" aria-live="polite">
          {keywords.map((k) => (
            <li key={k}>
              <button type="button" aria-label={`Remove ${k}`} onClick={() => onKeywords(keywords.filter((x) => x !== k))}
                className="flex min-h-11 items-center gap-1 rounded-full bg-brand px-4 text-sm font-semibold text-white">
                {k}<X className="size-4" aria-hidden />
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
