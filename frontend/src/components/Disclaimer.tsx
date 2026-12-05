import { Info } from "lucide-react";
import { t } from "../strings";

export default function Disclaimer() {
  return (
    <p role="note" className="flex items-start gap-2 rounded-2xl bg-careful-bg p-3 text-left text-sm font-medium text-careful">
      <Info className="mt-0.5 size-4 shrink-0" aria-hidden />
      {t.disclaimer}
    </p>
  );
}
