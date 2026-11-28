"""Static (no-compilation) checks for presentation/main.tex.

Run from the project root:  python presentation/static_checks.py
Nothing here compiles LaTeX or opens a PDF viewer; the checks only read text files and the
figure PDFs' page boxes. Exit status is non-zero if a hard check fails.
"""
import re
import sys
from pathlib import Path

import nbformat

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
TEX = (HERE / "main.tex").read_text(encoding="utf-8")
BIB = (HERE / "references.bib").read_text(encoding="utf-8")
NOTEBOOK = ROOT / "Final Assignment" / "retention_analysis.ipynb"

failures = []


def check(name, ok, detail=""):
    print(f"[{'PASS' if ok else 'FAIL'}] {name}" + (f": {detail}" if detail else ""))
    if not ok:
        failures.append(name)


def strip_comments(text):
    return "\n".join(re.sub(r"(?<!\\)%.*", "", line) for line in text.splitlines())


body = strip_comments(TEX)

# 1. exactly 15 frames, no agenda/divider/appendix frames
frames = re.findall(r"\\begin\{frame\}", body)
check("1. exactly 15 frames", len(frames) == 15, f"{len(frames)} frames")
check("1b. no \\section / \\appendix / \\tableofcontents",
      not re.search(r"\\(section|subsection|appendix|tableofcontents)\b", body))

# 2./3. figures referenced exist, relative paths only
figure_refs = re.findall(r"\\figfile\{([^}]+)\}\{([\d.]+)cm\}", body)
raw_includes = re.findall(r"\\includegraphics(?:\[[^\]]*\])?\{([^}]+)\}", body)
files = [name for name, _ in figure_refs]
missing = [name for name in files if not (HERE / "figures" / name).exists()]
check("2. every referenced figure exists", not missing and len(set(files)) == len(files),
      f"{len(set(files))} distinct figure files used; missing: {missing}")
all_figs = sorted(p.name for p in (HERE / "figures").glob("*.pdf"))
check("2b. no unused figure files", sorted(set(files)) == all_figs,
      f"unused: {sorted(set(all_figs) - set(files))}")
paths = [p for p in re.findall(r"\{([^{}]*\.(?:pdf|png|jpg|bib|tex))\}", body)] + raw_includes
bad_paths = [p for p in paths if re.search(r"^[A-Za-z]:|^/|\.\.|\\\\", p)]
check("3. relative paths only", not bad_paths, str(bad_paths))

# declared width vs. page box of each exported PDF (text-width fit and exact-size placement)
fits = []
for name, width in figure_refs:
    data = (HERE / "figures" / name).read_bytes()
    box = re.search(rb"/MediaBox\s*\[\s*0\s+0\s+([\d.]+)\s+([\d.]+)\s*\]", data)
    width_cm = float(box.group(1)) / 72 * 2.54
    height_cm = float(box.group(2)) / 72 * 2.54
    fits.append((name, float(width), round(width_cm, 2), round(height_cm, 2)))
check("3b. figure width = declared placement width (+-0.5 mm)",
      all(abs(declared - actual) <= 0.05 for _, declared, actual, _ in fits),
      "; ".join(f"{n}: {a}x{h} cm" for n, _, a, h in fits))
check("3c. all figures within the 14 cm text width", all(a <= 14.0 + 0.01 for _, _, a, _ in fits))

# 4. balanced braces (comments removed; escaped braces ignored)
clean = re.sub(r"\\[{}]", "", body)
depth, minimum = 0, 0
for ch in clean:
    depth += (ch == "{") - (ch == "}")
    minimum = min(minimum, depth)
check("4. balanced braces", depth == 0 and minimum == 0, f"final depth {depth}, minimum {minimum}")

# 5. balanced environments
stack, ok_env = [], True
for match in re.finditer(r"\\(begin|end)\{([A-Za-z*]+)\}", body):
    kind, env = match.groups()
    if kind == "begin":
        stack.append(env)
    elif not stack or stack.pop() != env:
        ok_env = False
        break
