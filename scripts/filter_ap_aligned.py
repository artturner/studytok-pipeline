"""
AP Precalculus Alignment Filter
Stage A: Classify all trig questions against the official AP Precalculus Unit 3 CED taxonomy.
Stage B: Split into keep / review / remove and rebuild questions_mobile.json.

Usage:
    python scripts/filter_ap_aligned.py

Outputs (in data/trig_stage4_output/):
    questions_ap_classified.jsonl  — all 547 with alignment annotations
    questions_ap_keep.jsonl        — ap_aligned == "yes"
    questions_ap_review.jsonl      — ap_aligned == "uncertain"
    questions_ap_remove.jsonl      — ap_aligned == "no"
    questions_mobile_ap.json       — rebuilt mobile JSON (keep only)
"""

import json
import os
import sys
import time
from collections import defaultdict
from datetime import datetime
from pathlib import Path

import anthropic
from dotenv import dotenv_values

# ── Paths ──────────────────────────────────────────────────────────────────
ROOT = Path(__file__).parent.parent
INPUT_JSONL      = ROOT / "data/trig_stage4_output/questions_all.jsonl"
CLASSIFIED_JSONL = ROOT / "data/trig_stage4_output/questions_ap_classified.jsonl"
KEEP_JSONL       = ROOT / "data/trig_stage4_output/questions_ap_keep.jsonl"
REVIEW_JSONL     = ROOT / "data/trig_stage4_output/questions_ap_review.jsonl"
REMOVE_JSONL     = ROOT / "data/trig_stage4_output/questions_ap_remove.jsonl"
MOBILE_JSON_OUT  = ROOT / "data/trig_stage4_output/questions_mobile_ap.json"
APP_PUBLIC       = ROOT / "studytok-trig-app/public/questions_mobile.json"

BATCH_SIZE = 10   # questions per API call
MODEL      = "claude-sonnet-4-6"

