"""Build the project page (index.html, assets/site.css) from the release files.

Every number on the page is read from logs/*.json, figures/figure_data.json or the release
files, so the page cannot drift from the data. Example items are shown as paraphrases,
never verbatim, in line with the terms of use.
"""
import html
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
OWNER, REPO = "devanwaltonai-blip", "learning-from-play-corpus"
AUTHOR, AUTHOR_CITE = "Devan Walton", "Walton, D."
ORCID = "0009-0009-4905-7976"
DOI = "10.5281/zenodo.25077402"  # set once the Zenodo record exists, e.g. "10.5281/zenodo.1234567"
GH = f"https://github.com/{OWNER}/{REPO}"
SITE = f"https://{OWNER}.github.io/{REPO}/"
S = json.loads((ROOT / "logs" / "dataset_summary.json").read_text(encoding="utf-8"))
R = json.loads((ROOT / "logs" / "reliability.json").read_text(encoding="utf-8"))
FD = json.loads((ROOT / "figures" / "figure_data.json").read_text(encoding="utf-8"))
CR = json.loads((ROOT / "assets" / "img" / "credits.json").read_text(encoding="utf-8"))
V = S["version"]
YEAR = S["generated_at"][:4]
STEM = f"lfp_corpus_v{V}"
pub = pd.read_csv(ROOT / "release" / "public" / f"{STEM}_public.csv", low_memory=False)
N = len(pub)
e = html.escape
FIGS = {f["num"]: f for f in FD["figures"]}

# ---------------------------------------------------------------- content
EXAMPLES = ["LFP_01da9fc3d4", "LFP_06a24eb5fb", "LFP_0669dbf573", "LFP_02ecdad7ef"]
PLATFORM = {"reddit": "Reddit", "youtube": "YouTube", "x": "X", "tiktok": "TikTok"}
CARDS = [  # slug, heading, games counted, what the picture is, object-position
    ("egypt", "Ptolemaic Egypt", ["Assassin's Creed Origins"], "The Great Sphinx and the pyramids of Giza. Lithograph by Louis Haghe after David Roberts, 1846.", "center"),
    ("greece", "Greek myth and the classical world", ["Assassin's Creed Odyssey", "Hades", "Age of Mythology"], "Achilles and Ajax playing a board game. Black-figure amphora by Exekias, about 530 BC.", "center 35%"),
    ("norse", "Norse myth and the Viking age", ["God of War", "Assassin's Creed Valhalla"], "Thor's Fight with the Giants. Painting by Mårten Eskil Winge, 1872.", "center 22%"),
    ("medieval", "Medieval Europe", ["Crusader Kings", "Age of Empires", "Kingdom Come: Deliverance"], "The death of Harold at Hastings. Bayeux Tapestry, 1070s.", "center"),
    ("world", "Empires and world history", ["Europa Universalis", "Sid Meier's Civilization"], "Map of the world from Abraham Ortelius's atlas Theatrum Orbis Terrarum, 1572.", "center"),
    ("wukong", "Journey to the West", ["Black Myth: Wukong"], "Sun Wukong and the Jade Rabbit. Woodblock print by Tsukioka Yoshitoshi, 1880s.", "center 18%"),
    ("three_kingdoms", "Three Kingdoms China", ["Dynasty Warriors / Three Kingdoms"], "The Oath of the Peach Garden. Woodblock illustration from a 1591 edition of Romance of the Three Kingdoms.", "center 30%"),
    ("japan", "Samurai Japan", ["Ghost of Tsushima", "Nioh / Sekiro"], "Samurai facing the Mongol invasion. Illustrated scroll Mōko Shūrai Ekotoba, about 1293.", "left center"),
]
SHORT_GAME = {"Sid Meier's Civilization": "Civilization", "Dynasty Warriors / Three Kingdoms": "Dynasty Warriors", "Nioh / Sekiro": "Nioh and Sekiro"}
games_col = pub["games"].fillna("").str.split("|")


def n_crediting(names):
    return int(games_col.apply(lambda g: any(x in g for x in names)).sum())


def size(path):
    b = (ROOT / path).stat().st_size
    return f"{b / 1e6:.1f} MB" if b >= 1e6 else f"{b / 1e3:.0f} KB"


