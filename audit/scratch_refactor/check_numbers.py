import re
import sys

import nbformat

base = nbformat.read(sys.argv[1], as_version=4)
new = nbformat.read(sys.argv[2], as_version=4)

out = ""
for c in new.cells:
    if c.cell_type == "code":
        for o in c.outputs:
            if o.output_type == "stream":
                out += o.text + "\n"
            elif o.output_type in ("display_data", "execute_result"):
                if "text/html" in o.data:
                    out += re.sub(r"<[^>]+>", " ", o.data["text/html"]) + "\n"
                out += o.data.get("text/plain", "") + "\n"
out = out.replace("\u2212", "-").replace(",", "")
# also allow numbers present in markdown cells that already existed (validated earlier)
old_md = " ".join(c.source for c in base.cells if c.cell_type == "markdown").replace("\u2212", "-").replace(",", "")

base_sources = {c.source for c in base.cells if c.cell_type == "markdown"}
changed = [(i, c) for i, c in enumerate(new.cells) if c.cell_type == "markdown" and c.source not in base_sources]
print("new or changed markdown cells:", len(changed))
tok = re.compile(r"[+\-]?\d[\d,]*\.?\d*%?")
misses = []
for i, c in changed:
    text = c.source.replace("\u2212", "-")
    for m in tok.findall(text):
        t = m.replace(",", "").strip("%").lstrip("+")
        if len(re.sub(r"[^\d]", "", t)) < 2:
            continue
        if t in out or t.lstrip("-") in out or t in old_md:
            continue
        misses.append((i, m))
by_cell = {}
for i, m in misses:
    by_cell.setdefault(i, []).append(m)
for i, ms in by_cell.items():
    print(f"cell {i} ({new.cells[i].source[:50]!r}): not found verbatim -> {ms}")
print("cells with unmatched numbers:", len(by_cell))
