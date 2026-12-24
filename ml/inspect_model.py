"""Lists what is inside a model file: its operators and its tensors.

    python ml/inspect_model.py reference/small.tflite
"""
import sys

from ai_edge_litert.interpreter import Interpreter


def main():
    interpreter = Interpreter(model_path=sys.argv[1], experimental_op_resolver_type=resolver())
    interpreter.allocate_tensors()
    tensors = {tensor["index"]: tensor for tensor in interpreter.get_tensor_details()}
    first, last = interpreter.get_input_details()[0]["index"], interpreter.get_output_details()[0]["index"]

    operators = interpreter._get_ops_details()
    print("operators:", len(operators))
    for operator in operators:
        used = ", ".join(str(index) for index in operator["inputs"] if index >= 0)
        print(f"  {operator['op_name']}: tensors {used} -> {', '.join(map(str, operator['outputs']))}")

    results = {index for operator in operators for index in operator["outputs"]} | {first}
    print("tensors:", len(tensors))
    for index, tensor in tensors.items():
        shape = "x".join(map(str, tensor["shape"])) or "1"
        kind = "input" if index == first else "output" if index == last else "between layers" if index in results else "in the file"
        line = f"  {index}: {tensor['dtype'].__name__:<7} {shape:<8} {kind:<14}"
        scales = tensor["quantization_parameters"]["scales"]
        if len(scales) == 1:
            line += f" scale {scales[0]:.6g}, zero point {tensor['quantization_parameters']['zero_points'][0]}"
        elif len(scales) > 1:
            line += f" {len(scales)} scales"
        print(line)


def resolver():
    """Without this the interpreter replaces the operators by one of its own, made for the PC."""
    from ai_edge_litert.interpreter import OpResolverType
    return OpResolverType.BUILTIN_WITHOUT_DEFAULT_DELEGATES


if __name__ == "__main__":
    main()
