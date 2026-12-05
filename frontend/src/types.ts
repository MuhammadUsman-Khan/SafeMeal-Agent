// Mirrors backend/app/schemas.py
export type Rating = "avoid" | "careful" | "safe";

export interface Item {
  name: string;
  rating: Rating;
  reason: string;
  explanation: string;
  matched_allergens: string[];
  source: "typed" | "photo";
  safety_net_override: boolean;
}

export interface PhotoReadout {
  photo_index: number;
  readable: boolean;
  detected_text: string;
}

export interface Recipe {
  title: string;
  uses: string[];
  time_minutes: number;
  steps: string[];
}

export interface CheckResponse {
  summary: Record<Rating, number>;
  items: Item[];
  photo_readouts: PhotoReadout[];
  needs_typed_input: boolean;
  needs_typed_input_message: string | null;
  recipes: Recipe[];
  general_note: string;
  latency_ms: number;
}

export interface Allergen {
  key: string;
  label: string;
  icon: string;
  sort_order: number;
}

export interface Stats {
  total_checks: number;
  items_checked: number;
  avoid_flagged: number;
  safety_net_overrides: number;
  top_allergens: { key: string; label: string; count: number }[];
}
