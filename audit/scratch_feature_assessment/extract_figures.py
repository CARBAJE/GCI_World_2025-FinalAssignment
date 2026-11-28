import base64
import sys
from pathlib import Path

import nbformat

nb = nbformat.read(sys.argv[1], as_version=4)
out = Path(sys.argv[2])
out.mkdir(exist_ok=True)
wanted = {int(a) for a in sys.argv[3:]}
for i, c in enumerate(nb.cells):
    if c.cell_type != "code" or (wanted and i not in wanted):
        continue
    n = 0
    for o in c.get("outputs", []):
        if o.output_type == "display_data" and "image/png" in o.data:
            n += 1
            (out / f"cell{i:03d}_{n}.png").write_bytes(base64.b64decode(o.data["image/png"]))
            print("saved", i, n)
