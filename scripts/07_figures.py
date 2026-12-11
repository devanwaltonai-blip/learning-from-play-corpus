"""Figures for the Learning from Play Corpus, in a crisp monochrome journal style.

House rules followed here (after the Schwartz & Greeno figure conventions):
  - black, white, at most three wide-step greys and one bold 45-degree hatch; no hue
  - no value labels on bars or points: exact numbers go in the table under each figure
    (written to figures/figure_data.json and shown on the project page)
  - three to six clean ticks per numeric axis, no minor ticks, bars start at zero
  - gridlines only across the direction bars are read, dotted, behind the data
  - sans-serif inside the figure; captions (serif, outside) follow a four-part formula

Reads only release files and logs, so it can be re-run by anyone with the repository.
Writes figures/*.svg, *.pdf, *.png and figures/figure_data.json.
"""
import json
from pathlib import Path

import matplotlib as mpl

mpl.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from matplotlib.patches import FancyArrowPatch, Rectangle

ROOT = Path(__file__).resolve().parents[1]
S = json.loads((ROOT / "logs" / "dataset_summary.json").read_text(encoding="utf-8"))
F = json.loads((ROOT / "logs" / "flow_counts.json").read_text(encoding="utf-8"))["flow"]
STEM = f"lfp_corpus_v{S['version']}"
FIG = ROOT / "figures"
FIG.mkdir(exist_ok=True)
full = pd.read_csv(ROOT / "release" / "full" / f"{STEM}_full.csv", low_memory=False)
sel = pd.read_csv(ROOT / "release" / "public" / f"{STEM}_selection_log.csv", low_memory=False)
N = len(full)

BLACK, CHARCOAL, GREY, LIGHT, WHITE = "#000000", "#1A1A1A", "#8C8C8C", "#CCCCCC", "#FFFFFF"
DOTS = (0, (1.5, 2.5))

mpl.rcParams.update({
    "font.family": "sans-serif", "font.sans-serif": ["Arial", "Helvetica", "DejaVu Sans"], "font.size": 9.5,
    "axes.titlesize": 11, "axes.titleweight": "bold", "axes.labelsize": 10, "axes.labelweight": "bold",
    "xtick.labelsize": 9.5, "ytick.labelsize": 9.5, "legend.fontsize": 9,
    "figure.facecolor": "white", "axes.facecolor": "white", "axes.edgecolor": BLACK, "text.color": BLACK,
    "axes.labelcolor": BLACK, "xtick.color": BLACK, "ytick.color": BLACK,
    "axes.linewidth": 1.0, "lines.linewidth": 1.7, "lines.markersize": 7.0, "patch.linewidth": 1.0, "hatch.linewidth": 1.2,
    "xtick.direction": "out", "ytick.direction": "out", "xtick.major.size": 4.0, "ytick.major.size": 4.0,
    "xtick.major.width": 0.9, "ytick.major.width": 0.9, "xtick.minor.visible": False, "ytick.minor.visible": False,
    "pdf.fonttype": 42, "ps.fonttype": 42, "svg.fonttype": "none", "savefig.dpi": 600, "savefig.bbox": "tight",
})

DATA = {"n_released": N, "figures": []}


def save(fig, name, title, caption, table_head, table_rows):
    for ext in ("svg", "pdf", "png"):
        fig.savefig(FIG / f"{name}.{ext}")
    plt.close(fig)
    DATA["figures"].append({"file": name, "title": title, "caption": caption, "table_head": table_head, "table_rows": table_rows})


def open_l(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)


def hbars(ax, labels, values, xmax, ticks, xlabel, ticklabels=None):
    """Single-series horizontal bars, largest on top, dotted reference lines across the reading direction."""
    y = range(len(labels))[::-1]
    ax.xaxis.grid(True, linestyle=DOTS, linewidth=0.75, color="#222222", zorder=0)
    ax.set_axisbelow(True)
    ax.barh(list(y), values, height=0.56, facecolor="#4D4D4D", edgecolor=BLACK, linewidth=1.0, zorder=3)
    ax.set_yticks(list(y))
    ax.set_yticklabels(labels)
    ax.tick_params(axis="y", length=0, pad=6)
    ax.set_xlim(0, xmax)
    ax.set_xticks(ticks)
    if ticklabels:
        ax.set_xticklabels(ticklabels)
    ax.set_xlabel(xlabel, labelpad=7)
    ax.set_ylim(-0.7, len(labels) - 0.3)
    open_l(ax)


# ------------------------------------------------------------------ Figure 1: selection flow (schematic)
sc = S["stage_counts"]
retrieved, cands = F["retrieved_unique_items"], F["candidates_to_model_screen"]
screened_in = cands - sc["screened_out"]
coded_in = screened_in - sc["excluded_at_coding"]
verified = coded_in - sc["excluded_at_verification"]
stages = [("Retrieved\nitems", retrieved), ("Candidates", cands), ("Passed\nscreening", screened_in),
          ("Included by\ncoders", coded_in), ("Evidence\nverified", verified), ("Released\ncorpus", N)]
