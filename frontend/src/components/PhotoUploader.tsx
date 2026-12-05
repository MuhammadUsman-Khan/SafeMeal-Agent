import { Camera, X } from "lucide-react";
import { useState } from "react";
import { compressImage } from "../lib/compressImage";
import { t } from "../strings";

export interface Photo { id: string; blob: Blob; url: string }
export const MAX_PHOTOS = 3;

interface Props {
  photos: Photo[];
  onAdd: (photos: Photo[]) => void;
  onRemove: (id: string) => void;
}

export default function PhotoUploader({ photos, onAdd, onRemove }: Props) {
  const [failed, setFailed] = useState(false);

  async function pick(files: FileList) {
    setFailed(false);
    const added: Photo[] = [];
    for (const file of Array.from(files).slice(0, MAX_PHOTOS - photos.length)) {
      try {
        const blob = await compressImage(file);
        added.push({ id: crypto.randomUUID?.() ?? `${Date.now()}-${Math.random()}`, blob, url: URL.createObjectURL(blob) });
      } catch {
        setFailed(true);
      }
    }
    onAdd(added);
  }

  return (
    <div className="mt-3">
      {photos.length < MAX_PHOTOS && (
        <label className="flex min-h-24 cursor-pointer flex-col items-center justify-center rounded-2xl border-2 border-dashed border-brand/40 bg-safe-bg p-4 text-center focus-within:outline-3 focus-within:outline-accent">
          <Camera className="size-7 text-brand" aria-hidden />
          <span className="mt-1 font-semibold text-brand">{t.photoTitle}</span>
          <span className="text-sm text-muted">{t.photoHint}</span>
          <input type="file" accept="image/*" multiple className="sr-only"
            onChange={(e) => { if (e.target.files) void pick(e.target.files); e.target.value = ""; }} />
        </label>
      )}
      {failed && <p role="alert" className="mt-2 text-sm font-medium text-avoid">{t.photoError}</p>}
      {photos.length > 0 && (
        <ul className="mt-3 grid grid-cols-3 gap-2">
          {photos.map((p, i) => (
            <li key={p.id} className="relative">
              <img src={p.url} alt={`Photo ${i + 1}`} className="aspect-square w-full rounded-xl object-cover" />
              <button type="button" onClick={() => onRemove(p.id)} aria-label={`Remove photo ${i + 1}`}
                className="absolute right-0 top-0 grid size-11 place-items-center">
                <span className="grid size-7 place-items-center rounded-full bg-black/70 text-white"><X className="size-4" aria-hidden /></span>
              </button>
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
