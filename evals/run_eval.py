import json
import time
from pathlib import Path
import httpx

API_URL = "http://127.0.0.1:8000/extract"
DATASET_PATH = Path(__file__).parent / "golden_dataset.json"
FIELDS = ["merchant", "amount", "currency", "date", "category"]

def check_field(field: str, expected, actual) -> bool:
    if field == "amount":
        return actual is not None and abs(float(expected) - float(actual)) < 0.01
    if field == "merchant":
        exp_norm = str(expected).strip().lower()
        act_norm = str(actual or "").strip().lower()
        return exp_norm == act_norm or exp_norm in act_norm or act_norm in exp_norm
    return expected == actual

def run_eval():
    cases = json.loads(DATASET_PATH.read_text(encoding="utf-8"))
    field_hits = {f: 0 for f in FIELDS}
    passed_cases = 0
    total_latency = 0.0

    # Reuse one HTTP client with a 60s timeout (CPU inference can take 10-20s on cold start)
    with httpx.Client(timeout=60.0) as client:
        for case in cases:
            start = time.perf_counter()
            resp = client.post(API_URL, json={"text": case["input"]})
            elapsed = time.perf_counter() - start
            total_latency += elapsed

            if resp.status_code != 200:
                print(f"[FAIL] {case['id']} ({case['tag']}) -> HTTP {resp.status_code}: {resp.text}")
                continue

            actual = resp.json()
            expected = case["expected"]
            mismatches = []

            for field in FIELDS:
                if check_field(field, expected[field], actual.get(field)):
                    field_hits[field] += 1
                else:
                    mismatches.append(f"  - {field}: expected={expected[field]!r}, got={actual.get(field)!r}")

            if not mismatches:
                passed_cases += 1
                print(f"[PASS] {case['id']} ({case['tag']}) [{elapsed:.2f}s]")
            else:
                print(f"[FAIL] {case['id']} ({case['tag']}) [{elapsed:.2f}s]")
                for line in mismatches:
                    print(line)

    total = len(cases)
    print("\n" + "=" * 50)
    print(f"BASELINE SCORE: {passed_cases}/{total} cases fully passed ({passed_cases / total * 100:.1f}%)")
    print(f"AVG LATENCY:    {total_latency / total:.2f}s per request")
    print("-" * 50)
    for field in FIELDS:
        pct = field_hits[field] / total * 100
        print(f"  {field:<10}: {field_hits[field]}/{total} ({pct:.1f}%)")
    print("=" * 50)

if __name__ == "__main__":
    run_eval()