import difflib
import hashlib
import re
import sys

import nbformat


def norm(t):
    t = re.sub(r"T_[0-9a-f]{5}", "T_x", t)
    t = re.sub(r"0x[0-9a-fA-F]+", "0xADDR", t)
    return t


def flatten(path):
    nb = nbformat.read(path, as_version=4)
    items = []
    for i, c in enumerate(nb.cells):
        if c.cell_type != "code":
            continue
        for o in c.outputs:
            if o.output_type == "stream":
                if o.name == "stderr":
                    items.append((i, "stderr", norm(o.text)[:80]))
                    continue
                for line in o.text.split("\n"):
                    if line.strip():
                        items.append((i, "line", norm(line.rstrip())))
            elif o.output_type in ("display_data", "execute_result"):
                d = o.data
                if "image/png" in d:
                    items.append((i, "png", hashlib.sha256(d["image/png"].encode()).hexdigest()[:12]))
                elif "text/html" in d:
                    h = d["text/html"] if isinstance(d["text/html"], str) else "".join(d["text/html"])
                    items.append((i, "html", norm(re.sub(r"\s+", " ", h))))
                elif "text/plain" in d:
                    items.append((i, "plain", norm(d["text/plain"])))
            elif o.output_type == "error":
                items.append((i, "ERROR", o.ename))
    return items


a = flatten(sys.argv[1])
b = flatten(sys.argv[2])
ka = [(k, v) for _, k, v in a]
kb = [(k, v) for _, k, v in b]
print(f"items: base {len(a)}, new {len(b)}")
sm = difflib.SequenceMatcher(None, ka, kb, autojunk=False)
n_equal = 0
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == "equal":
        n_equal += i2 - i1
        continue
    print(f"--- {tag}: base cells {sorted({a[k][0] for k in range(i1, i2)})} items {i1}:{i2} -> new cells {sorted({b[k][0] for k in range(j1, j2)})} items {j1}:{j2}")
    for k in range(i1, min(i2, i1 + 4)):
        print("   -", a[k][1], a[k][2][:150].replace("\n", " "))
    for k in range(j1, min(j2, j1 + 4)):
        print("   +", b[k][1], b[k][2][:150].replace("\n", " "))
print("identical items:", n_equal)
print("errors in new:", [x for x in b if x[1] == "ERROR"] or "none")
