import sys
import nbformat

nb = nbformat.read(sys.argv[1], as_version=4)
keys = sys.argv[2:]
for i, c in enumerate(nb.cells):
    if c.cell_type != "code":
        continue
    s = c.source
    if keys and not any(k in s for k in keys):
        continue
    print(f"################ CELL {i}: {s[:60]!r}")
    for o in c.get("outputs", []):
        if o.output_type == "stream":
            print(o.text)
        elif o.output_type in ("display_data", "execute_result"):
            if "text/plain" in o.data and "image/png" not in o.data:
                print(o.data["text/plain"])
            elif "image/png" in o.data:
                print("[figure]")
        elif o.output_type == "error":
            print("ERROR", o.ename, o.evalue)
