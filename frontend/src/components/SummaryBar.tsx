import { motion } from "framer-motion";
import { t } from "../strings";
import type { CheckResponse, Rating } from "../types";
import { ratingStyle } from "./rating";

export default function SummaryBar({ summary }: { summary: CheckResponse["summary"] }) {
  return (
    <ul className="grid grid-cols-3 gap-2">
      {(["avoid", "careful", "safe"] as Rating[]).map((r, i) => {
        const { Icon, bg, text } = ratingStyle[r];
        return (
          <motion.li key={r} initial={{ scale: 0.8, opacity: 0 }} animate={{ scale: 1, opacity: 1 }}
            transition={{ delay: i * 0.1, type: "spring" }} className={`rounded-2xl p-3 text-center ${bg} ${text}`}>
            <Icon className="mx-auto size-5" aria-hidden />
            <p className="text-3xl font-extrabold">{summary[r]}</p>
            <p className="text-xs font-bold uppercase tracking-wide">{t.ratings[r]}</p>
          </motion.li>
        );
      })}
    </ul>
  );
}
