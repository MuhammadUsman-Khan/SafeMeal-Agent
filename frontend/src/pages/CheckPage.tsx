import { Search } from "lucide-react";
import { useCallback, useEffect, useRef, useState } from "react";
import { useSearchParams } from "react-router-dom";
import { checkFood, getAllergens, getDemo } from "../api/client";
import AllergyPicker from "../components/AllergyPicker";
import ErrorBanner from "../components/ErrorBanner";
import IngredientInput from "../components/IngredientInput";
import KeywordInput from "../components/KeywordInput";
import LoadingState from "../components/LoadingState";
import PhotoUploader, { MAX_PHOTOS, type Photo } from "../components/PhotoUploader";
import Results from "../components/Results";
import Step from "../components/Step";
import { mergeKeywords } from "../lib/keywords";
import { t } from "../strings";
import type { Allergen, CheckResponse } from "../types";

// Used only if /api/allergens cannot be reached.
const FALLBACK: Allergen[] = [
  ["peanut", "Peanuts", "nut"], ["milk", "Milk / Lactose", "milk"], ["gluten", "Gluten / Wheat", "wheat"],
  ["soy", "Soy", "bean"], ["sesame", "Sesame", "sprout"], ["egg", "Eggs", "egg"],
  ["tree_nut", "Tree nuts", "tree-deciduous"], ["fish", "Fish", "fish"], ["shellfish", "Shellfish", "shell"],
].map(([key, label, icon], i) => ({ key, label, icon, sort_order: i + 1 }));

type View =
  | { name: "input"; error?: string; notice?: string }
  | { name: "loading" }
  | { name: "results"; result: CheckResponse; isSample: boolean };

export default function CheckPage() {
  const [params, setParams] = useSearchParams();
  const wantsDemo = params.get("demo") === "1";
  const [allergens, setAllergens] = useState<Allergen[]>(FALLBACK);
  const [selected, setSelected] = useState<string[]>([]);
  const [keywords, setKeywords] = useState<string[]>([]);
  const [draft, setDraft] = useState("");
  const [ingredients, setIngredients] = useState("");
  const [photos, setPhotos] = useState<Photo[]>([]);
  const [view, setView] = useState<View>({ name: "input" });
  const [failures, setFailures] = useState(0);
  const textRef = useRef<HTMLTextAreaElement>(null);
  const focusText = useRef(false);
  const run = useRef(0); // ignores answers from abandoned requests

  const showSample = useCallback(async () => {
    const id = ++run.current;
    setView({ name: "loading" });
    const result = await getDemo();
    if (id === run.current) setView({ name: "results", result, isSample: true });
  }, []);

  useEffect(() => { getAllergens().then(setAllergens).catch(() => {}); }, []);
  useEffect(() => { if (wantsDemo) void showSample(); }, [wantsDemo, showSample]);

  useEffect(() => {
    if (view.name !== "input") {
      window.scrollTo({ top: 0, behavior: "smooth" });
    } else if (focusText.current) {
      focusText.current = false;
      textRef.current?.scrollIntoView({ block: "center" });
      textRef.current?.focus();
    }
  }, [view.name]);

  const hasInput = ingredients.trim() !== "" || photos.length > 0;

  async function submit() {
    if (!hasInput) return;
    // A word still in the box counts too: never silently drop an allergy.
    const allKeywords = mergeKeywords(keywords, draft);
    setKeywords(allKeywords);
    setDraft("");
    const id = ++run.current;
    setView({ name: "loading" });
    try {
      const result = await checkFood({ allergens: selected, customNeeds: allKeywords.join(", "), ingredients, photos: photos.map((p) => p.blob) });
      if (id !== run.current) return;
      setFailures(0);
      if (result.needs_typed_input && result.items.length === 0) {
        focusText.current = true;
        setView({ name: "input", notice: result.needs_typed_input_message ?? t.typeInstead });
      } else setView({ name: "results", result, isSample: false });
    } catch (e) {
      if (id !== run.current) return;
      setFailures((n) => n + 1);
      setView({ name: "input", error: e instanceof Error ? e.message : String(e) });
    }
  }

  function leaveResults(reset: boolean) {
    run.current++;
    if (wantsDemo) setParams({}, { replace: true });
    if (reset) {
      photos.forEach((p) => URL.revokeObjectURL(p.url));
      setSelected([]); setKeywords([]); setDraft(""); setIngredients(""); setPhotos([]);
    } else focusText.current = true;
    setView({ name: "input" });
  }

  if (view.name === "loading") return <LoadingState />;
  if (view.name === "results")
    return <Results result={view.result} isSample={view.isSample}
      checkedFor={view.isSample ? [] : [...allergens.filter((a) => selected.includes(a.key)).map((a) => a.label), ...keywords]} onEdit={() => leaveResults(false)} onReset={() => leaveResults(true)} />;

  return (
    <form className="space-y-4" onSubmit={(e) => { e.preventDefault(); void submit(); }}>
      {view.error && <ErrorBanner message={view.error} onRetry={hasInput ? () => void submit() : undefined}
        onSample={failures >= 2 ? () => void showSample() : undefined} />}
      <Step number={1} title={t.step1}>
        <AllergyPicker allergens={allergens} selected={selected}
          onToggle={(key) => setSelected((s) => (s.includes(key) ? s.filter((k) => k !== key) : [...s, key]))} />
        <KeywordInput keywords={keywords} draft={draft} onKeywords={setKeywords} onDraft={setDraft} />
      </Step>
      <Step number={2} title={t.step2}>
        {view.notice && <p role="alert" className="mb-3 rounded-xl bg-careful-bg p-3 font-semibold text-careful">{view.notice}</p>}
        <IngredientInput value={ingredients} onChange={setIngredients} inputRef={textRef} />
        <PhotoUploader photos={photos} onAdd={(added) => setPhotos((p) => [...p, ...added].slice(0, MAX_PHOTOS))}
          onRemove={(id) => setPhotos((list) => { const p = list.find((x) => x.id === id); if (p) URL.revokeObjectURL(p.url); return list.filter((x) => x.id !== id); })} />
      </Step>
      <div className="fixed inset-x-0 bottom-0 z-10 bg-linear-to-t from-canvas via-canvas to-transparent px-4 pb-[max(1rem,env(safe-area-inset-bottom))] pt-4">
        <button type="submit" disabled={!hasInput}
          className="mx-auto flex min-h-14 w-full max-w-[448px] items-center justify-center gap-2 rounded-2xl bg-brand text-lg font-bold text-white shadow-lg transition active:scale-[0.98] disabled:bg-stone-300 disabled:text-stone-600 disabled:shadow-none">
          <Search className="size-5" aria-hidden />{t.check}
        </button>
      </div>
    </form>
  );
}
