# Figure style guide (matplotlib)

This guide is for any agent that draws figures for this user. It describes the house style as three earlier scripts actually implement it: `plotting_library.py`, `radar_plots.py` and the driver `Step_3._create_visualizations.py`, all from an earlier paper on LLM personality scores. Lines marked *(inferred)* are recommendations, not something the code does.

## Quick reference

| Element | House value (from the code) |
|---|---|
| Base style | `plt.style.use('default')` at the start of every bar, heatmap and radar function. Line charts use `sns.set_style('whitegrid')`. Importing the library sets `ggplot` and `font.size 12` at module level, but each function overrides this. |
| Figure sizes | 15x5 (row of 5 bar subplots), 20x5 (paired bars), 12x7 (line chart), 5x5 (single bar panel), 10x8 (heatmap), 15x8 (radar) |
| Font sizes | title 16, ticks 15, axis label 20, legend 15, subplot title 16. In-bar labels use ticks-3 (12) or ticks-2 (13). Difference annotations 14. Heatmap cells 12, heatmap tick labels 13.5. Radar: category labels 25, point values 18, legend and legend title 25, radial ticks 10 grey. |
| Ratios | axis label = 1.33 x ticks; title ~1.07 x ticks; legend = ticks |
| Weights | Bold: axis labels, titles and suptitles, difference values, heatmap tick labels, bar labels for the "latest" model, and the first letter of each radar label. Normal: numeric tick labels. |
| Text colour | `'black'`, set explicitly on every label and title |
| Spines | All four visible, `set_linewidth(1)` (the matplotlib default is 0.8) |
| Grid, bar charts | `ax.yaxis.grid(True, linestyle='--', color='grey', alpha=0.7, zorder=0)`. Bars use `zorder=2` (3 in paired bars). One figure uses `color='black', alpha=0.25` instead. |
| Grid, line charts | `plt.grid(True, which='both', linestyle='--', linewidth=0.5)` |
| Bars | `edgecolor='black'`, `linewidth=0.75`, `capsize=5`, width 0.4 (0.35 paired, 0.8 single series). Category names are drawn as text rotated 90 degrees just below zero (y=-0.05, `va='top'`), or above zero when the bar is negative. The x ticks are blanked. |
| Lines | `linewidth=2.5`, `marker='o'`, ±1 SD band `fill_between(..., alpha=0.1)`. Radar: lw 1.5, `scatter s=50`, ±CI band alpha 0.2. |
| Legends | `fig.legend(..., frameon=False)` below the axes (`loc='lower left'`, `ncol=len(labels)`, plus `tight_layout(rect=[0, 0.1, 1, 1])`), or outside right (`loc='center left', bbox_to_anchor=(1, 0.5)` with `subplots_adjust(right=0.8)`). The line chart's right-hand legend keeps the default frame. |
| Math | `r'Questions asked per Prompt ($Q_{n}$)'`, `$Q_{20} - Q_{1}$`, `'$Q_n$ = 1'` |
| Titles | The figure title is empty (`suptitle('')`, `title=""`), so the paper caption carries it. Subplot titles are factor names with a second line, e.g. `'Openness\n(+)'`. |
| Saving | `plt.savefig(f'{out_dir}/{figNum}.pdf', format='pdf', dpi=1200)`. The figure IDs are paper panel IDs: `1A`, `1C`, `1D`, `2A`, `2B`, `2C`, and `1Cv2` for an alternative version. |

## Colours

