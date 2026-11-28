import hashlib
import re
import sys
from pathlib import Path

import nbformat

base = nbformat.read(sys.argv[1], as_version=4)
new = nbformat.read(sys.argv[2], as_version=4)


def norm_text(t):
    t = re.sub(r"T_[0-9a-f]{5}", "T_x", t)
    t = re.sub(r"0x[0-9a-fA-F]+", "0xADDR", t)
    return t


def out_signature(cell):
    sig = []
    for o in cell.get("outputs", []):
        if o.output_type == "stream":
            sig.append(("stream", norm_text(o.text)))
        elif o.output_type in ("display_data", "execute_result"):
            for mime in sorted(o.data):
                val = o.data[mime]
                if mime == "image/png":
                    sig.append((mime, hashlib.sha256(val.encode()).hexdigest()))
                else:
                    sig.append((mime, norm_text(val if isinstance(val, str) else "".join(val))))
        elif o.output_type == "error":
            sig.append(("error", o.ename))
    return sig


base_code = [c for c in base.cells if c.cell_type == "code"]
new_by_source = {}
for c in new.cells:
    if c.cell_type == "code":
        new_by_source.setdefault(c.source, []).append(c)

unchanged_src = changed_src = identical_out = different_out = 0
details = []
for i, c in enumerate(base_code):
    matches = new_by_source.get(c.source)
    if not matches:
        changed_src += 1
        details.append(f"base code cell #{i}: source changed ({c.source[:50]!r})")
        continue
    unchanged_src += 1
    if out_signature(c) == out_signature(matches[0]):
        identical_out += 1
    else:
        different_out += 1
        a, b = out_signature(c), out_signature(matches[0])
        diffs = [k for k, (x, y) in enumerate(zip(a, b)) if x != y]
        details.append(f"base code cell #{i}: OUTPUT differs at items {diffs} / lens {len(a)},{len(b)} ({c.source[:50]!r})")

errors = [(i, o.ename) for i, c in enumerate(new.cells) if c.cell_type == "code" for o in c.get("outputs", []) if o.output_type == "error"]
n_fig = sum(1 for c in new.cells if c.cell_type == "code" for o in c.get("outputs", []) if o.output_type == "display_data" and "image/png" in o.data)
print(f"base code cells: {len(base_code)}; unchanged source: {unchanged_src}; changed source: {changed_src}")
print(f"unchanged-source cells with identical outputs: {identical_out}; different outputs: {different_out}")
print("errors in new notebook:", errors or "none")
print(f"new notebook: {len(new.cells)} cells, {sum(c.cell_type == 'code' for c in new.cells)} code, {n_fig} figures")
print(f"code cells without execution count: {sum(1 for c in new.cells if c.cell_type == 'code' and c.execution_count is None)}")
print("\n".join(details))