# ── AP Precalculus Unit 3 Taxonomy (source: CED Fall 2023) ─────────────────
AP_TAXONOMY = """
AP PRECALCULUS — UNIT 3: TRIGONOMETRIC AND POLAR FUNCTIONS
Official Topics and Essential Knowledge (CED Fall 2023)

3.1 Periodic Phenomena
  - Identifying periodic relationships (output repeats over equal-length intervals)
  - Period definition: f(x+k) = f(x); graph from single cycle
  - Periodic characteristics (intervals of increase/decrease, concavity, rate of change) repeat every period

3.2 Sine, Cosine, and Tangent
  - Standard position angles and terminal ray; radian measure = arc length / radius
  - sin(θ) = y-coordinate on unit circle; cos(θ) = x-coordinate
  - tan(θ) = sin(θ)/cos(θ) = slope of terminal ray

3.3 Sine and Cosine Function Values
  - Coordinates of points on a circle of radius r: (r·cosθ, r·sinθ)
  - Exact trig values at multiples of π/4 and π/6 (30-60-90 and 45-45-90 triangles)

3.4 Sine and Cosine Function Graphs
  - f(θ) = sinθ gives y-coordinate; f(θ) = cosθ gives x-coordinate (unit circle context)
  - Domain: all real numbers; range: [-1, 1]; oscillating behavior

3.5 Sinusoidal Functions
  - Sinusoidal = additive and multiplicative transformations of sin(θ)
  - Period 2π, frequency 1/(2π); amplitude = half(max − min); midline = avg(max, min)
  - Sine is an odd function; cosine is an even function

3.6 Sinusoidal Function Transformations
  - f(θ) = a·sin(b(θ+c)) + d: amplitude |a|, period 2π/|b|, phase shift −c, midline d
  - Vertical/horizontal translations and dilations of sine and cosine

3.7 Sinusoidal Function Context and Data Modeling
  - Constructing sinusoidal models from real-world periodic context or data
  - Using max/min output values to estimate period, amplitude, vertical shift, phase shift
  - Sinusoidal regression with technology; predicting values from sinusoidal model

3.8 The Tangent Function
  - tan(θ) = sin(θ)/cos(θ); period π; vertical asymptotes at θ = π/2 + kπ
  - Key characteristics: always increasing between consecutive asymptotes; graph concavity
  - Transformations: f(θ) = a·tan(b(θ+c)) + d

3.9 Inverse Trigonometric Functions
  - arcsin, arccos, arctan (also written sin⁻¹, cos⁻¹, tan⁻¹)
  - Restricted domains: arcsin → [−π/2, π/2]; arccos → [0, π]; arctan → (−π/2, π/2)
  - Output is an angle measure; input is in the range of the corresponding trig function

3.10 Trigonometric Equations and Inequalities
  - Solving equations/inequalities involving trig functions using inverse trig
  - Periodic functions produce infinitely many solutions; domain restrictions limit them
  - Contextual scenarios imply domain restrictions

3.11 The Secant, Cosecant, and Cotangent Functions
  - sec(θ) = 1/cos(θ); csc(θ) = 1/sin(θ); cot(θ) = cos(θ)/sin(θ)
  - Range of sec and csc: (−∞, −1] ∪ [1, ∞); asymptotic behavior; graph characteristics

3.12 Equivalent Representations of Trigonometric Functions (Identities)
  - Pythagorean identity: sin²θ + cos²θ = 1; derived forms: tan²θ = sec²θ − 1
  - Sum identities: sin(α+β) = sinα·cosβ + cosα·sinβ; cos(α+β) = cosα·cosβ − sinα·sinβ
  - Difference and double-angle identities (derived from sum identities)
  - Verifying trig identities; using equivalent forms to solve equations

3.13 Trigonometry and Polar Coordinates
  - Polar coordinate system: ordered pairs (r, θ); same point representable multiple ways
  - Converting rectangular ↔ polar: x = r·cosθ, y = r·sinθ; r = √(x²+y²), θ = arctan(y/x)
  - Complex numbers in polar form: a+bi expressed as r·cosθ + i·r·sinθ

3.14 Polar Function Graphs
  - r = f(θ): input = angle measure, output = radius (distance from origin)
  - Graphing polar functions; domain restriction by selecting angle/radius endpoints

3.15 Rates of Change in Polar Functions
  - Average rate of change of r with respect to θ over an interval
  - Increasing/decreasing r behavior; relative extrema (closest/farthest from origin)

────────────────────────────────────────────────────────────────────────────
EXPLICITLY NOT IN AP PRECALCULUS UNIT 3 (these are prerequisites or out of scope):
  - Law of Sines
  - Law of Cosines
  - Solving triangles given SAS, SSS, AAS, ASA
  - Right triangle trigonometry (SOH-CAH-TOA applied to right triangles) — PREREQUISITE only
  - Half-angle formulas
  - Product-to-sum / sum-to-product formulas
  - Heron's formula; area of triangle = ½·a·b·sin(C)
  - De Moivre's Theorem
  - Vectors (covered in Unit 4, not Unit 3)
  - Matrices (Unit 4)
────────────────────────────────────────────────────────────────────────────
"""

SYSTEM_PROMPT = """You are an AP Precalculus curriculum alignment expert.
Your job is to classify quiz questions as aligned or not aligned with the official
AP Precalculus Unit 3 (Trigonometric and Polar Functions) course framework.

Be precise: a question is aligned only if it directly tests a skill or essential
knowledge statement from Unit 3. If a question tests only prerequisite knowledge
(e.g., right triangle SOH-CAH-TOA, Law of Sines, Law of Cosines) that is NOT
listed as a Unit 3 topic, it is NOT aligned.

Return ONLY valid JSON, no other text."""


def load_api_key() -> str:
    secrets = dotenv_values(ROOT / "config/secrets.env")
    key = secrets.get("ANTHROPIC_API_KEY") or os.environ.get("ANTHROPIC_API_KEY")
    if not key:
        sys.exit("ERROR: ANTHROPIC_API_KEY not found in config/secrets.env or environment.")
    return key