- **Two conditions:** `#f8766d` (salmon) and `#00bfc4` (teal), the ggplot2 default pair. On the radar, Q_n=1 is teal and Q_n=20 is salmon. In the explicit-prompting figure, "No Explicit" is salmon and "Explicit" is teal.
- **Per-model colours** (driver, `all_llms`): PaLM `#5f57db`, dv-002 `#00bfc4`, GPT-3.5 `#e377c2`, GPT-4 `#f8766d`, Claude 3 Opus `#1eabf6`, Llama 3 `#F9B572`. Claude 3 Haiku and Llama 2 reuse `#f8766d`. A commented-out pastel list adds `#BEADFA` and `#7ed85c`. The coding-scheme figure uses `#f8766d`, `#7ed85c` and `#5f57db`.
- **Latest vs older model:** `#BBDC86` (latest) and `#E3F1CE` (older). The legend uses black-edged rectangles.
- **Diverging heatmap:** `LinearSegmentedColormap.from_list("", ["#00bfc4", "#ffffff", "#f8766d"])`. The average row is `#f0f0f0` with a grey outline (lw 3). Cell lines are `gray` with lw 0.5, and values use `fmt=".2f"`.
- **Change annotations:** `'red'` if the change is negative and `'limegreen'` otherwise. The connector is an L-shaped line from bar A up or down to B's height, with the bold value (`f"{d:.1f}"`, size 14) above it.
- **Radar:** spokes are `color='grey', linestyle='dashed', linewidth=0.5`, and radial labels are grey at size 10. Each label has a bold first letter: `f'$\mathbf{{{s[0]}}}${s[1:]}'`.
- **Significance:** a bracket of three black lines (lw 0.75) with a `'*'` (size 12) on top.

## Statistics used

