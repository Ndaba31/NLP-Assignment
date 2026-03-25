#!/usr/bin/env python3
"""Evaluate trained models and write LAS/UAS to results.md.

Currently evaluates the Danish model and appends results to results.md.
"""
import os
import sys
from datetime import datetime


def ensure_code_on_path():
    here = os.path.dirname(os.path.realpath(__file__))
    code_dir = os.path.join(here, "code")
    if code_dir not in sys.path:
        sys.path.insert(0, code_dir)


def evaluate_danish():
    ensure_code_on_path()

    try:
        from code.providedcode import dataset
        from code.providedcode.evaluate import DependencyEvaluator
        from code.providedcode.transitionparser import TransitionParser
        from code.transition import Transition
        from code.featureextractor import FeatureExtractor
    except Exception as e:
        print(f"Import error: {e}", file=sys.stderr)
        raise

    # Load gold test graphs
    gold = dataset.get_danish_test_corpus().parsed_sents()
    if not gold:
        print("No Danish test data found.", file=sys.stderr)
        return None

    model_path = os.path.join("code", "danish.model")
    if not os.path.exists(model_path):
        print(f"Model not found: {model_path}", file=sys.stderr)
        return None

    # Load parser
    tp = TransitionParser.load(model_path, Transition, FeatureExtractor)

    # Parse the gold graphs (we clear heads/labels inside parse())
    parsed = tp.parse(gold)

    # Evaluate: DependencyEvaluator expects (parsed_sents, gold_sents)
    ev = DependencyEvaluator(parsed, gold)
    las, uas = ev.eval()
    return las, uas


def evaluate_swedish():
    ensure_code_on_path()

    try:
        from code.providedcode import dataset
        from code.providedcode.evaluate import DependencyEvaluator
        from code.providedcode.transitionparser import TransitionParser
        from code.transition import Transition
        from code.featureextractor import FeatureExtractor
    except Exception as e:
        print(f"Import error: {e}", file=sys.stderr)
        raise

    # Load gold test graphs
    gold = dataset.get_swedish_test_corpus().parsed_sents()
    if not gold:
        print("No Swedish test data found.", file=sys.stderr)
        return None

    model_path = os.path.join("code", "swedish.model")
    if not os.path.exists(model_path):
        print(f"Model not found: {model_path}", file=sys.stderr)
        return None

    # Load parser
    tp = TransitionParser.load(model_path, Transition, FeatureExtractor)

    # Parse the gold graphs (we clear heads/labels inside parse())
    parsed = tp.parse(gold)

    # Evaluate: DependencyEvaluator expects (parsed_sents, gold_sents)
    ev = DependencyEvaluator(parsed, gold)
    las, uas = ev.eval()
    return las, uas


def append_results(language, las, uas, out_path="results.md"):
    now = datetime.utcnow().isoformat() + "Z"
    header = f"## {language.capitalize()} model results\n\n"
    content = f"- **Date (UTC)**: {now}\n- **LAS**: {las:.6f}\n- **UAS**: {uas:.6f}\n\n"

    # Ensure file exists and has a top-level header
    if not os.path.exists(out_path):
        with open(out_path, "w", encoding="utf-8") as f:
            f.write("# Model evaluation results\n\n")

    with open(out_path, "a", encoding="utf-8") as f:
        f.write(header)
        f.write(content)


def main():
    # CLI: optional language arg: danish|swedish|english|all
    lang = "danish"
    if len(sys.argv) >= 2:
        lang = sys.argv[1].lower()

    def eval_and_record(name):
        if name == "danish":
            res = evaluate_danish()
        elif name == "swedish":
            res = evaluate_swedish()
        elif name == "english":
            res = evaluate_english()
        else:
            print(f"Unknown language: {name}", file=sys.stderr)
            return

        if res is None:
            print(f"{name.capitalize()} evaluation skipped due to earlier errors.")
            return

        las, uas = res
        append_results(name, las, uas)
        print(f"{name.capitalize()} evaluation complete. LAS={las:.6f}, UAS={uas:.6f}")

    if lang in ("all", "--all"):
        for l in ("english", "danish", "swedish"):
            eval_and_record(l)
    else:
        # single language
        # ensure english function exists if requested
        if lang == "english":
            eval_and_record("english")
        elif lang == "danish":
            eval_and_record("danish")
        elif lang == "swedish":
            eval_and_record("swedish")
        else:
            print("Unknown language. Use 'english', 'danish', 'swedish', or 'all'.", file=sys.stderr)
            sys.exit(2)


def evaluate_english():
    ensure_code_on_path()

    try:
        from code.providedcode import dataset
        from code.providedcode.evaluate import DependencyEvaluator
        from code.providedcode.transitionparser import TransitionParser
        from code.transition import Transition
        from code.featureextractor import FeatureExtractor
    except Exception as e:
        print(f"Import error: {e}", file=sys.stderr)
        raise

    gold = dataset.get_english_test_corpus().parsed_sents()
    if not gold:
        print("No English test data found.", file=sys.stderr)
        return None

    model_path = os.path.join("code", "english.model")
    if not os.path.exists(model_path):
        print(f"Model not found: {model_path}", file=sys.stderr)
        return None

    tp = TransitionParser.load(model_path, Transition, FeatureExtractor)
    parsed = tp.parse(gold)
    ev = DependencyEvaluator(parsed, gold)
    las, uas = ev.eval()
    return las, uas


if __name__ == "__main__":
    main()
