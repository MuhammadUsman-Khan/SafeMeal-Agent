import { TriangleAlert } from "lucide-react";
import { t } from "../strings";

interface Props { message: string; onRetry?: () => void; onSample?: () => void }

export default function ErrorBanner({ message, onRetry, onSample }: Props) {
  return (
    <div role="alert" className="rounded-2xl border-2 border-avoid/30 bg-avoid-bg p-4">
      <p className="flex items-start gap-2 font-semibold text-avoid"><TriangleAlert className="mt-0.5 size-5 shrink-0" aria-hidden />{message}</p>
      {(onRetry || onSample) && (
        <div className="mt-3 flex flex-wrap gap-2">
          {onRetry && <button type="button" onClick={onRetry} className="min-h-11 rounded-xl bg-avoid px-4 font-semibold text-white">{t.retry}</button>}
          {onSample && <button type="button" onClick={onSample} className="min-h-11 rounded-xl border-2 border-avoid px-4 font-semibold text-avoid">{t.sample}</button>}
        </div>
      )}
    </div>
  );
}