def table(head, rows, cls=""):
    th = "".join(f"<th>{e(h)}</th>" for h in head)
    tr = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in r) + "</tr>" for r in rows)
    return f'<div class="tablewrap"><table class="{cls}"><thead><tr>{th}</tr></thead><tbody>{tr}</tbody></table></div>'


def cell(num, row_label, col):
    """A value from the table under a figure, e.g. cell(2, 'Did something', 1) -> '47.8%'."""
    row = next(r for r in FIGS[num]["table_rows"] if str(r[0]).startswith(row_label))
    return str(row[col]).replace(".0%", "%")


def whole(pct):
    return f"{round(float(pct.rstrip('%')))}%"


def head(num, label, title):
    return f'<div class="sechead"><p class="eyebrow"><span>{num:02d}</span>{e(label)}</p><h2>{e(title)}</h2></div>'


def plate(f, wide=False):
    label, _, rest = f["caption"].partition(". ")
    take = f'<p class="take">{e(f["takeaway"])}</p>' if f["takeaway"] else ""
    return (f'<figure class="fig{" wide" if wide else ""}" id="fig{f["num"]}"><p class="fignum">Figure {f["num"]}</p><h3>{e(f["title"])}</h3>{take}'
            f'<a class="plate" href="figures/{f["file"]}.svg"><img src="figures/{f["file"]}.svg" alt="{e(f["title"])}" loading="lazy"></a>'
            f'<figcaption>{e(rest)}</figcaption>'
            f'<details><summary>Exact values and downloads</summary>{table(f["table_head"], [[e(str(c)) for c in row] for row in f["table_rows"]], "num")}'
            f'<p class="dl"><a href="figures/{f["file"]}.svg">SVG</a><a href="figures/{f["file"]}.pdf">PDF</a><a href="figures/{f["file"]}.png">PNG, 600 dpi</a></p></details></figure>')


inc, ver, jev, aud = R["inclusion"], R["verification"], R["jev"], R["screening_audit"]
years = [int(float(y)) for y in S["by_year"]]
stats = [(f"{N:,}", "accounts"), ("4", "platforms"), (f"{S['n_unique_authors']:,}", "authors"), (f"{min(years)}–{max(years)}", "years posted"), ("12", "figures")]

TILES = [
    (f"{whole(cell(2, 'Did something', 1))}<small>vs {whole(cell(2, 'Did something', 2))}</small>", "Curiosity sends players onward",
     "of accounts report a follow-up action when the game sparked curiosity, against the share when it did not.", 2),
    (whole(cell(5, 'Shaped identity', 1)), "Childhood play leaves the deepest mark",
     "of players who met the game in childhood say it shaped their identity or life path. For adult play the share is " + whole(cell(5, 'Shaped identity', 3)) + ".", 5),
    (f"{whole(cell(6, 'The rules', 2))}<small>vs {whole(cell(6, 'The rules', 1))}</small>", "Design decides the channel",
     "of strategy-game accounts credit the rules and systems for what was learned, against the share for Assassin's Creed.", 6),
    (whole(cell(7, 'Takes the game', 2)), "Few take the history at face value",
     "of players who discuss accuracy accept the game as accurate. The rest know it is altered, criticise it or check it.", 7),
]

# ---------------------------------------------------------------- sections
tiles = "".join(f'<a class="tile" href="#fig{n}"><b>{big}</b><h3>{e(h)}</h3><p>{e(t)}</p><span>Figure {n}</span></a>' for big, h, t, n in TILES)

examples = []
for iid in EXAMPLES:
    r = pub[pub["item_id"] == iid].iloc[0]
    g = " · ".join(SHORT_GAME.get(x, x) for x in str(r["games"]).split("|")[:2])
    dims = ", ".join(x.replace("_", " ") for x in str(r["learning_dimensions"]).split("|")[:3])
    examples.append(f'<li><p class="para">{e(r["paraphrase"])}</p><p class="meta"><span>{e(g)}</span><span>{PLATFORM[r["platform"]]}, {int(r["year"])}</span>'
                    f'<span>coded: {e(dims)}</span></p></li>')