removed = [("No learning or game\nwording; too short;\nduplicate; bot", retrieved - cands),
           ("Screened out\nby a model", sc["screened_out"]),
           ("Fewer than two\nof three coders", sc["excluded_at_coding"]),
           ("Not supported:\ntwo of three\nverifiers", sc["excluded_at_verification"]),
           ("Combined dissent;\npossible minor", sc["excluded_combined_dissent"] + sc["removed_possible_minor"])]
fig, ax = plt.subplots(figsize=(8.4, 3.0))
ax.set_xlim(0, 100)
ax.set_ylim(0, 39)
ax.axis("off")
W, GAP, TOP, H = 12.6, 4.88, 24.5, 12.5
xs = [i * (W + GAP) for i in range(6)]
for i, ((label, n), x) in enumerate(zip(stages, xs)):
    hero = i == 5
    ax.add_patch(Rectangle((x, TOP), W, H, facecolor=CHARCOAL if hero else WHITE, edgecolor=BLACK, linewidth=1.1, zorder=3))
    ax.text(x + W / 2, TOP + H - 2.1, label, ha="center", va="top", fontsize=8.4, fontweight="bold", linespacing=1.15,
            color=WHITE if hero else BLACK, zorder=4)
    ax.text(x + W / 2, TOP + 2.6, f"{n:,}", ha="center", va="center", fontsize=9.2, color=WHITE if hero else BLACK, zorder=4)
    if i < 5:
        mid = x + W + GAP / 2
        ax.add_patch(FancyArrowPatch((x + W, TOP + H / 2), (xs[i + 1], TOP + H / 2), arrowstyle="-|>", mutation_scale=9,
                                     linewidth=1.0, color=BLACK, shrinkA=0, shrinkB=0, zorder=2))
        ax.plot([mid, mid], [TOP + H / 2, 14.6], color=BLACK, linewidth=0.9, zorder=1)
        ax.add_patch(FancyArrowPatch((mid, 16), (mid, 14.2), arrowstyle="-|>", mutation_scale=7, linewidth=0.9, color=BLACK, zorder=2))
        why, k = removed[i]
        ax.add_patch(Rectangle((mid - 8.1, 0.6), 16.2, 13.4, facecolor=WHITE, edgecolor=BLACK, linewidth=0.9, linestyle=(0, (4, 2.5)), zorder=3))
        ax.text(mid, 12.9, why, ha="center", va="top", fontsize=7.0, style="italic", linespacing=1.15, zorder=4)
        ax.text(mid, 2.6, f"{k:,}", ha="center", va="center", fontsize=8.4, zorder=4)
save(fig, "fig1_selection_flow", "From retrieved posts to the released corpus",
     f"FIGURE 1. Selection of items for the corpus. Solid boxes are the sets of items that remain after each step, and dashed boxes are the items removed at that step. "
     f"Screening was done by one model; inclusion needed at least two of three independent model coders; verification removed items that at least two of three model verifiers judged not supported by the text. "
     f"Counts are items (posts, comments, captions or tweets). A random audit of 300 screened-out items is reported in the methods document. No step involved human coding.",
     ["Step", "Items remaining", "Removed at this step"],
     [[stages[0][0].replace("\n", " "), f"{stages[0][1]:,}", ""]] + [[stages[i + 1][0].replace("\n", " "), f"{stages[i + 1][1]:,}", f"{removed[i][1]:,}"] for i in range(5)])

# ------------------------------------------------------------------ Figure 2: learning dimensions
DIM = {"knowledge_acquisition": "Knowledge gained", "interest_curiosity": "Interest or curiosity sparked",
       "information_seeking": "Looked things up afterwards", "critical_reflection_on_accuracy": "Judged the game's accuracy",
       "formal_education_link": "Link to school or university", "identity_life_trajectory": "Identity or life path",
       "preparation_for_future_learning": "Prepared for later learning", "perspective_appreciation_shift": "Changed perspective",
       "emotional_connection": "Emotional connection", "misconception": "Misconception picked up",
       "skepticism_or_no_learning": "Scepticism or no learning"}
