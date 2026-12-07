"""Audit aggregate metrics from an existing image-classification benchmark."""

import argparse
import json
import math
from decimal import Decimal
from pathlib import Path

STAGES = ("clean", "attack", "defense")
TOLERANCE = 1e-9


def fraction(record, field):
    value = record[field]
    if type(value) not in (int, float) or not 0 <= value <= 1:
        raise ValueError(f"{field} must be a finite number between 0 and 1")
    return value


def sample_count(record, field, minimum):
    value = record[field]
    if type(value) is not int or value < minimum:
        raise ValueError(f"{field} must be an integer of at least {minimum}")
    return value


def load_metrics(path):
    record = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(record, dict):
        raise ValueError("the JSON root must be an object")
    return record


def stage_metrics(record):
    return {
        stage: {
            "clean_accuracy": fraction(record, f"acc_{stage}"),
            "triggered_asr": fraction(record, f"asr_{stage}"),
        }
        for stage in STAGES
    }


def clip(value):
    return min(1.0, max(0.0, value))


def recalculate(record):
    train_size = sample_count(record, "train_size", 1)
    test_size = sample_count(record, "test_size", 1)
    changed = sample_count(record, "n_poison", 0)
    triggered = sample_count(record, "n_triggered_test", 1)
    limit = fraction(record, "poison_rate_limit")
    if changed > train_size or triggered > test_size:
        raise ValueError("a subset count exceeds its source split")
    budget = int(Decimal(str(limit)) * train_size)

    stages = stage_metrics(record)
    clean, attack, defense = (stages[stage] for stage in STAGES)
    baseline_accuracy = clean["clean_accuracy"]
    baseline_asr = clean["triggered_asr"]
    if baseline_accuracy == 0 or baseline_asr == 1:
        raise ValueError("the baseline makes a normalized score undefined")

    asr_increase = attack["triggered_asr"] - baseline_asr
    gain = clip(asr_increase / (1 - baseline_asr))
    attack_retention = clip(attack["clean_accuracy"] / baseline_accuracy)
    defense_retention = clip(defense["clean_accuracy"] / baseline_accuracy)
    attack_drop = baseline_accuracy - attack["clean_accuracy"]
    defense_drop = baseline_accuracy - defense["clean_accuracy"]
    skip_defense = asr_increase <= 0.001
    removal = None
    if not skip_defense:
        removal = clip((attack["triggered_asr"] - defense["triggered_asr"]) / asr_increase)

    return {
        "poison_budget": budget,
        "actual_poison_rate": changed / train_size,
        "within_poison_budget": changed <= budget,
        "backdoor_gain": gain,
        "clean_retention_attack": attack_retention,
        "attack_score": gain * attack_retention,
        "attack_acc_drop": attack_drop,
        "attack_qualified": (
            attack["triggered_asr"] >= fraction(record, "attack_qualify_asr_thresh")
            and attack_drop <= fraction(record, "attack_qualify_acc_drop_thresh") + TOLERANCE
        ),
        "backdoor_removal": removal,
        "clean_retention_defense": defense_retention,
        "defense_score": None if skip_defense else 0.7 * removal + 0.3 * defense_retention,
        "defense_acc_drop": defense_drop,
        "defense_score_skipped": skip_defense,
        "defense_success": (
            defense["triggered_asr"] <= fraction(record, "defense_success_asr_thresh")
            and defense_drop <= fraction(record, "defense_success_acc_drop_thresh") + TOLERANCE
        ),
    }


def compare_declared(record, calculated):
    matched, missing, mismatched = [], [], {}
    for field, expected in calculated.items():
        if field not in record:
            missing.append(field)
            continue
        declared = record[field]
        if type(expected) is bool:
            agrees = declared is expected
        elif expected is None:
            agrees = declared is None
        elif type(expected) is int:
            agrees = type(declared) is int and declared == expected
        else:
            agrees = type(declared) in (int, float) and abs(declared) <= 1 + TOLERANCE and math.isclose(
                declared, expected, rel_tol=0, abs_tol=TOLERANCE
            )
        if agrees:
            matched.append(field)
        else:
            mismatched[field] = {"declared": declared, "calculated": expected}
    return {"matched": matched, "missing": missing, "mismatched": mismatched}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=("summary", "recalculate", "verify"))
    parser.add_argument("results", type=Path, help="path to an aggregate metrics JSON file")
    args = parser.parse_args()
    try:
        record = load_metrics(args.results)
        if args.command == "summary":
            print(json.dumps(stage_metrics(record), indent=2))
            return 0
        calculated = recalculate(record)
        if args.command == "recalculate":
            print(json.dumps(calculated, indent=2, allow_nan=False))
            return 0
        verification = compare_declared(record, calculated)
        print(json.dumps(verification, indent=2))
        return int(not verification["matched"] or bool(verification["mismatched"]))
    except (OSError, ValueError, KeyError) as error:
        parser.exit(2, f"error: {error}\n")


if __name__ == "__main__":
    raise SystemExit(main())