cards = []
for slug, title, names, what, pos in CARDS:
    c = CR[slug]
    lic = "public domain" if c["license"] == "Public domain" else c["license"]
    cards.append(f'<figure class="card"><div class="frame"><img src="assets/img/{slug}.jpg" alt="{e(what)}" loading="lazy" style="object-position:{pos}"></div>'
                 f'<figcaption><p class="count"><b>{n_crediting(names):,}</b> accounts</p><h3>{e(title)}</h3><p class="games">{e(", ".join(SHORT_GAME.get(x, x) for x in names))}</p>'
                 f'<p class="credit">{e(what)} <a href="{e(c["source"])}">Wikimedia Commons</a>, {e(lic)}.</p></figcaption></figure>')

findings = "".join(plate(FIGS[n]) for n in range(1, 9))
build_figs = plate(FIGS[9], wide=True) + "".join(plate(FIGS[n]) for n in (10, 11, 12))

FILES = [
    (f"release/full/{STEM}_full.csv", "Full text", "One row per item. The post as written is in the column named text (the fifth column), followed by its thread context, the evidence quote, the paraphrase and all codes."),
    (f"release/full/{STEM}_full.jsonl", "Full text", "The same, with list-valued codes as arrays."),
    (f"release/full/{STEM}_full.parquet", "Full text", "The same, typed, for pandas, R arrow and DuckDB."),
    (f"release/public/{STEM}_public.csv", "Codes only", "Codes and paraphrases with no verbatim text. Also as .jsonl and .parquet."),
    (f"release/public/{STEM}_public_wide.csv", "Codes only", "0/1 indicator columns for SPSS, Stata, R and jamovi."),
    (f"release/public/{STEM}_coder_decisions.csv", "Audit", "Every coder's and verifier's own decision for every coded item."),
    (f"release/public/{STEM}_selection_log.csv", "Audit", f"All {S['n_candidates']:,} candidates with the step at which each was kept or removed."),
]
files = table(["File", "Tier", "What it holds", "Size"], [[f'<a href="{p}">{e(p.split("/")[-1])}</a>', t, e(w), size(p)] for p, t, w in FILES], "files")
DOCS = [("CODEBOOK.md", "Codebook", "Inclusion criteria, every code with its definition, and the data dictionary."),
        ("METHODS_AND_RELIABILITY.md", "Methods and reliability", "How items were selected and coded, with every agreement statistic."),
        ("DATASHEET.md", "Datasheet", "Motivation, composition, collection, uses and limits."),
        ("SEARCH_STRATEGY.md", "Search strategy", "Every query, endpoint and harvesting rule."),
        ("ETHICS_AND_GOVERNANCE.md", "Ethics and governance", "Protections applied, terms of use and how to ask for removal.")]
docs = "".join(f'<li><a href="{GH}/blob/main/docs/{f}">{e(t)}</a><span>{e(w)}</span></li>' for f, t, w in DOCS)
rel = table(["Check", "Result"], [
    ["Inclusion decision, three coders", f"Fleiss' κ = {inc['fleiss_kappa']:.2f}; all three agree on {100 * inc['all_three_agree']:.0f}% of {R['n_triple_coded']:,} items"],
    ["Evidence type, three verifiers", f"Fleiss' κ = {ver['evidence_type']['fleiss_kappa']:.2f}; all three agree on {100 * ver['evidence_type']['all_three_agree']:.0f}% of {ver['n_passed_coding']:,} items"],
    ["Decision model against the coders' majority", f"AUC = {jev['auc_vs_three_coder_majority']}; κ = {jev['at_threshold_0.5']['kappa_with_majority']:.2f} at a 0.5 threshold"],
    ["Audit of screened-out items", f"{aud['n_audited_found_includable']} of {aud['n_audited']} would have been included ({100 * aud['false_negative_rate']:.1f}%)"],
    ["Human validation", "None. All codes are model-assigned."],
], "plain")
doi_url = f"https://doi.org/{DOI}" if DOI else GH
cite = (f"{AUTHOR_CITE} ({YEAR}). Learning from Play (LfP) Corpus: Player self-reports of learning about history, mythology and culture from video games "
        f"(Version {V}) [Data set]. {'Zenodo. ' if DOI else ''}{doi_url}")
bibtex = (f"@dataset{{walton{YEAR}lfp,\n  author    = {{Walton, Devan}},\n  orcid     = {{{ORCID}}},\n  title     = {{Learning from Play (LfP) Corpus: Player self-reports of learning about history, mythology and culture from video games}},\n"
          f"  year      = {{{YEAR}}},\n  version   = {{{V}}},\n" + (f"  publisher = {{Zenodo}},\n  doi       = {{{DOI}}},\n" if DOI else "") + f"  url       = {{{doi_url}}}\n}}")
