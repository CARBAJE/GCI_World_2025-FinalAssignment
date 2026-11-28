import sys
import time
from pathlib import Path

import nbformat
from nbclient import NotebookClient

src, dst, cwd = (Path(a) for a in sys.argv[1:4])
nb = nbformat.read(src, as_version=4)
client = NotebookClient(nb, timeout=1800, kernel_name="python3", resources={"metadata": {"path": str(cwd)}},
                        allow_errors=False)
start = time.time()
try:
    client.execute()
    status = "OK"
except Exception as exc:  # report the failing cell
    status = "FAILED: " + type(exc).__name__ + ": " + str(exc)[:3000]
nbformat.write(nb, dst)
print(status, f"({time.time() - start:.0f}s)")
