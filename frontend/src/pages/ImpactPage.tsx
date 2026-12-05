import { useCallback, useEffect, useState } from "react";
import { getStats } from "../api/client";
import ErrorBanner from "../components/ErrorBanner";
import { t } from "../strings";
import type { Stats } from "../types";

export default function ImpactPage() {
  const [stats, setStats] = useState<Stats>();
  const [error, setError] = useState<string>();
  const load = useCallback(() => {
    setError(undefined);
    getStats().then(setStats).catch((e: Error) => setError(e.message));
  }, []);
  useEffect(load, [load]);

  if (error) return <ErrorBanner message={error} onRetry={load} />;
  if (!stats) return <p role="status" className="card">Loading…</p>;

  const cards = [
    ["Food checks", stats.total_checks], ["Items checked", stats.items_checked],
    ["Risky items flagged", stats.avoid_flagged], ["Safety-net catches", stats.safety_net_overrides],
  ] as const;
  const max = Math.max(1, ...stats.top_allergens.map((a) => a.count));

  return (
    <div className="space-y-4">
      <h2 className="text-xl font-extrabold">{t.impact}</h2>
      <ul className="grid grid-cols-2 gap-3">
        {cards.map(([label, value]) => (
          <li key={label} className="card"><p className="text-3xl font-extrabold text-brand">{value}</p><p className="text-sm text-muted">{label}</p></li>
        ))}
      </ul>
      <section className="card space-y-3">
        <h3 className="font-bold">Most selected allergies</h3>
        {stats.top_allergens.length === 0 && <p className="text-sm text-muted">No checks yet.</p>}
        {stats.top_allergens.map((a) => (
          <div key={a.key}>
            <p className="flex justify-between text-sm font-medium"><span>{a.label}</span><span>{a.count}</span></p>
            <div className="mt-1 h-2 rounded-full bg-stone-100"><div className="h-2 rounded-full bg-brand" style={{ width: `${(a.count / max) * 100}%` }} /></div>
          </div>
        ))}
      </section>
      <p className="text-sm text-muted">Anonymous counts only. No photos or typed text are stored.</p>
    </div>
  );
}
