"""BE — đo thêm: như run_bonus.py som nhưng thay evidence_hint null (prompt gốc thành "None") bằng EVIDENCE_HINTS.

Chạy từ thư mục gốc repo, SAU `python src/run_bonus.py som`:  python bonus/som_hint_ablation.py
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))
from client import VLMClient  # noqa: E402
from lab25 import bonus as B  # noqa: E402
from lab25.constants import EVIDENCE_HINTS  # noqa: E402
from lab25.geometry import iou  # noqa: E402
from lab25.io_utils import gold_by_split  # noqa: E402
from lab25.parsing import extract_fields  # noqa: E402

out = ROOT / "outputs" / "bonus"
c = VLMClient(out / "bonus_traces.jsonl")
rows = []
for g in sorted(gold_by_split(ROOT / "submission", "main"), key=lambda r: r["image_id"]):
    r = c.chat("You are a careful visual evidence locator.",
               B.SOM_PROMPT.format(rows=4, cols=4, n=16, claim=g["claim_text"], category=g["category"],
                                   evidence_hint=EVIDENCE_HINTS[g["category"]]),
               image_path=out / "som" / f"{g['image_id']}_som.png", stage="bonus_som_hint",
               image_id=g["image_id"], max_tokens=64)
    ids = extract_fields(r["text"]).get("evidence_ids")
    box = B.som_ids_to_box(ids)
    rows.append({"image_id": g["image_id"], "evidence_ids": ids, "som_box": box,
                 "iou_som": round(iou(box, g["gold_box_norm1000"]), 4) if box else 0.0,
                 "iou_oracle_grid": B.som_oracle_iou(g["gold_box_norm1000"]), "trace_id": r["trace_id"]})
    print(rows[-1])
(out / "som_hint.json").write_text(json.dumps({"grid": "4x4", "rows": rows}, indent=2, ensure_ascii=False), encoding="utf-8")
