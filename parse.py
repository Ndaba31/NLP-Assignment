#!/usr/bin/env python3
"""Parse sentences from stdin using a trained transition parser.

Usage: cat englishfile | python parse.py english.model > englishfile.conll

Reads one sentence per input line, outputs CoNLL (word, tag, head, rel)
with a blank line between sentences.
"""
import os
import sys


def main():
    if len(sys.argv) < 2:
        sys.stderr.write("Usage: python parse.py MODEL_PATH\n")
        sys.exit(2)

    model_path = sys.argv[1]

    # Ensure we can import the project's modules in `code/`
    here = os.path.dirname(os.path.realpath(__file__))
    code_dir = os.path.join(here, "code")
    if code_dir not in sys.path:
        sys.path.insert(0, code_dir)

    try:
        from code.providedcode.transitionparser import TransitionParser
        from code import transition as transition_module
        from code import featureextractor as featureextractor_module
        from code.providedcode.dependencygraph import DependencyGraph
    except Exception as e:
        sys.stderr.write("Failed importing parser components: {}\n".format(e))
        raise

    # Load parser bundle
    parser = TransitionParser.load(model_path, transition_module.Transition, featureextractor_module.FeatureExtractor)

    # Read sentences from stdin (one sentence per non-empty line)
    sentences = [line.strip() for line in sys.stdin if line.strip()]

    # If NLTK resources needed, attempt to import and download quietly
    try:
        import nltk  # noqa: F401
    except Exception:
        pass

    depgraphs = [DependencyGraph.from_sentence(s) for s in sentences]
    results = parser.parse(depgraphs)

    # Use a simple loop to write to stdout to ensure correct CoNLL formatting
    for dg in results:
        # Crucial: Must use 10 for the CoNLL-X format 
        conll_output = dg.to_conll(10) 
        sys.stdout.write(conll_output)
        # Ensure there is exactly one blank line between sentences
        sys.stdout.write('\n')


if __name__ == "__main__":
    main()