doi_badge = f'<a class="doi" href="{doi_url}">DOI {DOI}</a>' if DOI else ""

CSS = """
:root{--ink:#141414;--mute:#5c5a55;--rule:#141414;--hair:#d8d5cd;--paper:#faf9f6;--card:#fff;
--serif:"Newsreader","Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;
--sans:"Inter","Helvetica Neue",Helvetica,Arial,sans-serif;--mono:ui-monospace,"SF Mono",Consolas,monospace;color-scheme:light}
*{box-sizing:border-box}html{scroll-behavior:smooth;scroll-padding-top:76px}
body{margin:0;background:var(--paper);color:var(--ink);font:400 19px/1.6 var(--serif);-webkit-font-smoothing:antialiased;text-rendering:optimizeLegibility;font-optical-sizing:auto}
a{color:inherit;text-decoration-color:#9a968c;text-decoration-thickness:1px;text-underline-offset:3px;transition:text-decoration-color .15s}a:hover{text-decoration-color:var(--ink)}
p{margin:0 0 1em}h1,h2,h3{font-family:var(--serif);font-weight:500;margin:0;text-wrap:balance}
.wrap{max-width:1180px;margin:0 auto;padding:0 32px}.prose{max-width:680px}
nav{position:sticky;top:0;z-index:10;background:rgba(250,249,246,.92);backdrop-filter:saturate(1.4) blur(10px);border-bottom:1px solid var(--hair);font:500 13.5px/1 var(--sans)}
nav .wrap{display:flex;gap:26px;align-items:center;height:58px;overflow-x:auto;white-space:nowrap;scrollbar-width:none}
nav a{text-decoration:none;color:var(--mute)}nav a:hover{color:var(--ink)}
nav .brand{margin-right:auto;color:var(--ink);font:500 19px/1 var(--serif);letter-spacing:-.01em}
nav .gh{color:var(--ink);border:1px solid var(--ink);padding:8px 13px;border-radius:999px}nav .gh:hover{background:var(--ink);color:var(--paper)}
.hero{padding:76px 0 0}.hero .grid{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,.75fr);gap:64px;align-items:end}
.kicker{font:500 13px/1.3 var(--sans);letter-spacing:.12em;text-transform:uppercase;color:var(--mute);margin:0 0 26px}
h1{font-size:clamp(42px,6.1vw,80px);line-height:1.02;letter-spacing:-.028em;font-weight:400;margin-bottom:28px}h1 em{font-style:italic}
.lede{font-size:clamp(20px,1.75vw,23px);line-height:1.5;color:#2b2a27;margin-bottom:30px;max-width:640px}
.byline{font:400 14.5px/1.5 var(--sans);color:var(--mute);margin:0 0 30px}.byline b{color:var(--ink);font-weight:600}.byline .doi{margin-left:10px}
.btns{display:flex;gap:10px;flex-wrap:wrap}
.btn{font:500 15px/1 var(--sans);padding:15px 22px;border:1px solid var(--ink);border-radius:999px;text-decoration:none;transition:background .15s,color .15s}
.btn.solid{background:var(--ink);color:var(--paper)}.btn:hover{background:var(--ink);color:var(--paper)}.btn.solid:hover{background:transparent;color:var(--ink)}
.heroimg{margin:0}.heroimg img{width:100%;aspect-ratio:4/5;object-fit:cover;object-position:center 30%;display:block;filter:grayscale(1) contrast(1.08);border:1px solid var(--ink)}
.heroimg figcaption{font:400 12.5px/1.45 var(--sans);color:var(--mute);margin-top:10px}
.stats{display:grid;grid-template-columns:repeat(5,1fr);border-top:1px solid var(--rule);border-bottom:1px solid var(--rule);margin:64px 0 0;padding:0;list-style:none}
.stats li{padding:22px 0 20px}.stats li+li{border-left:1px solid var(--hair);padding-left:24px}
.stats b{display:block;font:400 38px/1.05 var(--serif);letter-spacing:-.02em;font-variant-numeric:lining-nums}.stats span{font:500 12px/1.4 var(--sans);letter-spacing:.1em;text-transform:uppercase;color:var(--mute)}
section{padding:104px 0 0}
.sechead{display:grid;grid-template-columns:220px minmax(0,1fr);gap:0 32px;border-top:1px solid var(--rule);padding-top:20px;margin-bottom:38px;align-items:start}
.eyebrow{font:500 12.5px/1.5 var(--sans);letter-spacing:.12em;text-transform:uppercase;color:var(--mute);margin:8px 0 0}.eyebrow span{color:var(--ink);margin-right:12px;font-variant-numeric:tabular-nums}
h2{font-size:clamp(32px,3.9vw,50px);line-height:1.06;letter-spacing:-.022em;font-weight:400;max-width:760px}
.body{margin-left:252px}.note{font-size:16px;color:var(--mute)}
.tiles{display:grid;grid-template-columns:repeat(4,1fr);gap:0;border-top:1px solid var(--hair)}
.tile{display:block;text-decoration:none;padding:28px 26px 26px 0;border-bottom:1px solid var(--hair)}.tile+.tile{border-left:1px solid var(--hair);padding-left:26px}
.tile b{display:block;font:400 clamp(48px,5vw,68px)/1 var(--serif);letter-spacing:-.035em;font-variant-numeric:lining-nums}
.tile b small{font:500 15px/1 var(--sans);letter-spacing:0;color:var(--mute);margin-left:10px}
.tile h3{font:600 15.5px/1.35 var(--sans);margin:18px 0 6px}.tile p{font-size:16.5px;line-height:1.45;color:#3a3935;margin:0 0 16px}
.tile span{font:500 12px/1 var(--sans);letter-spacing:.1em;text-transform:uppercase;color:var(--mute)}.tile:hover span{color:var(--ink)}.tile span::after{content:" →"}
.figs{display:grid;grid-template-columns:1fr 1fr;gap:72px 56px;align-items:start;margin-top:56px}
.fig{margin:0;min-width:0}.fig.wide{grid-column:1/-1}
.fignum{font:500 12px/1 var(--sans);letter-spacing:.12em;text-transform:uppercase;color:var(--mute);margin:0 0 10px}
.fig h3{font-size:27px;line-height:1.14;letter-spacing:-.014em;margin-bottom:10px}.fig .take{font-size:17.5px;line-height:1.5;color:#2f2e2b;margin-bottom:20px}
.plate{display:block;background:var(--card);border:1px solid var(--hair);padding:26px 24px;transition:border-color .15s}.plate:hover{border-color:var(--ink)}
.plate img{width:100%;height:auto;display:block}.fig.wide .plate img{max-width:900px;margin:0 auto}
.fig figcaption{font-size:14.5px;line-height:1.55;color:var(--mute);margin-top:14px}
details{margin-top:12px;font:400 14px/1.5 var(--sans)}summary{cursor:pointer;font:500 13px/1.4 var(--sans);color:var(--ink);list-style:none;display:inline-flex;gap:8px;align-items:center}
summary::-webkit-details-marker{display:none}summary::before{content:"+";font:400 17px/1 var(--sans);width:12px}details[open] summary::before{content:"–"}
.tablewrap{overflow-x:auto}table{border-collapse:collapse;width:100%;font:400 14.5px/1.45 var(--sans);margin:12px 0}
th{text-align:left;font-weight:600;font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--mute);border-bottom:1px solid var(--rule);padding:9px 16px 9px 0;vertical-align:bottom}
td{padding:10px 16px 10px 0;border-bottom:1px solid var(--hair);vertical-align:top}
table.num td:not(:first-child),table.num th:not(:first-child){text-align:right;font-variant-numeric:tabular-nums;padding-right:0;padding-left:16px}
table.files td:first-child{font:13px/1.5 var(--mono);white-space:nowrap}table.files td:last-child,table.files th:last-child{text-align:right;white-space:nowrap;padding-right:0}
.dl{margin:10px 0 0;display:flex;gap:18px;color:var(--mute);font-size:13px}
.examples{list-style:none;margin:36px 0 0;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:0 56px}
.examples li{border-top:1px solid var(--hair);padding:24px 0 20px}.examples .para{font-size:22px;line-height:1.38;letter-spacing:-.006em;margin-bottom:14px}
.examples .para::before{content:"“";}.examples .para::after{content:"”";}
.meta{font:400 13px/1.5 var(--sans);color:var(--mute);display:flex;flex-wrap:wrap;gap:2px 18px;margin:0}
.cards{display:grid;grid-template-columns:repeat(4,1fr);gap:44px 28px;margin-top:44px}
.card{margin:0}.card .frame{overflow:hidden;border:1px solid var(--ink);background:#eee}
.card img{width:100%;aspect-ratio:4/5;object-fit:cover;display:block;filter:grayscale(1) contrast(1.08);transition:filter .5s,transform .7s}
.card:hover img{filter:none;transform:scale(1.03)}
.card .count{font:400 13px/1 var(--sans);color:var(--mute);margin:16px 0 8px}.card .count b{font:400 26px/1 var(--serif);color:var(--ink);margin-right:6px;letter-spacing:-.01em}
.card h3{font-size:21px;line-height:1.2;letter-spacing:-.008em;margin-bottom:4px}.card p{margin:0}.card .games{font:400 14px/1.45 var(--sans);color:#3a3935}
.card .credit{font:400 12px/1.45 var(--sans);color:var(--mute);margin-top:10px}
.steps{counter-reset:s;list-style:none;padding:0;margin:0;display:grid;grid-template-columns:repeat(3,1fr);gap:0 44px}
.steps li{counter-increment:s;border-top:1px solid var(--hair);padding:20px 0 26px;font-size:17px;line-height:1.5;color:#3a3935}
.steps li::before{content:counter(s,decimal-leading-zero);display:block;font:500 12px/1 var(--sans);letter-spacing:.12em;color:var(--mute);margin-bottom:12px}
.steps b{display:block;font:500 22px/1.2 var(--serif);color:var(--ink);margin-bottom:6px;letter-spacing:-.01em}
.two{display:grid;grid-template-columns:1fr 1fr;gap:40px 64px;margin-top:64px}
.two h3{font:600 13px/1.4 var(--sans);letter-spacing:.1em;text-transform:uppercase;margin:0 0 4px}
.doclist{list-style:none;padding:0;margin:0}.doclist li{border-bottom:1px solid var(--hair);padding:13px 0}.doclist a{font-size:19px;display:block;text-decoration:none}.doclist a:hover{text-decoration:underline}
.doclist span{font:400 14.5px/1.45 var(--sans);color:var(--mute)}
.panel{border-top:1px solid var(--rule);padding-top:20px}.panel h3{font-size:26px;letter-spacing:-.012em;margin-bottom:16px}
.panel ul{list-style:none;margin:0;padding:0}.panel li{font-size:17.5px;line-height:1.5;padding:12px 0;border-top:1px solid var(--hair);color:#2f2e2b}.panel li:first-child{border-top:0;padding-top:0}
pre{font:13.5px/1.6 var(--mono);background:var(--card);padding:20px 22px;overflow-x:auto;border:1px solid var(--hair);white-space:pre-wrap;margin:24px 0 0}
.citeblock{font:400 20px/1.5 var(--serif);background:var(--card);border:1px solid var(--hair);padding:28px 30px;margin:0}
footer{border-top:1px solid var(--rule);margin-top:120px;padding:34px 0 70px;font:400 13.5px/1.65 var(--sans);color:var(--mute)}footer p{max-width:900px}
@media(max-width:980px){.hero .grid{grid-template-columns:1fr;gap:40px}.heroimg img{aspect-ratio:16/9}.sechead{grid-template-columns:1fr}.body{margin-left:0}.eyebrow{margin-bottom:14px}
.tiles{grid-template-columns:1fr 1fr}.tile:nth-child(3){border-left:0;padding-left:0}.cards{grid-template-columns:1fr 1fr}.figs,.two,.examples{grid-template-columns:1fr}.steps{grid-template-columns:1fr 1fr}
.stats{grid-template-columns:repeat(3,1fr)}.stats li:nth-child(4){border-left:0;padding-left:0}section{padding-top:76px}}
@media(max-width:600px){body{font-size:18px}.wrap{padding:0 20px}.tiles,.steps{grid-template-columns:1fr}.tile+.tile{border-left:0;padding-left:0}.cards{gap:32px 16px}.stats{grid-template-columns:1fr 1fr}
.stats li:nth-child(odd){border-left:0;padding-left:0}.stats li:nth-child(4){border-left:1px solid var(--hair);padding-left:24px}.hero{padding-top:48px}.plate{padding:16px 12px}.fig h3{font-size:24px}nav a:not(.brand):not(.gh){display:none}}
@media print{nav,.btns{display:none}body{background:#fff}}
"""

