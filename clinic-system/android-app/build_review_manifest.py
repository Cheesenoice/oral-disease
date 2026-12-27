"""Verify the ONNX score gates and generate an in-memory review override manifest."""
import hashlib
import json
from pathlib import Path
import struct
import onnx

assets = Path(__file__).resolve().parent / "app/src/main/assets"
manifest = {}
for name in ("caries", "calculus", "gingiva", "crowding", "spacing"):
    original = (assets / f"{name}.onnx").read_bytes()
    model = onnx.load_from_string(original)
    gate, = [n for n in model.graph.node if n.name == "/Greater" and n.op_type == "Greater"]
    threshold, = [n for n in model.graph.node if gate.input[1] in n.output and n.op_type == "Constant"]
    assert [n.name for n in model.graph.node if gate.input[1] in n.input] == [gate.name]
    value, = [a.t for a in threshold.attribute if a.name == "value"]
    assert value.raw_data == struct.pack("<f", 0.25) and not value.dims
    node = threshold.SerializeToString()
    assert original.count(node) == 1 and node.count(value.raw_data) == 1
    offset = original.index(node) + node.index(value.raw_data)
    value.raw_data = struct.pack("<f", 0.05)
    review = original[:offset] + value.raw_data + original[offset + 4:]
    assert onnx.load_from_string(review) == model
    onnx.checker.check_model(model)
    manifest[name] = dict(offset=offset, sha256=hashlib.sha256(original).hexdigest(),
                          reviewSha256=hashlib.sha256(review).hexdigest())
(assets / "review-gates.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf8")
print("Verified five graphs. Original assets unchanged.")
