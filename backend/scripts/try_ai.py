"""Try analyze_food + safety net without running the server.

    python scripts/try_ai.py --allergens peanut,milk --text "rice, peanut butter"
    python scripts/try_ai.py --allergens milk --photo scripts/fixtures/biscuit_label.jpg
"""

import argparse
import asyncio
import mimetypes
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.schemas import TermRule  # noqa: E402
from app.seed_data import ALLERGENS, TERMS  # noqa: E402
from app.services.gemini import AIServiceError, analyze_food  # noqa: E402
from app.services.safety_net import apply_safety_net  # noqa: E402


def main() -> int:
    labels = {a["key"]: a["label"] for a in ALLERGENS}
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--allergens", default="", help=f"comma-separated: {', '.join(labels)}")
    parser.add_argument("--custom", default=None, help="other dietary need")
    parser.add_argument("--text", default=None, help="typed ingredients")
    parser.add_argument("--photo", action="append", default=[], help="image path (repeatable)")
    args = parser.parse_args()

    keys = [k.strip() for k in args.allergens.split(",") if k.strip()]
    unknown = [k for k in keys if k not in labels]
    if unknown:
        parser.error(f"unknown allergen keys: {', '.join(unknown)}")
    if not args.text and not args.photo:
        parser.error("give --text and/or --photo")
    photos = [
        (Path(p).read_bytes(), mimetypes.guess_type(p)[0] or "image/jpeg") for p in args.photo
    ]

    try:
        result = asyncio.run(
            analyze_food([labels[k] for k in keys], args.custom, args.text, photos)
        )
    except AIServiceError as e:
        print(f"{e.code}: {e.message}", file=sys.stderr)
        return 1

    result, overrides = apply_safety_net(result, keys, [TermRule(**t) for t in TERMS])
    sys.stdout.reconfigure(encoding="utf-8")
    print(result.model_dump_json(indent=2))
    print(f"safety net overrides: {overrides}", file=sys.stderr)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