page = f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Learning from Play Corpus: what players say games taught them about history and myth</title>
<meta name="description" content="An open corpus of {N:,} public posts in which players describe learning about history, mythology and culture from video games, coded by three independent models.">
<meta name="author" content="{AUTHOR}">
<link rel="author" href="https://orcid.org/{ORCID}">
<meta property="og:title" content="Learning from Play Corpus">
<meta property="og:description" content="{N:,} first-hand accounts of learning history and myth from video games, with codes, figures and open data.">
<meta property="og:image" content="{SITE}assets/img/greece.jpg">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;1,6..72,400&display=swap" rel="stylesheet">
<link rel="stylesheet" href="assets/site.css">
</head>
<body>
<nav><div class="wrap"><a class="brand" href="#top">Learning from Play</a><a href="#findings">Findings</a><a href="#games">Games</a><a href="#corpus">Corpus</a><a href="#method">Method</a><a href="#data">Data</a><a href="#terms">Terms</a><a href="#cite">Cite</a><a class="gh" href="{GH}">GitHub</a></div></nav>

<header class="hero" id="top"><div class="wrap">
<div class="grid"><div>
<p class="kicker">Open research corpus · Version {V}</p>
<h1>What players say games taught them about <em>history and myth</em></h1>
<p class="lede">{N:,} public posts from Reddit, YouTube, X and TikTok in which players describe learning about real history, mythology or culture from a video game, or being prepared by one for later learning. Each is coded for what was learned, which game is credited, and how firmly the text supports the claim.</p>
<p class="byline">By <b>{AUTHOR}</b> · <a href="https://orcid.org/{ORCID}">ORCID {ORCID}</a> · {S['generated_at'][:4]}{doi_badge}</p>
<div class="btns"><a class="btn solid" href="release/full/{STEM}_full.csv">Download the corpus · {size(f"release/full/{STEM}_full.csv")}</a><a class="btn" href="#findings">See the findings</a><a class="btn" href="{GH}/blob/main/docs/CODEBOOK.md">Codebook</a></div>
</div>
<figure class="heroimg"><img src="assets/img/greece.jpg" alt="Achilles and Ajax playing a board game, on a black-figure amphora by Exekias"><figcaption>Two heroes at a board game. Achilles and Ajax on an amphora by Exekias, about 530 BC. <a href="{e(CR['greece']['source'])}">Wikimedia Commons</a>, public domain.</figcaption></figure>
</div>
<ul class="stats">{"".join(f"<li><b>{a}</b><span>{b}</span></li>" for a, b in stats)}</ul>
</div></header>

