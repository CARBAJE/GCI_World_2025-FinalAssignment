"""Export slide-size versions of nine validated notebook figures.

Two stages (run from the project root; neither stage modifies the notebook,
the datasets or any model artifact):

  python presentation/export_figures.py capture <scratch_dir>
      Executes an in-memory COPY of Final Assignment/retention_analysis.ipynb
      from a fresh kernel with the network blocked. A hook pickles every
      matplotlib figure at plt.show(). The notebook code is not edited and
      the notebook file is not written.

  python presentation/export_figures.py render <scratch_dir>
      Restyles the pickled figures (size, fonts, label wording, panel
      selection, 300-dpi/vector output) into presentation/figures/ and
      asserts that every plotted array is unchanged.
"""
import itertools
import pickle
import sys
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOTEBOOK = ROOT / "Final Assignment" / "retention_analysis.ipynb"
FIG_DIR = Path(__file__).resolve().parent / "figures"

HOOK = '''
import itertools, pickle, socket
import matplotlib.pyplot as _plt
def _blocked(*a, **k):
    raise OSError("network access blocked for the figure export")
socket.socket.connect = _blocked
socket.socket.connect_ex = _blocked
socket.getaddrinfo = _blocked
socket.create_connection = _blocked
_figure_index = itertools.count(1)
_orig_show = _plt.show
def _show(*args, **kwargs):
    for number in _plt.get_fignums():
        fig = _plt.figure(number)
        # matplotlib's categorical-axis converter holds an unpicklable iterator; detach it temporarily
        saved = []
        for ax in fig.axes:
            for axis in (ax.xaxis, ax.yaxis):
                units = getattr(axis, "units", None)
                if units is not None and hasattr(units, "_counter"):
                    saved.append((units, units._counter))
                    units._counter = None
        with open(r"{out}/fig_%03d.pkl" % next(_figure_index), "wb") as handle:
            pickle.dump(fig, handle)
        for units, counter in saved:
            units._counter = counter
    return _orig_show(*args, **kwargs)
_plt.show = _show
print("figure capture hook installed")
'''


def capture(scratch: Path) -> None:
    import nbformat
    from nbclient import NotebookClient

    scratch.mkdir(parents=True, exist_ok=True)
    nb = nbformat.read(NOTEBOOK, as_version=4)
    nb.cells.insert(0, nbformat.v4.new_code_cell(HOOK.format(out=str(scratch).replace("\\", "/"))))
    client = NotebookClient(nb, timeout=3600, kernel_name="python3",
                            resources={"metadata": {"path": str(NOTEBOOK.parent)}}, allow_errors=False)
    start = time.time()
    client.execute()
    # Executed copy kept only in the scratch directory (outputs are used to map figures to cells).
    nbformat.write(nb, scratch / "executed_copy.ipynb")
    print(f"capture finished in {time.time() - start:.0f}s")


# ---------------------------------------------------------------------------
# Render stage
# ---------------------------------------------------------------------------
# Figure number (capture order) -> 0-based notebook cell that draws it.
SOURCE_CELLS = {1: 8, 5: 30, 10: 58, 16: 103, 19: 132, 21: 150, 22: 153, 23: 158, 24: 170}

NAVY, STEEL, ACCENT, SLATE, GREY = "#1F3A5F", "#477d95", "#db8850", "#5B6470", "#9ba7ae"
OLD_GREEN = "#2b8a3e"  # notebook colour for option C and the threshold line
TITLE_PT, TEXT_PT = 8.5, 8  # no rendered text below 8 pt
CM = 1 / 2.54


def _load(scratch: Path, number: int):
    with open(scratch / f"fig_{number:03d}.pkl", "rb") as handle:
        return pickle.load(handle)


def _masked(values):
    import numpy as np
    return np.asarray(np.ma.filled(np.ma.asarray(values), np.nan))


