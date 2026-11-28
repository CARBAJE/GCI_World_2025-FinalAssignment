import hashlib
import re
import sys

import nbformat

a = nbformat.read(sys.argv[1], as_version=4)
b = nbformat.read(sys.argv[2], as_version=4)
offset_b = int(sys.argv[3]) if len(sys.argv) > 3 else 0  # cells inserted at the start of b


def norm(t):
    t = re.sub(r"T_[0-9a-f]{5}", "T_x", t)
    return re.sub(r"0x[0-9a-fA-F]+", "0xADDR", t)


def sig(c):
    s = []
    for o in c.get("outputs", []):
        if o.output_type == "stream":
            s.append(norm(o.text))
        elif o.output_type in ("display_data", "execute_result"):
            for m, v in sorted(o.data.items()):
                s.append(m + ":" + (hashlib.sha256(v.encode()).hexdigest()[:12] if m == "image/png" else norm(v if isinstance(v, str) else "".join(v))))
        elif o.output_type == "error":
            s.append("ERROR " + o.ename)
    return s


cells_b = b.cells[offset_b:]
assert len(a.cells) == len(cells_b), (len(a.cells), len(cells_b))
for i, (ca, cb) in enumerate(zip(a.cells, cells_b)):
    if ca.cell_type != "code":
        continue
    if sig(ca) != sig(cb):
        sa, sb = sig(ca), sig(cb)
        kinds = []
        for x, y in zip(sa, sb):
            if x != y:
                kinds.append(x[:70].replace("\n", " ") + "  ->  " + y[:200].replace("\n", " "))
        print(f"cell {i} differs ({len(sa)} vs {len(sb)} outputs): {ca.source[:50]!r}")
        for k in kinds[:3]:
            print("   ", k)
errs = [i for i, c in enumerate(cells_b) if c.cell_type == "code" for o in c.outputs if o.output_type == "error"]
print("errors:", errs or "none")
