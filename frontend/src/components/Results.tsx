import { t } from "../strings";
import type { CheckResponse } from "../types";
import PhotoReadout from "./PhotoReadout";
import RecipeCard from "./RecipeCard";
import ResultCard from "./ResultCard";
import SummaryBar from "./SummaryBar";

interface Props { result: CheckResponse; isSample: boolean; checkedFor: string[]; onEdit: () => void; onReset: () => void }

export default function Results({ result, isSample, checkedFor, onEdit, onReset }: Props) {
  return (
    <div className="space-y-4" aria-live="polite">
      {isSample && <p className="rounded-2xl border-2 border-dashed border-brand bg-white p-3 text-center text-sm font-semibold text-brand">{t.sampleBanner}</p>}
      {result.needs_typed_input && (
        <div role="alert" className="rounded-2xl bg-careful-bg p-4 font-semibold text-careful">
          {result.needs_typed_input_message ?? t.typeInstead}
          <button type="button" onClick={onEdit} className="mt-3 block min-h-11 rounded-xl bg-careful px-4 text-white">{t.edit}</button>
        </div>
      )}
      {checkedFor.length > 0 && (
        <div className="flex flex-wrap items-center gap-2 text-sm">
          <span className="font-semibold text-muted">{t.checkedFor}:</span>
          {checkedFor.map((c) => <span key={c} className="rounded-full bg-brand px-3 py-1 font-semibold text-white first-letter:uppercase">{c}</span>)}
        </div>
      )}
      <SummaryBar summary={result.summary} />
      <PhotoReadout readouts={result.photo_readouts} />
      {result.items.length === 0
        ? <p className="card text-center">{t.noItems}</p>
        : <ul className="space-y-3">{result.items.map((item, i) => <ResultCard key={`${item.name}-${i}`} item={item} index={i} />)}</ul>}
      <section className="space-y-3">
        <h2 className="pt-2 text-xl font-extrabold">{t.recipes}</h2>
        {result.recipes.length === 0
          ? <p className="card text-sm text-muted">{t.noRecipes}</p>
          : result.recipes.map((r, i) => <RecipeCard key={`${r.title}-${i}`} recipe={r} open={i === 0} />)}
      </section>
      <p className="text-sm text-muted">{result.general_note}</p>
      <div className="grid grid-cols-2 gap-2">
        <button type="button" onClick={onEdit} className="min-h-12 rounded-xl border-2 border-brand font-semibold text-brand">{t.edit}</button>
        <button type="button" onClick={onReset} className="min-h-12 rounded-xl bg-brand font-semibold text-white">{t.again}</button>
      </div>
    </div>
  );
}