def snapshot(ax):
    """Every plotted quantity of an axes: line data, bar rectangles, scatter offsets, error-bar segments, limits."""
    import numpy as np
    from matplotlib.collections import LineCollection

    items = [("xlim", np.array(ax.get_xlim())), ("ylim", np.array(ax.get_ylim()))]
    items += [("line", np.asarray(line.get_xdata()), np.asarray(line.get_ydata())) for line in ax.lines]
    items += [("patch", np.array([p.get_x(), p.get_y(), p.get_width(), p.get_height()], dtype=float))
              for p in ax.patches]
    for coll in ax.collections:
        if isinstance(coll, LineCollection):
            items.append(("segments", [np.asarray(seg) for seg in coll.get_segments()]))
        else:
            items.append(("offsets", _masked(coll.get_offsets())))
    return items


def same_snapshot(before, after):
    import numpy as np

    if len(before) != len(after):
        return False
    for first, second in zip(before, after):
        if first[0] != second[0] or len(first) != len(second):
            return False
        for a, b in zip(first[1:], second[1:]):
            if isinstance(a, list):
                if len(a) != len(b) or not all(np.array_equal(x, y, equal_nan=True) for x, y in zip(a, b)):
                    return False
            elif not np.array_equal(a, b, equal_nan=a.dtype.kind in "fc"):
                return False
    return True


def style_axes(ax, title=None, xlabel=None, ylabel=None):
    """Formatting only: font sizes, spines, grid; optional label wording."""
    if title is not None:
        ax.set_title(title)
    if xlabel is not None:
        ax.set_xlabel(xlabel)
    if ylabel is not None:
        ax.set_ylabel(ylabel)
    ax.title.set_fontsize(TITLE_PT)
    ax.xaxis.label.set_fontsize(TEXT_PT)
    ax.yaxis.label.set_fontsize(TEXT_PT)
    ax.tick_params(labelsize=TEXT_PT, length=2.5, pad=2)
    for side in ("top", "right"):
        ax.spines[side].set_visible(False)


def set_legend(ax, labels=None, **kwargs):
    handles, current = ax.get_legend_handles_labels()
    ax.legend(handles, labels or current, fontsize=TEXT_PT, frameon=kwargs.pop("frameon", False), **kwargs)


def recolor(fig):
    """Palette harmonisation: the notebook's green becomes navy (solid) or slate (dashed threshold)."""
    import matplotlib.colors as mc
    import matplotlib.lines as ml
    from matplotlib.collections import Collection

    green = mc.to_rgb(OLD_GREEN)

    def is_green(color):
        try:
            return mc.to_rgb(color) == green
        except ValueError:
            return False

    for obj in fig.findobj():
        if isinstance(obj, ml.Line2D) and is_green(obj.get_color()):
            dashed = obj.get_linestyle() in ("--", "dashed")
            new = SLATE if dashed else NAVY
            marker_face = obj.get_markerfacecolor()
            obj.set_color(new)
            if obj.get_marker() not in (None, "None", "") and is_green(marker_face):
                obj.set_markerfacecolor(new)
            if obj.get_marker() not in (None, "None", "") and is_green(obj.get_markeredgecolor()):
                obj.set_markeredgecolor(new)
        elif isinstance(obj, Collection):
            for getter, setter in ((obj.get_facecolor, obj.set_facecolor), (obj.get_edgecolor, obj.set_edgecolor)):
                colors = getter()
                if len(colors) and all(is_green(c[:3]) for c in colors):
                    alpha = colors[0][3]
                    setter([(*mc.to_rgb(NAVY), alpha)])


def label_bars(ax, fmt, inside=False, color="black", top_inside=False):
    for patch in ax.patches:
        height = patch.get_height()
        if top_inside:
            y, va = height - 1.5, "top"
        else:
            y, va = (height / 2, "center") if inside else (height, "bottom")
        ax.text(patch.get_x() + patch.get_width() / 2, y, fmt.format(height),
                ha="center", va=va, fontsize=TEXT_PT, color=color)