dims = sorted(S["learning_dimensions"].items(), key=lambda kv: -kv[1])
fig, ax = plt.subplots(figsize=(5.6, 4.1))
hbars(ax, [DIM.get(k, k) for k, _ in dims], [100 * v / N for _, v in dims], 60, [0, 20, 40, 60], "Share of Items", ["0%", "20%", "40%", "60%"])
save(fig, "fig2_learning_dimensions", "What players say they got from the game",
     f"FIGURE 2. Kinds of learning reported in the {N:,} released items. An item counts toward a dimension when at least two of the coders who included it assigned that label; "
     f"an item can carry several labels, so shares sum to more than 100%. Shares describe this corpus, which was assembled by keyword search, and are not estimates of how common each kind of learning is among players. "
     f"Exact counts are in the table.",
     ["Learning dimension", "Items", "Share"], [[DIM.get(k, k), f"{v:,}", f"{100 * v / N:.1f}%"] for k, v in dims])

# ------------------------------------------------------------------ Figure 3: games credited
games = full["games"].dropna().str.split("|").explode().value_counts().head(12)
SHORT = {"Assassin's Creed (series)": "Assassin's Creed (series)", "Sid Meier's Civilization": "Civilization", "Total War (series)": "Total War (series)",
         "Paradox grand strategy (unspecified)": "Paradox strategy (unnamed)", "Dynasty Warriors / Three Kingdoms": "Dynasty Warriors"}
fig, ax = plt.subplots(figsize=(5.6, 4.3))
hbars(ax, [SHORT.get(g, g) for g in games.index], list(games.values), 1500, [0, 500, 1000, 1500], "Number of Items", ["0", "500", "1,000", "1,500"])
save(fig, "fig3_games_credited", "The games players credit most often",
     f"FIGURE 3. The twelve game titles or series credited in the most items. A game is counted when at least two including coders recorded it; one item can credit several games, "
     f"and an item naming a single Assassin's Creed title is counted under that title and under the series. The ranking reflects the search terms and communities sampled as well as the games themselves.",
     ["Game or series", "Items"], [[g, f"{int(v):,}"] for g, v in games.items()])

# ------------------------------------------------------------------ Figure 4: evidence type by platform (stacked)
PLAT = [("reddit", "Reddit"), ("youtube", "YouTube"), ("x", "X"), ("tiktok", "TikTok")]
EV = [("explicit_game_effect", "Game credited directly", dict(facecolor=CHARCOAL)),
      ("accuracy_evaluation", "Accuracy judged", dict(facecolor=WHITE, hatch="///")),
      ("prior_interest_or_knowledge", "Prior interest or knowledge", dict(facecolor=GREY)),
      ("context_dependent_effect", "Clear only in thread context", dict(facecolor=WHITE))]
ct = pd.crosstab(full["platform"], full["evidence_type"])
share = ct.div(ct.sum(axis=1), axis=0) * 100
fig, ax = plt.subplots(figsize=(7.0, 3.9))
ax.yaxis.grid(True, linestyle=DOTS, linewidth=0.75, color="#222222", zorder=0)
ax.set_axisbelow(True)
bottom = [0.0] * 4
for key, label, style in EV:
    vals = [share.loc[p, key] for p, _ in PLAT]
    ax.bar(range(4), vals, bottom=bottom, width=0.5, edgecolor=BLACK, linewidth=1.0, label=label, zorder=3, **style)
    bottom = [b + v for b, v in zip(bottom, vals)]
ax.set_xlim(-0.6, 6.1)
ax.set_xticks(range(4))
ax.set_xticklabels([f"{lab}\n(n = {int(ct.loc[p].sum()):,})" for p, lab in PLAT])
ax.tick_params(axis="x", length=0, pad=6)
ax.set_ylim(0, 100)
ax.set_yticks([0, 25, 50, 75, 100])
ax.set_yticklabels(["0%", "25%", "50%", "75%", "100%"])
ax.set_ylabel("Share of Platform's Items", fontweight="normal", labelpad=8)
ax.set_xlabel("Platform", labelpad=8, x=0.31)
leg = ax.legend(loc="center right", bbox_to_anchor=(0.995, 0.5), frameon=True, facecolor="white", edgecolor=BLACK, framealpha=1.0, fancybox=False,
                borderpad=0.7, handlelength=1.3, handleheight=1.1, labelspacing=0.75, title="Evidence Type", title_fontproperties={"weight": "bold", "size": 9.5})
leg.get_frame().set_linewidth(0.9)
save(fig, "fig4_evidence_by_platform", "How the text supports the claim of learning, by platform",
     "FIGURE 4. Evidence type of released items on each platform. Each item has one evidence type, the label given by at least two of three model verifiers: the text credits the game directly; "
     "the text makes a grounded judgement of the game's accuracy; the text shows prior interest or knowledge that the game built on; or the claim is clear only when read with its thread. "
     "Bars show shares within a platform, and n is the number of released items from that platform. Platforms were sampled differently, so the bars are not a like-for-like comparison of the platforms' users.",
     ["Platform", "n"] + [lab for _, lab, _ in EV],
     [[lab, f"{int(ct.loc[p].sum()):,}"] + [f"{share.loc[p, k]:.1f}%" for k, _, _ in EV] for p, lab in PLAT])