- The difference of two means uses a Welch interval at **90%** (Welch–Satterthwaite df, n=30 per arm by default). That function computes the interval, but the `yerr` argument that would draw it is commented out.
- Bar error bars use a t interval at **95%** (`stats.t.interval`, n=10, df=9, scale = SD/sqrt(n)).
- Line-chart bands show ±1 SD, not a CI. P-values come from `ttest_ind_from_stats` with n=30 (Student's t, equal variance).
- Paired bars use SEM with n = the number of bars plotted, which is the wrong n. *(inferred: do not copy this.)*

## Pitfalls in the old code (avoid)

- **Colours are assigned by list position.** In Fig 2A the colours come from `combined` (… Llama 3, Opus), but the legend lists (… Claude 3, Llama 3). As a result, Claude 3 is drawn in Llama 3's orange and Llama 3 in Opus's blue, so a model's colour changes between figures. Key colours by name instead.
- **One hex for several models.** `#f8766d` serves GPT-4, Haiku and Llama 2.
- **Lists padded with `''`** (`['', 'Standard Coding', 'Positive Coded', 'Reverse Coded', '', '']`, plus a placeholder colour `'red'`) to line up with file lists by index, and dummy "not used" file entries. Use dicts instead.
- **Figure IDs disagree with comments.** The block commented "Fig 2 A" saves `2B`, and the reverse. The heatmap ignores `out_dir`.
- **Significance pairs are hard-coded** as an example (`[(0,1),(0,2),(0,3)]`) and are not taken from tests.

## Scaling for a two-column paper *(inferred)*

The originals are 12–20 in wide and are shrunk in LaTeX. Draw at the printed width instead and keep the ratios:

- Single column (3.3 in): ticks 7, labels 9, title 7.5, legend 7.
- Full width (7 in): ticks 8, labels 10.5, title 8.5, legend 8.

Scale line widths by about 0.5 (lines 1.2–1.5, spines 0.8–1, bar edges 0.5). Never print text smaller than 6 pt.

## Drop-in snippet

```python
import matplotlib.pyplot as plt, matplotlib.colors as mcolors
SINGLE, DOUBLE = 3.3, 7.0
PAIR = ("#f8766d", "#00bfc4")                       # condition A, condition B
LATEST, OLDER = "#BBDC86", "#E3F1CE"
DIVERGING = mcolors.LinearSegmentedColormap.from_list("tws", ["#00bfc4", "#ffffff", "#f8766d"])
def house_style(tick=7):                            # 7 for 3.3 in, 8 for 7 in
    plt.style.use("default")
    plt.rcParams.update({
        "font.size": tick, "xtick.labelsize": tick, "ytick.labelsize": tick,
        "axes.labelsize": round(tick * 4 / 3, 1), "axes.titlesize": round(tick * 16 / 15, 1),
        "legend.fontsize": tick, "axes.labelweight": "bold", "axes.titleweight": "bold",
        "figure.titleweight": "bold", "text.color": "black", "axes.labelcolor": "black",
        "xtick.color": "black", "ytick.color": "black", "axes.linewidth": 1,
        "legend.frameon": False, "lines.linewidth": 1.5, "lines.marker": "o",
        "errorbar.capsize": 3, "pdf.fonttype": 42, "savefig.bbox": "tight"})
def bar_grid(ax):
    ax.yaxis.grid(True, linestyle="--", color="grey", alpha=0.7, zorder=0); ax.set_axisbelow(True)
def bars(ax, x, y, colors, **kw):                   # colors: list built from a name->hex dict
    return ax.bar(x, y, color=colors, edgecolor="black", linewidth=0.5, zorder=2, **kw)
def diff_note(ax, x1, x2, y1, y2, fs=None):
    c = "red" if y2 < y1 else "limegreen"
    ax.plot([x1, x1, x2], [y1, y2, y2], color=c, zorder=3)
    ax.text((x1 + x2) / 2, max(y1, y2), f"{y2 - y1:.1f}", ha="center", va="bottom",
            color=c, fontweight="bold", fontsize=fs, zorder=3)
def save(fig, fig_id, out="."):                     # fig_id like "1A", "2B", "1Cv2"
    fig.savefig(f"{out}/{fig_id}.pdf", format="pdf", dpi=1200)
```

## Applied to the CS224V paper

`eval/paper_figures.py` draws each figure at its printed size (`SINGLE, DOUBLE = 3.3, 7.0`). It keeps one colour and marker per system in the dict `SYS`, keyed by system name. The hues come from the house palette and are darkened where needed so the series stay distinct under colour-vision deficiency and on white. Identity also comes from markers and direct labels, never from colour alone.

| System key | Label | Colour | Marker |
|---|---|---|---|
| `full` (ours) | SatIR@300 → VERDICT | `#5f57db` (house PaLM violet) | `o`, filled, heaviest line |
| `llm_judge` | SatIR@20 → LLM | `#d9534f` (darkened `#f8766d`) | `D` |
| `rules_only` | SatIR only | `#00969a` (darkened `#00bfc4`) | `s` |
| `agent` | LLM agent (SQL + web) | `#a63092` (darkened `#e377c2`) | `h` |
| `llm_web` | LLM + web | `#8a3928` | `*` |
| `rag` | Embed@100 → LLM | `#ae9204` | `P` |
| `popularity_country` | Deal-count lookup | `#7a7a75` | `x` |
| `popularity_overall` | Overall deal-count lookup | `#b0b0aa` | `+` |

Only `full` uses a filled marker; the others are hollow. The highlight band behind our row is `#BEADFA` (from the house pastel list). The rest follows the house style:

- `plt.style.use("default")`, all four spines at width 1, black axes and text.
- Axis labels and titles bold and black; tick labels normal weight. Sizes scaled to the column: labels 9, titles 8, ticks and legend 7.5, close to the house 20 : 16 : 15 ratio.
- Grid dashed, grey, alpha 0.7, width 0.5, behind the data; on forest and bar panels only along the value axis.
- Bars with black edges at 0.75; lines with markers, faint bands (alpha about 0.12) for intervals; frameless legends.
- Intervals are 95% bootstrap (2,000 resamples, seed 224) rather than the house t intervals, because the measures are shares and nDCG on 15 to 161 items.
- Saved as PDF at dpi 1200 for LaTeX, plus a PNG at 300 dpi for the Markdown.
- `eval/charts.py`, which draws the comprehensive docs' figures, uses the same rcParams and colours.

The gold `#ae9204`, the rust `#8a3928` and the two greys are not in the house palette: they were added so that six systems stay distinct under colour-vision deficiency, where the house pink and teal look alike.

**For a future agent:** keep this mapping keyed by system name. Look up the colour and marker through `SYS[key]` / `mstyle(key)`, never through list position. Add a new system as a new `SYS` entry with its own marker, and do not reuse a hex code.
