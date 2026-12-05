import { ScanText } from "lucide-react";
import { t } from "../strings";
import type { PhotoReadout as Readout } from "../types";

const WORDS = /\b(peanuts?|groundnuts?|milk(?: powder)?|whey|casein|lactose|butter|cheese|cream|wheat|barley|rye|semolina|gluten|soy(?:a)?|lecithin|sesame|tahini|eggs?|almonds?|cashews?|walnuts?|hazelnuts?|pistachios?|fish|tuna|shrimps?|prawns?|crab)\b/gi;

export default function PhotoReadout({ readouts }: { readouts: Readout[] }) {
  if (readouts.length === 0) return null;
  return (
    <section className="card space-y-3">
      <h2 className="flex items-center gap-2 font-bold"><ScanText className="size-5 text-brand" aria-hidden />{t.readFromPhoto}</h2>
      {readouts.map((r) => (
        <p key={r.photo_index} className="rounded-xl bg-canvas p-3 text-sm">
          <strong>Photo {r.photo_index}: </strong>
          {r.readable
            // split() with one capture group puts the matched words at odd positions
            ? r.detected_text.split(WORDS).map((part, i) =>
                i % 2 ? <mark key={i} className="rounded bg-amber-200 px-0.5 font-semibold">{part}</mark> : part)
            : <span className="font-medium text-careful">{t.unreadable}</span>}
        </p>
      ))}
    </section>
  );
}
