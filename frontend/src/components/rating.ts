import { CircleCheck, OctagonX, TriangleAlert } from "lucide-react";
import type { Rating } from "../types";

export const ratingStyle = {
  avoid: { Icon: OctagonX, text: "text-avoid", bg: "bg-avoid-bg", border: "border-l-avoid" },
  careful: { Icon: TriangleAlert, text: "text-careful", bg: "bg-careful-bg", border: "border-l-careful" },
  safe: { Icon: CircleCheck, text: "text-safe", bg: "bg-safe-bg", border: "border-l-safe" },
} as const satisfies Record<Rating, object>;