<section id="findings"><div class="wrap">{head(1, "Findings", "What the accounts show")}
<div class="tiles">{tiles}</div>
<div class="body prose" style="margin-top:44px"><p>Eight figures follow, each with one finding. Figures carry the pattern and tables carry the numbers: open the line under any figure for the exact values. The shares describe how players tell these stories in this corpus. They are not estimates of how often players learn from games, because the items were found by keyword search, and they do not show cause.</p></div>
<div class="figs">{findings}</div>
</div></section>

<section id="games"><div class="wrap">{head(2, "Games and their sources", "The pasts these games send players to")}
<div class="body prose"><p>Players in the corpus credit several hundred games. Eight clusters are shown here with the number of accounts that credit them. The pictures are of the history and myth the games draw on, from public-domain collections. No game artwork is reproduced.</p></div>
<div class="cards">{"".join(cards)}</div>
</div></section>

<section id="corpus"><div class="wrap">{head(3, "The corpus", "First-hand accounts, one row each")}
<div class="body prose"><p>An item is a single post, comment, video caption or tweet. It is in the corpus because at least two of three independent model coders judged that the author reports learning from a game, and because a second round of three model verifiers found that claim supported by the text. Every item carries about twenty codes, among them the kind of learning, the game credited, the features of the game the author points to, what the author did next, and any link to school or university.</p>
<p>The four items below are the corpus's own one-sentence paraphrases. The posts themselves are in the full-text tier.</p></div>
<ul class="examples">{"".join(examples)}</ul>
</div></section>

