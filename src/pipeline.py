"""CLI alur utama: python -m src.pipeline [all|dataset|preprocess|evaluate|train]."""
import argparse
from src.data import load_training, prepare_dataset, prepare_training
from src.evaluation import evaluate
from src.modeling import train_final


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", nargs="?", default="all",
                        choices=["all", "dataset", "preprocess", "evaluate", "train"])
    stage = parser.parse_args().stage
    if stage in ["all", "dataset"]:
        prepare_dataset()
    if stage in ["all", "preprocess"]:
        prepare_training()
    if stage in ["all", "evaluate"]:
        evaluate(load_training())
    if stage in ["all", "train"]:
        train_final(load_training())


if __name__ == "__main__":
    main()