# ------------------------------------------------------------------ Figure 5: decision model against coder votes
coded = sel[sel["coder_C_include"].notna() & sel["jev_p_include"].notna()].copy()
coded["votes"] = coded[["coder_A_include", "coder_B_include", "coder_C_include"]].astype(float).sum(axis=1).astype(int)
g = coded.groupby("votes")["jev_p_include"].agg(["mean", "sem", "count"])
fig, ax = plt.subplots(figsize=(4.9, 3.8))
ax.yaxis.grid(True, linestyle=DOTS, linewidth=0.75, color="#222222", zorder=0)
ax.set_axisbelow(True)
ax.bar(range(4), g["mean"], width=0.5, color=[WHITE, LIGHT, GREY, CHARCOAL], edgecolor=BLACK, linewidth=1.0, zorder=3)
ax.set_ylim(0, 1)
ax.set_yticks([0, 0.25, 0.5, 0.75, 1])
ax.set_yticklabels(["0", "0.25", "0.5", "0.75", "1"])
ax.set_ylabel("Mean Probability of Inclusion\nfrom the Decision Model", fontweight="normal", labelpad=8)
ax.set_xlim(-0.6, 3.6)
ax.set_xticks(range(4))
ax.set_xticklabels(["None", "One", "Two", "Three"])
ax.tick_params(axis="x", length=0, pad=6)
ax.set_xlabel("Coders Who Included the Item (of Three)", labelpad=8)
ax.axvline(1.5, color=BLACK, linewidth=0.9, zorder=1)
ax.text(0.5, 0.93, "Excluded", ha="center", style="italic", fontweight="bold", fontsize=9.5)
ax.text(2.5, 0.93, "Included", ha="center", style="italic", fontweight="bold", fontsize=9.5,
        bbox=dict(facecolor="white", edgecolor="none", pad=1.5))
open_l(ax)
save(fig, "fig5_decision_model_vs_coders", "An independent decision model tracks the coders' votes",
     f"FIGURE 5. Agreement between the three model coders and a fourth, independent decision model. Bars show the decision model's mean probability that an item meets the inclusion criterion (0 to 1), "
     f"for the {len(coded):,} coded items grouped by how many of the three coders included them. The vertical line marks the inclusion rule (at least two coders). "
     f"The decision model saw the same de-identified text and none of the coders' decisions. Standard errors of the means are below {max(0.01, round(float(g['sem'].max()) + 0.004, 2)):.2f} and are not drawn.",
     ["Coders who included the item", "Items", "Mean probability", "Standard error"],
     [[["None", "One", "Two", "Three"][v], f"{int(r['count']):,}", f"{r['mean']:.2f}", f"{r['sem']:.3f}"] for v, r in g.iterrows()])

# ------------------------------------------------------------------ Figure 6: posting year
yr = full["year"].dropna().astype(int).value_counts().sort_index()
yr = yr[yr.index >= 2010]
fig, ax = plt.subplots(figsize=(5.2, 3.7))
open_l(ax)
ax.grid(False)
ax.plot(yr.index, yr.values, "-o", color=BLACK, markerfacecolor=BLACK, markeredgecolor=BLACK, linewidth=1.7, markersize=5.5, zorder=4)
ax.set_ylim(0, 1000)
ax.set_yticks([0, 250, 500, 750, 1000])
ax.set_yticklabels(["0", "250", "500", "750", "1,000"])
ax.set_ylabel("Released Items", fontweight="normal", labelpad=8)
ax.set_xlim(2009.3, 2026.7)
ax.set_xticks([2010, 2014, 2018, 2022, 2026])
ax.set_xlabel("Year Posted", labelpad=8)
save(fig, "fig6_posting_year", "When the items were posted",
     "FIGURE 6. Year in which released items were posted, 2010 to 2026. Counts are items per calendar year; one item from 2009 is omitted. Items were collected in late 2026 through search services that favour recent and popular posts, "
     "so the rise over time reflects what search returns as much as how much players wrote.",
     ["Year", "Items"], [[str(y), f"{int(v):,}"] for y, v in yr.items()])

(FIG / "figure_data.json").write_text(json.dumps(DATA, indent=1, ensure_ascii=False), encoding="utf-8")
(FIG / "README.md").write_text("# Figures\n\nMade by `scripts/07_figures.py` from the release files. Each figure is saved as SVG, PDF and 600-dpi PNG. "
                               "Exact values are in `figure_data.json`.\n\n" + "\n\n".join(f"**{f['file']}** - {f['caption']}" for f in DATA["figures"]) + "\n", encoding="utf-8")
print("figures written:", [f["file"] for f in DATA["figures"]])
