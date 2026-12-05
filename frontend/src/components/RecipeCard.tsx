import { ChefHat, Clock } from "lucide-react";
import { t } from "../strings";
import type { Recipe } from "../types";

export default function RecipeCard({ recipe, open }: { recipe: Recipe; open: boolean }) {
  return (
    <details className="card group" open={open}>
      <summary className="flex min-h-11 cursor-pointer list-none items-center gap-3">
        <span className="grid size-11 shrink-0 place-items-center rounded-xl bg-safe-bg text-brand"><ChefHat aria-hidden /></span>
        <span className="flex-1">
          <span className="block font-bold">{recipe.title}</span>
          <span className="flex items-center gap-1 text-sm text-muted"><Clock className="size-3.5" aria-hidden />{recipe.time_minutes} {t.minutes}</span>
        </span>
        <span aria-hidden className="text-xl text-muted transition group-open:rotate-45">+</span>
      </summary>
      <p className="mt-3 text-sm"><strong>{t.uses}:</strong> {recipe.uses.join(", ")}</p>
      <ol className="mt-2 list-decimal space-y-2 pl-5 text-sm leading-relaxed marker:font-bold marker:text-brand">
        {recipe.steps.map((s, i) => <li key={i}>{s}</li>)}
      </ol>
    </details>
  );
}