check("5. balanced environments", ok_env and not stack, f"left open: {stack}")

# 6. packages declared for the commands used
packages = set(re.findall(r"\\usepackage(?:\[[^\]]*\])?\{([^}]+)\}", body))
packages = {p.strip() for group in packages for p in group.split(",")}
needs = {
    "graphicx": r"\\includegraphics", "booktabs": r"\\toprule", "tikz": r"\\begin\{tikzpicture\}",
    "xcolor": r"\\definecolor", "amsmath": r"\$[^$]*\\(geq|pm|times|rightarrow)", "hyperref": r"\\url\{",
}
for package, pattern in needs.items():
    if re.search(pattern, body):
        check(f"6. package '{package}' declared where used", package in packages)
check("6b. tikz libraries for the style keys used",
      all(lib in body for lib in ("arrows.meta", "positioning", "calc")))
check("6c. only standard packages", packages <= {"inputenc", "fontenc", "lmodern", "microtype", "graphicx",
      "booktabs", "amsmath", "xcolor", "textcomp", "tikz", "hyperref"}, str(sorted(packages)))

# 7./8. citation keys
defined = dict(re.findall(r"\\citeset\{([^}]+)\}\{(\d+)\}", body))
used = set(re.findall(r"\\cit\{([^}]+)\}", body))
for pair in re.findall(r"\\cits\{([^}]+)\}\{([^}]+)\}", body):
    used.update(pair)
bib_keys = set(re.findall(r"@\w+\{([^,\s]+),", BIB))
check("7. every cited key is defined by \\citeset", used <= set(defined), str(sorted(used - set(defined))))
check("8. every \\citeset key exists in references.bib and vice versa", set(defined) == bib_keys,
      f"only in tex: {sorted(set(defined) - bib_keys)}; only in bib: {sorted(bib_keys - set(defined))}")
check("8b. numbers 1-9 are unique and consecutive", sorted(int(v) for v in defined.values()) == list(range(1, 10)))
# reference list on slide 15 must carry the same numbers in the same order as \citeset
last_frame = body[body.rindex(r"\begin{frame}"):]
listed = [int(n) for n in re.findall(r"^\s*\[(\d)\]", last_frame, flags=re.M)]
check("8c. slide-15 list numbers 1..9 in order", listed == list(range(1, 10)), str(listed))
cited_on_slides = used | {"ai_chat_history"}
check("8d. every reference is cited on a slide (or is the AI-disclosure entry)",
      set(defined) <= cited_on_slides, str(sorted(set(defined) - cited_on_slides)))

# 9. unresolved placeholders (expected: the three author-supplied items)
placeholders = re.findall(r"\\placeholder\{([^}]*)\}", body)
print("[INFO] 9. unresolved placeholders:", placeholders)
check("9. exactly the three expected placeholders remain", len(placeholders) == 3)
check("9b. no TODO/FIXME/XXX markers", not re.search(r"TODO|FIXME|XXX", TEX))

# 10. numerical claims versus the notebook text and outputs
nb = nbformat.read(NOTEBOOK, as_version=4)
pieces = []
for cell in nb.cells:
    pieces.append(cell.source)
    for out in cell.get("outputs", []):
        if out.get("output_type") == "stream":
            pieces.append(out.text)
        elif "data" in out and "text/html" in out.data:
            pieces.append(re.sub(r"<[^>]+>", " ", re.sub(r"<style.*?</style>", "", out.data["text/html"], flags=re.S)))
        elif "data" in out and "text/plain" in out.data:
            pieces.append(out.data["text/plain"])
nb_text = "\n".join(pieces).replace(",", "").replace("\u2212", "-")

