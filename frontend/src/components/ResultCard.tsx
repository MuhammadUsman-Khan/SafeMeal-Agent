import { motion } from "framer-motion";
import { Camera, ShieldAlert } from "lucide-react";
import { t } from "../strings";
import type { Item } from "../types";
import { ratingStyle } from "./rating";

export default function ResultCard({ item, index }: { item: Item; index: number }) {
  const { Icon, bg, text, border } = ratingStyle[item.rating];
  return (
    <motion.li initial={{ y: 16, opacity: 0 }} animate={{ y: 0, opacity: 1 }}
      transition={{ delay: 0.2 + index * 0.07 }} className={`card border-l-6 ${border}`}>
      <div className="flex items-start justify-between gap-3">
        <h3 className="min-w-0 wrap-break-word font-bold first-letter:uppercase">{item.name}</h3>
        <span className={`flex shrink-0 items-center gap-1 rounded-full px-2.5 py-1 text-xs font-bold ${bg} ${text}`}>
          <Icon className="size-4" aria-hidden />{t.ratings[item.rating]}
        </span>
      </div>
      <p className="mt-1 text-sm leading-relaxed">{item.reason}</p>
      <div className="mt-2 flex flex-wrap items-center gap-2">
        {item.safety_net_override && (
          <span className="flex items-center gap-1 rounded-full bg-brand px-2.5 py-1 text-xs font-bold text-white">
            <ShieldAlert className="size-3.5" aria-hidden />{t.safetyBadge}
          </span>
        )}
        {item.source === "photo" && (
          <span className="flex items-center gap-1 text-xs text-muted"><Camera className="size-3.5" aria-hidden />Photo</span>
        )}
      </div>
      {item.explanation && (
        <details className="mt-1 text-sm">
          <summary className="flex min-h-11 cursor-pointer items-center font-semibold text-brand">{t.whatIsThis}</summary>
          <p className="text-muted">{item.explanation}</p>
        </details>
      )}
    </motion.li>
  );
}