<section id="method"><div class="wrap">{head(4, "Method", "How an item earns its place")}
<ol class="steps">
<li><b>Search and harvest</b>Queries about learning from named games were run on four platforms, and whole comment threads were collected around the results.</li>
<li><b>Screen</b>Items with no learning or game wording were dropped by rule, and a small model screened the remaining {S['n_candidates']:,} candidates.</li>
<li><b>Code three times</b>Three models from three developers coded every screened item independently. An item is included when at least two include it.</li>
<li><b>Verify the evidence</b>Three verifiers re-read each included item and labelled how the text supports the claim. Items that two found unsupported were removed.</li>
<li><b>Check with a fourth judge</b>A separate decision model scored every item. Its score is released as a column, and it helped remove {S['stage_counts']['excluded_combined_dissent']} contested items.</li>
<li><b>De-identify</b>Handles, links, e-mail addresses and phone numbers were replaced with tokens, ids were hashed, and items by possible minors were removed.</li>
</ol>
<div class="figs">{build_figs}</div>
<div class="two"><div><h3>Agreement</h3>{rel}</div>
<div><h3>Documents</h3><ul class="doclist">{docs}</ul></div></div>
</div></section>

<section id="data"><div class="wrap">{head(5, "Data", "Download")}
<div class="body prose"><p>The corpus comes in two tiers. The full-text tier has what each author wrote, in the <code>text</code> column, with links, handles and e-mail addresses replaced by tokens. The codes-only tier has the same items and codes with a paraphrase in place of the text, for uses that do not need the wording.</p></div>
<div style="margin-top:28px">{files}</div>
<pre>import pandas as pd
lfp = pd.read_csv("{SITE}release/full/{STEM}_full.csv")
school = lfp[lfp.learning_dimensions.str.contains("formal_education_link", na=False)]
school.games.str.split("|").explode().value_counts().head()</pre>
</div></section>

