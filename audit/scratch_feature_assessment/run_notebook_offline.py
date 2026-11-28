import sys
import time
from pathlib import Path

import nbformat
from nbclient import NotebookClient

src, dst, cwd = (Path(a) for a in sys.argv[1:4])
nb = nbformat.read(src, as_version=4)
block = nbformat.v4.new_code_cell(
    "import socket\n"
    "def _blocked(*a, **k):\n"
    "    raise OSError('network access blocked for the offline reproducibility test')\n"
    "socket.socket.connect = _blocked\n"
    "socket.socket.connect_ex = _blocked\n"
    "socket.getaddrinfo = _blocked\n"
    "socket.create_connection = _blocked\n"
    "print('network blocked')"
)
nb.cells.insert(0, block)
client = NotebookClient(nb, timeout=1800, kernel_name="python3", resources={"metadata": {"path": str(cwd)}}, allow_errors=False)
start = time.time()
try:
    client.execute()
    status = "OK"
except Exception as exc:
    status = "FAILED: " + type(exc).__name__ + ": " + str(exc)[:2500]
nbformat.write(nb, dst)
print(status, f"({time.time() - start:.0f}s)")
