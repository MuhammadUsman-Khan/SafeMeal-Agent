import mock from "../../../shared/mock_check_response.json";
import type { Allergen, CheckResponse, Stats } from "../types";

const TIMEOUT_MS = 75_000; // backend allows two 30 s AI attempts

export class ApiError extends Error {}

async function request<T>(url: string, init?: RequestInit, timeout = TIMEOUT_MS): Promise<T> {
  let res: Response;
  try {
    res = await fetch(url, { ...init, signal: AbortSignal.timeout(timeout) });
  } catch {
    throw new ApiError("We couldn't reach SafeMeal. Check your internet and try again.");
  }
  const body = await res.json().catch(() => null);
  if (!res.ok || body === null) {
    throw new ApiError(body?.error?.message ?? "Something went wrong. Please try again.");
  }
  return body as T;
}

export interface CheckInput {
  allergens: string[];
  customNeeds: string;
  ingredients: string;
  photos: Blob[];
}

export function checkFood(input: CheckInput): Promise<CheckResponse> {
  const form = new FormData();
  input.allergens.forEach((a) => form.append("allergens", a));
  if (input.customNeeds.trim()) form.append("custom_needs", input.customNeeds.trim());
  if (input.ingredients.trim()) form.append("ingredients", input.ingredients.trim());
  input.photos.forEach((p, i) => form.append("photos", p, `photo${i + 1}.jpg`));
  return request<CheckResponse>("/api/check", { method: "POST", body: form });
}

/** Sample result. Falls back to the bundled copy so the demo works with no network. */
export async function getDemo(): Promise<CheckResponse> {
  try {
    return await request<CheckResponse>("/api/demo", undefined, 5000);
  } catch {
    return mock as CheckResponse;
  }
}

export const getAllergens = () => request<Allergen[]>("/api/allergens", undefined, 8000);
export const getStats = () => request<Stats>("/api/stats", undefined, 8000);