def scale_marks(fig, line_factor=0.7, marker_factor=0.65):
    """Formatting only: thinner lines and smaller markers for the small slide-size canvas."""
    import matplotlib.lines as ml
    from matplotlib.collections import Collection

    for obj in fig.findobj():
        if isinstance(obj, ml.Line2D):
            obj.set_linewidth(obj.get_linewidth() * line_factor)
            obj.set_markersize(obj.get_markersize() * marker_factor)
            obj.set_markeredgewidth(obj.get_markeredgewidth() * line_factor)
        elif isinstance(obj, Collection):
            obj.set_linewidth([width * line_factor for width in obj.get_linewidth()] or [line_factor])
            if hasattr(obj, "get_sizes") and len(obj.get_sizes()):
                obj.set_sizes(obj.get_sizes() * marker_factor)


def finish(fig, width_cm, height_cm, pad=0.25):
    scale_marks(fig)
    fig.set_size_inches(width_cm * CM, height_cm * CM)
    fig.tight_layout(pad=pad)


# --- one restyling function per figure; each returns the axes whose data must be unchanged -------------
def style_f01(fig):
    import matplotlib.dates as mdates

    level, change = fig.axes
    assert fig.texts and fig.texts[0].get_text().startswith("Source: U.S. Bureau of Labor Statistics")
    fig.texts[0].remove()  # attribution moves to the slide footnote and reference [2]
    style_axes(level, "Wireless services CPI-U (Dec 1997 = 100)", None, "CPI-U index")
    style_axes(change, "12-month change (orange: up, blue: down)", "Observation month (ticks at January)", "%")
    change.xaxis.set_major_locator(mdates.YearLocator(base=2, month=1, day=1))
    offsets = {"level": [(32, -3), (-125, -5), (-72, 14)], "change": [(22, 2), (-78, 0)]}
    for ax, key in ((level, "level"), (change, "change")):
        for annotation, offset in zip(list(ax.texts), offsets[key]):
            text, xy = annotation.get_text(), annotation.xy
            annotation.remove()
            ax.annotate(text, xy=xy, xytext=offset, textcoords="offset points", fontsize=TEXT_PT,
                        arrowprops=dict(arrowstyle="-", color="#666666", linewidth=0.7))
    finish(fig, 8.4, 5.0)
    return [level, change]


def style_f05(fig):
    titles = ["Equipment age (days)", "Change in minutes of use"]
    for index, (ax, title) in enumerate(zip(fig.axes, titles)):
        style_axes(ax, title, "Quartile (Q1 = lowest)", "Churn rate (%)" if index == 0 else "")
        for text in ax.texts:
            text.set_fontsize(TEXT_PT)
        label_bars(ax, "{:.1f}%", inside=True, color="white")
    finish(fig, 14, 3.7)
    return list(fig.axes)


def style_f10(fig):
    share, churn = fig.axes
    fig._suptitle.set_text("")
    style_axes(share, "Share of customers missing", "Training customers with block missing (%)")
    style_axes(churn, "Dashed: training average 49.6%", "Churn rate when missing (%)")
    for text in share.texts:
        text.set_fontsize(TEXT_PT)
    longest = share.texts[0]  # the first label would cross into the neighbouring panel: move it inside the bar
    longest.set_text(longest.get_text().strip())
    longest.set_ha("right")
    longest.set_color("white")
    longest.set_x(longest.get_position()[0] - 0.12)
    churn.set_xticks([30, 50, 70])
    finish(fig, 14, 3.5)
    return [share, churn]


