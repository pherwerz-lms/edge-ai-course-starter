"""Runs a model file over one part of the data and prints the confusion matrix.

    python ml/evaluate.py out/small/model.tflite
    python ml/evaluate.py out/small/model.tflite --part validation --save out/small/predictions.csv
"""
import argparse
import csv

import numpy as np
from ai_edge_litert.interpreter import Interpreter, OpResolverType

import gestures


def run(path, windows):
    """The answer and the scores for each window. Scores of an integer model stay integers."""
    interpreter = Interpreter(model_path=str(path), experimental_op_resolver_type=OpResolverType.BUILTIN_REF)
    interpreter.allocate_tensors()
    source, result = interpreter.get_input_details()[0], interpreter.get_output_details()[0]
    numbers = gestures.model_input(windows, "features" if source["shape"][1] == 18 else "window")
    if source["dtype"] == np.int8:
        scale, zero_point = source["quantization"]
        scaled = numbers / np.float32(scale)
        rounded = np.trunc(scaled + np.copysign(np.float32(0.5), scaled))      # halves away from zero, as lroundf in C
        numbers = np.clip(rounded + zero_point, -128, 127).astype(np.int8)
    scores = []
    for row in numbers:
        interpreter.set_tensor(source["index"], row.reshape(1, -1))
        interpreter.invoke()
        scores.append(interpreter.get_tensor(result["index"])[0].copy())
    scores = np.array(scores)
    return scores.argmax(axis=1), scores


def save(path, names, labels, answers, scores):
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file, lineterminator="\n")
        writer.writerow(["window", "label", "answer", *gestures.CLASSES])
        for name, label, answer, row in zip(names, labels, answers, scores):
            shown = [int(value) if scores.dtype == np.int8 else f"{value:.4f}" for value in row]
            writer.writerow([name, gestures.CLASSES[label], gestures.CLASSES[answer], *shown])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("model", help="a .tflite file")
    parser.add_argument("--data", default="data")
    parser.add_argument("--part", default="test", choices=["train", "validation", "test"])
    parser.add_argument("--save", help="a CSV file for the answer to each window")
    options = parser.parse_args()
    windows, labels, names = gestures.load_part(options.data, options.part)
    answers, scores = run(options.model, windows)
    gestures.show(gestures.confusion(labels, answers))
    if options.save:
        save(options.save, names, labels, answers, scores)


if __name__ == "__main__":
    main()