visible = re.sub(r"\\note\{.*?\}\n", "", body, flags=re.S)  # numbers in presenter notes are checked below
scan_body = re.sub(r"\\begin\{tikzpicture\}.*?\\end\{tikzpicture\}", " ", body, flags=re.S)  # layout coordinates only
# Drop commands whose arguments are layout numbers (sizes, widths, spacing) so that only text remains.
layout = (r"\\(?:vspace\*?|hspace\*?|fontsize|setlength|parbox|figfile|rule|slidemeta|citeset|renewcommand|"
          r"setcounter|trackseg|begin\{column\}|begin\{tabular\*?\}|begin\{columns\}|begin\{frame\}|"
          r"usepackage|documentclass|definecolor|setbeamersize|stripitem|evstrip|hypersetup|"
          r"vskip|hbox to|setbeamerfont|tikzset|begin\{tikzpicture\})\*?(?:\[[^\]]*\])?(?:\{[^{}]*\})*")
for _ in range(3):
    scan_body = re.sub(layout, " ", scan_body)
text_only = re.sub(r"\\(begin|end)\{[^}]*\}|\\[A-Za-z]+\*?(\[[^\]]*\])?", " ", scan_body)
tokens = set(re.findall(r"(?<![\w.])\d[\d,]*\.?\d*", text_only))
tokens = {t.rstrip(".").replace(",", "") for t in tokens}
# Not analytical claims: step numbers, slide counts, years and page numbers of references, DOI digits.
not_numeric_claims = {
    "1", "2", "3", "4", "5", "6", "7", "8", "9", "13", "15", "16", "2026", "2016", "2023", "2024",
    "1993", "2003", "1927", "2011", "2825", "2830", "239", "281", "209", "212", "22", "158", "52",
    "10.1023", "0.5", "1.0",
    "15.5", "27.5",  # TikZ / table layout dimensions in mm (the diagram parts outside tikzpicture bodies)
}
unmatched = sorted(t for t in tokens if t not in not_numeric_claims and t not in nb_text)
print("[INFO] 10. numeric tokens not found verbatim in the notebook text/outputs:", unmatched)

# 11. wording rules
forbidden = {
    r"\brejected\b": "rejected", r"\bdefinitively\b": "definitively", r"(?<!not a )\bcauses?\b": "cause(s)",
    r"\bdrives?\b": "drives", r"\bproven to\b": "proven to", r"\bproduction[- ]ready\b": "production ready",
}
visible_text = re.sub(r"\\note\{.*?\}\n", "", body, flags=re.S)
for pattern, label in forbidden.items():
    hits = [m.group(0) for m in re.finditer(pattern, visible_text, flags=re.I)]
    check(f"11. word '{label}' absent from slide text", not hits)
inferior = [visible_text[max(0, m.start() - 40): m.end() + 40].replace("\n", " ")
            for m in re.finditer(r"inferior", visible_text)]
check("11b. 'inferior' occurs only in the negated B/C statement",
      all("not shown to be inferior" in c for c in inferior), str(inferior))

# 12. font sizes: nothing below 8 pt
sizes = [float(s) for s in re.findall(r"\\fontsize\{([\d.]+)\}", body)]
small_macros = re.findall(r"\\(?:tiny|scriptsize)\b", body.replace(r"\scriptsize$\bullet$", ""))  # bullet glyph only
check("12. all explicit font sizes >= 8 pt, no \\tiny/\\scriptsize text", min(sizes) >= 8 and not small_macros,
      f"min explicit size {min(sizes)} pt")

# 13. evidence tags and required slide-text items
for needle, label in [("histogram gradient boosting", "model name"), ("Precision@10", "metric"), ("0.784", "held-out score"),
                      ("0.765", "validation score")]:
    check(f"13. required slide text present: {label}", needle.lower() in body.lower())
check("13b. evidence tags used", all(t in body for t in ("\\tagobs", "\\tagval", "\\tagass", "\\tagunv")))

print()
print("FAILED CHECKS:" if failures else "All hard checks passed.", failures if failures else "")
sys.exit(1 if failures else 0)