def style_f16(fig):
    (ax,) = fig.axes
    recolor(fig)
    # The notebook labels these groups B/C/D, which would clash with Options B/C/N of the later comparison.
    group_names = {"B": "Numerical", "C": "Categorical", "D": "Engineered"}
    style_axes(ax, "Added feature group; validation set", "Change in validation precision@10%")
    ax.set_yticks(ax.get_yticks(), [group_names[text.get_text()[0]] for text in ax.get_yticklabels()])
    ax.set_xticks([-0.01, 0.0, 0.01, 0.02, 0.03], ["−0.01", "0.00", "0.01", "0.02", "0.03"])
    ax.tick_params(labelsize=TEXT_PT)
    set_legend(ax, ["Each of the five seeds", "Pre-specified minimum (+0.010)",
                    "Seed 42, paired-bootstrap 95% interval"],
               loc="upper center", bbox_to_anchor=(0.5, -0.3), ncol=1, labelspacing=0.25, handlelength=1.6)
    finish(fig, 8.4, 5.0)
    return [ax]


def style_f19(fig):
    fold, pooled = fig.axes
    recolor(fig)
    style_axes(fold, "Fold-level differences (25 folds)", None, "Change vs A")
    fold.set_xticks(range(3), ["B\nUsage trend", "C\nEngineered", "N\nPlacebo"])
    fold.tick_params(labelsize=TEXT_PT)
    set_legend(fold, ["Pre-specified gain (+0.010)", "Mean, corrected 95% interval"],
               loc="upper center", bbox_to_anchor=(0.5, -0.3), ncol=1, labelspacing=0.25, handlelength=1.6)
    style_axes(pooled, "Bootstrap 95% interval", "Pooled change in precision@10% vs A")
    pooled.set_yticks(range(3), ["B", "C", "N"])
    pooled.set_xticks([-0.005, 0.0, 0.005, 0.010], ["−0.005", "0", "0.005", "0.010"])
    set_legend(pooled, ["All customers", "Excluding potentially inactive"],
               loc="upper center", bbox_to_anchor=(0.5, -0.3), ncol=1, labelspacing=0.25, handlelength=1.6)
    finish(fig, 14, 4.5)
    return [fold, pooled]


def _single_axes(fig, keep):
    """Keep one axes of a multi-panel figure; the others are removed, not edited."""
    import matplotlib.gridspec as gridspec

    for index, ax in enumerate(list(fig.axes)):
        if index != keep:
            ax.remove()
    (ax,) = fig.axes
    ax.set_subplotspec(gridspec.GridSpec(1, 1, figure=fig)[0])
    return ax


def style_f21_bar(fig):
    ax = _single_axes(fig, 2)
    style_axes(ax, "Churners per contact", None, "Churn rate (%)")
    ax.set_xticks(range(2), ["Random\nexpected", "Model\ntop 10%"])
    label_bars(ax, "{:.1f}%")
    finish(fig, 4.5, 3.6)
    return [ax]


def style_f21_roc(fig):
    ax = _single_axes(fig, 0)
    style_axes(ax, "Held-out ROC curve", "False positive rate", "True positive rate")
    ax.set_xticks([0, 0.5, 1.0], ["0", "0.5", "1"])
    ax.set_yticks([0, 0.5, 1.0], ["0", "0.5", "1"])
    set_legend(ax, loc="lower right", handlelength=1.4, borderaxespad=0.2)
    finish(fig, 5.0, 3.6)
    return [ax]


def style_f22(fig):
    (ax,) = fig.axes
    style_axes(ax, "Churn by predicted-risk decile", "Predicted-risk decile (10 = highest)", "Observed churn rate (%)")
    label_bars(ax, "{:.0f}", color="white", top_inside=True)
    set_legend(ax, loc="upper left")
    finish(fig, 6.4, 4.5)
    return [ax]


def style_f23(fig):
    churn, revenue = fig.axes
    names = ["Random", "Risk\nonly", "Risk ×\nrevenue"]
    style_axes(churn, "Churn rate among\ncontacted (%)", None, "")
    style_axes(revenue, "Churner revenue per\ncontact (billing units)", None, "")
    for ax in (churn, revenue):
        ax.set_xticks(range(3), names)
        ax.tick_params(axis="x", labelrotation=0, labelsize=TEXT_PT)
    label_bars(churn, "{:.1f}%")
    label_bars(revenue, "{:.1f}")
    finish(fig, 8.6, 4.6)
    return [churn, revenue]


