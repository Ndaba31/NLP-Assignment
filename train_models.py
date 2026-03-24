"""Train and save models for English, Danish, and Swedish.

Each model is trained on a random sample of exactly 200 sentences from
the corresponding training corpus and saved into the `code/` directory
as `english.model`, `danish.model`, and `swedish.model`.
"""
import os
import sys
import random


def ensure_code_on_path():
    here = os.path.dirname(os.path.realpath(__file__))
    code_dir = os.path.join(here, "code")
    if code_dir not in sys.path:
        sys.path.insert(0, code_dir)


def train_and_save(name, corpus_getter, out_filename, seed=1234):
    print(f"Training {name} model (200 sentences)...")
    data = corpus_getter().parsed_sents()
    if len(data) < 200:
        raise RuntimeError(f"Corpus for {name} has fewer than 200 sentences ({len(data)})")

    random.seed(seed)
    sample = random.sample(data, 200)

    from code.providedcode.transitionparser import TransitionParser
    from code.featureextractor import FeatureExtractor
    from code.transition import Transition

    tp = TransitionParser(Transition, FeatureExtractor, classifier="sgd")
    tp.train(sample)

    out_path = os.path.join("code", out_filename)
    tp.save(out_path)
    print(f"Saved {name} model to {out_path}\n")


def main():
    ensure_code_on_path()

    from code.providedcode import dataset

    train_and_save("english", dataset.get_english_train_corpus, "english.model")
    train_and_save("danish", dataset.get_danish_train_corpus, "danish.model")
    train_and_save("swedish", dataset.get_swedish_train_corpus, "swedish.model")


if __name__ == "__main__":
    main()
