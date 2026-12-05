import { Bean, Check, Egg, Fish, Milk, Nut, Shell, Sprout, TreeDeciduous, Wheat, type LucideIcon } from "lucide-react";
import { t } from "../strings";
import type { Allergen } from "../types";

const icons: Record<string, LucideIcon> = {
  nut: Nut, milk: Milk, wheat: Wheat, bean: Bean, sprout: Sprout, egg: Egg,
  "tree-deciduous": TreeDeciduous, fish: Fish, shell: Shell,
};

interface Props {
  allergens: Allergen[];
  selected: string[];
  onToggle: (key: string) => void;
  customNeeds: string;
  onCustomNeeds: (value: string) => void;
}

export default function AllergyPicker({ allergens, selected, onToggle, customNeeds, onCustomNeeds }: Props) {
  return (
    <>
      <div className="grid grid-cols-2 gap-2">
        {allergens.map((a) => {
          const on = selected.includes(a.key);
          const Icon = on ? Check : (icons[a.icon] ?? Sprout);
          return (
            <button key={a.key} type="button" aria-pressed={on} onClick={() => onToggle(a.key)}
              className={`flex min-h-12 items-center gap-2 rounded-xl border-2 px-3 text-left text-sm font-semibold transition ${
                on ? "border-brand bg-brand text-white" : "border-stone-200 bg-white hover:border-accent"}`}>
              <Icon className="size-5 shrink-0" aria-hidden />
              {a.label}
            </button>
          );
        })}
      </div>
      <label className="mt-3 block text-sm font-semibold text-muted">
        {t.otherNeed}
        <input value={customNeeds} maxLength={200} placeholder={t.otherPlaceholder}
          onChange={(e) => onCustomNeeds(e.target.value)}
          className="mt-1 min-h-11 w-full rounded-xl border-2 border-stone-200 px-3 text-base font-normal text-ink focus:border-brand" />
      </label>
    </>
  );
}
