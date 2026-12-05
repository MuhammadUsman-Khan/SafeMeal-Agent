import { ShieldCheck } from "lucide-react";
import { t } from "../strings";

export default function Header() {
  return (
    <header className="m-3 rounded-3xl bg-linear-to-br from-brand to-[#0f4526] px-5 py-6 text-white">
      <div className="flex items-center gap-3">
        <span className="grid size-12 place-items-center rounded-2xl bg-white/15">
          <ShieldCheck className="size-7" aria-hidden />
        </span>
        <div>
          <h1 className="text-2xl font-extrabold tracking-tight">{t.appName}</h1>
          <p className="text-sm text-green-100">{t.tagline}</p>
        </div>
      </div>
      <p className="mt-4 text-sm leading-relaxed text-green-50">{t.intro}</p>
    </header>
  );
}