<section id="terms"><div class="wrap">{head(6, "Terms and limits", "Before you use it")}
<div class="two" style="margin-top:0"><div class="panel"><h3>Terms of use for the text</h3><ul>
<li>Use the verbatim text for research and teaching only.</li>
<li>Do not try to identify, profile or contact authors.</li>
<li>Do not quote items verbatim in publications. A verbatim quote can be found with a search engine. Paraphrase instead.</li>
<li>Authors and platforms can have an item removed by <a href="{GH}/issues">opening an issue</a>. No reason is needed.</li></ul></div>
<div class="panel"><h3>What the corpus cannot tell you</h3><ul>
<li>All codes are assigned by models. No human coder has validated them.</li>
<li>Items were found by keyword search, so the corpus over-represents people who say they learned and cannot show how common that is.</li>
<li>These are self-reports. The corpus does not measure what anyone actually knows.</li>
<li>{S['release_drops']['full_text_withheld_pii']} items with self-identifying details have their text withheld, and {S['release_drops']['possible_minor_removed']} items by possible minors were removed.</li></ul></div></div>
</div></section>

<section id="cite"><div class="wrap">{head(7, "Cite", "How to cite the corpus")}
<p class="citeblock">{e(cite)}</p>
<p class="note" style="margin-top:14px">Author ORCID: <a href="https://orcid.org/{ORCID}">https://orcid.org/{ORCID}</a></p>
<details><summary>BibTeX</summary><pre>{e(bibtex)}</pre></details>
<p class="note" style="margin-top:22px">Codes, paraphrases, figures and documentation are licensed CC BY 4.0, and the scripts MIT. The text of each post remains the work of its author.</p>
</div></section>

<footer><div class="wrap"><p>Learning from Play Corpus, version {V}, by {AUTHOR}. Built {S['generated_at'][:10]}. Page, figures and data are generated by the scripts in the <a href="{GH}">repository</a>.</p>
<p>Images: {" ".join(f'{e(h)}: <a href="{e(CR[s]["source"])}">{e(CR[s]["artist"].split(".")[0][:40] or "unknown")}</a> ({e(CR[s]["license"])}).' for s, h, *_ in CARDS)} All from Wikimedia Commons, shown in greyscale.</p></div></footer>
</body></html>
"""
(ROOT / "assets").mkdir(exist_ok=True)
(ROOT / "assets" / "site.css").write_text(CSS.strip() + "\n", encoding="utf-8")
(ROOT / "index.html").write_text(page, encoding="utf-8")
(ROOT / ".nojekyll").write_text("", encoding="utf-8")
print("site written:", len(page) // 1024, "KB index.html")