def style_f24(fig):
    ax = _single_axes(fig, 1)
    recolor(fig)
    style_axes(ax, "Churn by segment (validation)", None, "Churn rate (%)")
    ax.tick_params(axis="x", labelsize=TEXT_PT, labelrotation=25)
    for label in ax.get_xticklabels():
        label.set_ha("right")
        label.set_rotation_mode("anchor")
    label_bars(ax, "{:.1f}%", color="#2B2F36", top_inside=True)
    set_legend(ax, loc="upper right")
    finish(fig, 7.4, 4.5)
    return [ax]


# output file -> (figure number, restyling function)
OUTPUTS = {
    "F01_bls_wireless_cpi": (1, style_f01),
    "F05_churn_by_quartile": (5, style_f05),
    "F10_missingness": (10, style_f10),
    "F16_feature_group_experiments": (16, style_f16),
    "F19_cv_paired_differences": (19, style_f19),
    "F21a_topdecile_precision": (21, style_f21_bar),
    "F21b_roc_curve": (21, style_f21_roc),
    "F22_risk_deciles": (22, style_f22),
    "F23_targeting_strategies": (23, style_f23),
    "F24_segment_churn": (24, style_f24),
}


def original_png(nb, cell_index):
    import base64
    import io

    from PIL import Image

    for output in nb.cells[cell_index].get("outputs", []):
        if output.get("output_type") == "display_data" and "image/png" in output.get("data", {}):
            return Image.open(io.BytesIO(base64.b64decode(output["data"]["image/png"]))).convert("RGB")
    raise RuntimeError(f"no PNG output in cell {cell_index}")


def render(scratch: Path) -> None:
    import io

    import matplotlib
    matplotlib.use("Agg")
    import nbformat
    import numpy as np
    from PIL import Image

    matplotlib.rcParams.update({"pdf.fonttype": 42, "font.family": "DejaVu Sans"})
    nb = nbformat.read(NOTEBOOK, as_version=4)
    FIG_DIR.mkdir(exist_ok=True)

    print("1. Fidelity of the replayed figures against the notebook's stored PNG outputs")
    for number, cell in SOURCE_CELLS.items():
        fig = _load(scratch, number)
        buffer = io.BytesIO()
        fig.savefig(buffer, format="png", bbox_inches="tight", dpi=fig.dpi)
        replay = np.asarray(Image.open(buffer).convert("RGB")).astype(int)
        stored = np.asarray(original_png(nb, cell)).astype(int)
        assert replay.shape == stored.shape and np.array_equal(replay, stored), f"F{number:02d} differs from cell {cell}"
        print(f"   F{number:02d} (cell {cell}): pixel-identical to the notebook output")

    print("2. Restyled exports (plotted data compared before and after restyling)")
    for name, (number, style) in OUTPUTS.items():
        fig = _load(scratch, number)
        before = {id(ax): snapshot(ax) for ax in fig.axes}
        kept = style(fig)
        for ax in kept:
            assert same_snapshot(before[id(ax)], snapshot(ax)), f"{name}: plotted data changed"
        fig.savefig(FIG_DIR / f"{name}.pdf")
        preview = scratch / "previews"
        preview.mkdir(exist_ok=True)
        fig.savefig(preview / f"{name}.png", dpi=220)
        width, height = fig.get_size_inches() * 2.54
        print(f"   {name}.pdf  {width:.1f} x {height:.1f} cm  data identical in {len(kept)} axes")


if __name__ == "__main__":
    stage, scratch_dir = sys.argv[1], Path(sys.argv[2])
    if stage == "capture":
        capture(scratch_dir)
    elif stage == "render":
        render(scratch_dir)
    else:
        raise SystemExit("usage: export_figures.py capture|render <scratch_dir>")
