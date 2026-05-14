"""
Rebuild questions_mobile.json from keep + manually-promoted review questions.
Run this after editing questions_ap_review.jsonl to move questions you want to keep.

Usage:
    python scripts/rebuild_mobile_from_keep.py [--include-review]

Flags:
    --include-review   Also include all uncertain/review questions (default: keep only)
"""

import json
import shutil
import sys
from collections import defaultdict
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).parent.parent
KEEP_JSONL      = ROOT / "data/trig_stage4_output/questions_ap_keep.jsonl"
REVIEW_JSONL    = ROOT / "data/trig_stage4_output/questions_ap_review.jsonl"
MOBILE_JSON_OUT = ROOT / "data/trig_stage4_output/questions_mobile_ap.json"
APP_PUBLIC      = ROOT / "studytok-trig-app/public/questions_mobile.json"


def load_jsonl(path: Path) -> list[dict]:
    if not path.exists():
        return []
    records = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                records.append(json.loads(line))
    return records


def to_mobile_format(q: dict) -> dict:
    """Convert internal JSONL format -> mobile app format."""
    mobile = {
        "id":         q.get("id") or q.get("question_id", ""),
        "type":       q.get("type") or q.get("question_type", ""),
        "difficulty": q.get("difficulty", ""),
        "topic":      q.get("topic", ""),
        "section":    q.get("section") or q.get("section_name", "Unknown"),
        "lesson":     q.get("lesson") or q.get("lesson_name", ""),
    }
    if mobile["type"] == "multiple_choice":
        mobile["question"]       = q.get("question") or q.get("question_text", "")
        mobile["options"]        = q.get("options", {})
        mobile["correct_answer"] = q.get("correct_answer", "")
        mobile["explanation"]    = q.get("explanation", "")
    else:
        mobile["cloze_text"] = q.get("cloze_text", "")
        mobile["answer"]     = q.get("answer", "")
    return mobile


def build_mobile_json(questions: list[dict], output_path: Path):
    mobile_questions = [to_mobile_format(q) for q in questions]
    sections = defaultdict(list)
    for q in mobile_questions:
        sections[q.get("section", "Unknown")].append(q)

    groups = []
    for section_name in sorted(sections.keys()):
        qs = sections[section_name]
        groups.append({
            "group_name": section_name,
            "question_count": len(qs),
            "questions": qs
        })

    type_counts = defaultdict(int)
    diff_counts = defaultdict(int)
    section_names = set()
    for q in mobile_questions:
        type_counts[q.get("type", "unknown")] += 1
        diff_counts[q.get("difficulty", "unknown")] += 1
        section_names.add(q.get("section", "Unknown"))

    export = {
        "version": "1.0",
        "generated_at": datetime.now().isoformat(),
        "total_questions": len(questions),
        "group_by": "section",
        "groups": groups,
        "metadata": {
            "question_types": dict(type_counts),
            "difficulty_distribution": dict(diff_counts),
            "sections": sorted(section_names)
        }
    }

    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(export, f, indent=2, ensure_ascii=False)


def main():
    include_review = "--include-review" in sys.argv

    keep = load_jsonl(KEEP_JSONL)
    print(f"Keep:   {len(keep)} questions")

    combined = keep[:]
    if include_review:
        review = load_jsonl(REVIEW_JSONL)
        combined.extend(review)
        print(f"Review: {len(review)} questions (included)")
    else:
        review = load_jsonl(REVIEW_JSONL)
        print(f"Review: {len(review)} questions (excluded — use --include-review to add)")

    print(f"Total:  {len(combined)} questions")

    build_mobile_json(combined, MOBILE_JSON_OUT)
    print(f"Wrote: {MOBILE_JSON_OUT}")

    shutil.copy2(MOBILE_JSON_OUT, APP_PUBLIC)
    print(f"Copied to: {APP_PUBLIC}")


if __name__ == "__main__":
    main()
