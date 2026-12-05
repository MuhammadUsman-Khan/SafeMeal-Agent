import { LoaderCircle } from "lucide-react";
import { useEffect, useState } from "react";
import { t } from "../strings";

export default function LoadingState() {
  const [i, setI] = useState(0);
  useEffect(() => {
    const id = setInterval(() => setI((n) => Math.min(n + 1, t.loading.length - 1)), 2500);
    return () => clearInterval(id);
  }, []);
  return (
    <div className="space-y-3">
      <p role="status" className="card flex items-center gap-3 font-semibold text-brand">
        <LoaderCircle className="size-6 shrink-0 animate-spin" aria-hidden />
        {t.loading[i]}
      </p>
      {[0, 1, 2, 3].map((n) => (
        <div key={n} aria-hidden className="card animate-pulse space-y-3">
          <div className="h-4 w-1/2 rounded bg-stone-200" />
          <div className="h-3 w-5/6 rounded bg-stone-100" />
        </div>
      ))}
    </div>
  );
}