def load_questions() -> list[dict]:
    questions = []
    with open(INPUT_JSONL, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                questions.append(json.loads(line))
    print(f"Loaded {len(questions)} questions from {INPUT_JSONL}")
    return questions


def load_already_classified() -> dict[str, dict]:
    """Return dict of id -> classification for any already-processed questions."""
    if not CLASSIFIED_JSONL.exists():
        return {}
    classified = {}
    with open(CLASSIFIED_JSONL, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                record = json.loads(line)
                classified[q_id(record)] = record
    print(f"Resuming: {len(classified)} questions already classified.")
    return classified


def q_id(q: dict) -> str:
    """Return the question's id regardless of field name."""
    return q.get("id") or q.get("question_id", "")


def classify_batch(client: anthropic.Anthropic, batch: list[dict]) -> list[dict]:
    """
    Send a batch of questions to Claude for AP alignment classification.
    Returns list of classification dicts (one per question, same order).
    """
    questions_text = ""
    for i, q in enumerate(batch):
        qtype = q.get("type") or q.get("question_type", "")
        questions_text += f"\nQUESTION {i+1} (id: {q_id(q)}):\n"
        if qtype == "multiple_choice":
            questions_text += f"Question: {q.get('question') or q.get('question_text', '')}\n"
            options = q.get("options", {})
            for letter, text in options.items():
                questions_text += f"  {letter}. {text}\n"
            questions_text += f"Correct: {q.get('correct_answer', '')}\n"
        else:
            questions_text += f"Cloze: {q.get('cloze_text', '')}\n"
            questions_text += f"Answer: {q.get('answer', '')}\n"
        questions_text += f"Topic label: {q.get('topic', '')}\n"
        questions_text += f"Section: {q.get('section') or q.get('section_name', '')}\n"

    prompt = f"""AP PRECALCULUS UNIT 3 OFFICIAL TAXONOMY:
{AP_TAXONOMY}

Classify each of the following {len(batch)} questions. For each question, determine:
1. Is it aligned with the official AP Precalculus Unit 3 topics above?
2. What is your confidence?
3. Which specific AP topic does it match (or null if not aligned)?
4. One-sentence reason.

QUESTIONS TO CLASSIFY:
{questions_text}

Return a JSON array with exactly {len(batch)} objects, one per question, in order:
[
  {{
    "id": "<question id>",
    "ap_aligned": "yes" | "no" | "uncertain",
    "confidence": "high" | "medium" | "low",
    "matching_topic": "<e.g. 3.5 - Sinusoidal Functions>" or null,
    "reason": "<one sentence>"
  }},
  ...
]

IMPORTANT: Return ONLY the JSON array. No other text."""

    response = client.messages.create(
        model=MODEL,
        max_tokens=2048,
        temperature=0,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": prompt}]
    )

    raw = response.content[0].text.strip()

    # Extract JSON array
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        # Try to extract from markdown
        if "```json" in raw:
            start = raw.find("```json") + 7
            end = raw.find("```", start)
            raw = raw[start:end].strip()
        elif "```" in raw:
            start = raw.find("```") + 3
            end = raw.find("```", start)
            raw = raw[start:end].strip()
        else:
            start = raw.find("[")
            end = raw.rfind("]") + 1
            raw = raw[start:end]
        return json.loads(raw)


def write_classified_record(record: dict, f_out):
    f_out.write(json.dumps(record, ensure_ascii=False) + "\n")
    f_out.flush()


def to_mobile_format(q: dict) -> dict:
    """Convert internal JSONL format → mobile app format."""
    mobile = {
        "id":           q.get("id") or q.get("question_id", ""),
        "type":         q.get("type") or q.get("question_type", ""),
        "difficulty":   q.get("difficulty", ""),
        "topic":        q.get("topic", ""),
        "section":      q.get("section") or q.get("section_name", ""),
        "lesson":       q.get("lesson") or q.get("lesson_name", ""),
    }
    qtype = mobile["type"]
    if qtype == "multiple_choice":
        mobile["question"]       = q.get("question") or q.get("question_text", "")
        mobile["options"]        = q.get("options", {})
        mobile["correct_answer"] = q.get("correct_answer", "")
        mobile["explanation"]    = q.get("explanation", "")
    else:
        mobile["cloze_text"] = q.get("cloze_text", "")
        mobile["answer"]     = q.get("answer", "")
    return mobile


def build_mobile_json(questions: list[dict], output_path: Path):
    """Rebuild questions_mobile.json from a flat list of question dicts."""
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
    print(f"  Wrote {len(questions)} questions to {output_path}")


def main():
    print("=" * 60)
    print("AP Precalculus Alignment Filter")
    print("=" * 60)

    client = anthropic.Anthropic(api_key=load_api_key())
    all_questions = load_questions()
    already_done = load_already_classified()

    # Filter to only unprocessed questions
    to_process = [q for q in all_questions if q_id(q) not in already_done]
    print(f"Questions to classify: {len(to_process)}")

    # ── Stage A: Classify ──────────────────────────────────────────────────
    with open(CLASSIFIED_JSONL, "a", encoding="utf-8") as f_out:
        batches = [to_process[i:i+BATCH_SIZE] for i in range(0, len(to_process), BATCH_SIZE)]
        total_batches = len(batches)

        for batch_num, batch in enumerate(batches, 1):
            print(f"  Batch {batch_num}/{total_batches} ({len(batch)} questions)...", end=" ", flush=True)
            try:
                results = classify_batch(client, batch)

                # Match results back to questions by position
                for q, result in zip(batch, results):
                    record = {**q, **result}
                    record["id"] = q_id(q)  # ensure original id preserved
                    already_done[q_id(q)] = record
                    write_classified_record(record, f_out)

                print(f"done ({results[0].get('ap_aligned','?')} ... {results[-1].get('ap_aligned','?')})")

                # Brief pause to respect rate limits
                if batch_num < total_batches:
                    time.sleep(1.2)

            except Exception as e:
                print(f"ERROR: {e}")
                print("  Saving progress and skipping batch. Re-run to resume.")
                continue

    print(f"\nClassification complete. Total classified: {len(already_done)}")

    # ── Stage B: Split and report ──────────────────────────────────────────
    keep, review, remove = [], [], []

    for qid in [q_id(q) for q in all_questions]:
        record = already_done.get(qid)
        if record is None:
            print(f"WARNING: {q_id} not classified — skipping")
            continue
        alignment = record.get("ap_aligned", "uncertain")
        if alignment == "yes":
            keep.append(record)
        elif alignment == "uncertain":
            review.append(record)
        else:
            remove.append(record)

    def write_jsonl(records, path):
        with open(path, "w", encoding="utf-8") as f:
            for r in records:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        print(f"  {path.name}: {len(records)} questions")

    print("\nSplitting results:")
    write_jsonl(keep,   KEEP_JSONL)
    write_jsonl(review, REVIEW_JSONL)
    write_jsonl(remove, REMOVE_JSONL)

    total = len(keep) + len(review) + len(remove)
    print(f"\nSummary:")
    print(f"  Keep    (yes):       {len(keep):3d}  ({100*len(keep)/total:.0f}%)")
    print(f"  Review  (uncertain): {len(review):3d}  ({100*len(review)/total:.0f}%)")
    print(f"  Remove  (no):        {len(remove):3d}  ({100*len(remove)/total:.0f}%)")

    # ── Stage C: Rebuild mobile JSON ───────────────────────────────────────
    print(f"\nRebuilding questions_mobile.json from {len(keep)} kept questions...")
    build_mobile_json(keep, MOBILE_JSON_OUT)

    # Copy to app
    import shutil
    shutil.copy2(MOBILE_JSON_OUT, APP_PUBLIC)
    print(f"  Copied → {APP_PUBLIC}")

    print("\nDone. Next steps:")
    print(f"  1. Review {REVIEW_JSONL.name} manually")
    print(f"  2. Move any 'review' questions you want to keep into the keep file")
    print(f"  3. Run: python scripts/rebuild_mobile_from_keep.py  (if you add review questions)")
    print(f"  4. Deploy the updated app")


if __name__ == "__main__":
    main()
