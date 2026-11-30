#!/usr/bin/env python3
"""
Analysis for the Indonesia Nickel Smelter Database.

Reads data/indonesia_nickel_smelters.csv, writes tables to outputs/ and
charts to charts/. All capacity aggregation is done ONLY on the contained-Ni
basis (capacity_ni_tpa); product-tonnage figures are reported separately and
never mixed in. Coverage (how many rows publish a Ni-basis figure) is always
reported next to any Ni total.
"""
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

BASE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(BASE, "data", "indonesia_nickel_smelters.csv")
OUT = os.path.join(BASE, "outputs")
CH = os.path.join(BASE, "charts")
os.makedirs(OUT, exist_ok=True)
os.makedirs(CH, exist_ok=True)

plt.rcParams.update({"figure.dpi": 130, "font.size": 10,
                     "axes.edgecolor": "#666666", "axes.labelcolor": "#222222"})
C_OP = "#c2571b"      # ember orange - operating
C_PIPE = "#2e6da4"    # steel blue - pipeline
C_DEAD = "#8a8a8a"    # grey - stopped/cancelled
C_HPAL = "#1b7a4d"    # green - HPAL
C_RKEF = "#c2571b"


def status_group(s):
    if s.startswith("Operating"):
        return "Operating"
    if s in ("Stopped", "Suspended", "Cancelled"):
        return "Stopped / Suspended / Cancelled"
    return s  # Commissioning, Construction, Announced


def origin_bucket(o):
    if o.startswith("China"):
        return "China-led"
    if o.startswith("Indonesia"):
        return "Indonesia"
    if o.startswith("Mixed"):
        return "Mixed / JV"
    return "Other / n.a."


def tech_group(t):
    return "HPAL" if t == "HPAL" else "Pyrometallurgy"


df = pd.read_csv(DATA)
df["status_group"] = df["status"].map(status_group)
df["origin_bucket"] = df["investor_origin"].map(origin_bucket)
df["tech_group"] = df["technology"].map(tech_group)
df["capacity_ni_tpa"] = pd.to_numeric(df["capacity_ni_tpa"], errors="coerce")
df["capacity_product_tpa"] = pd.to_numeric(df["capacity_product_tpa"], errors="coerce")

N = len(df)
op = df[df["status_group"] == "Operating"]
pipe = df[df["status_group"].isin(["Construction", "Announced", "Commissioning"])]
dead = df[df["status_group"] == "Stopped / Suspended / Cancelled"]

F = []  # findings lines


def line(s=""):
    F.append(s)
    print(s)


line(f"Dataset rows: {N}")
line(f"Operating (incl. partial/ramping): {len(op)} | Commissioning: "
     f"{(df['status_group'] == 'Commissioning').sum()} | Construction: "
     f"{(df['status_group'] == 'Construction').sum()} | Announced: "
     f"{(df['status_group'] == 'Announced').sum()} | Stopped/Suspended/Cancelled: {len(dead)}")
line()

# ---------- counts ----------
by_status = df["status_group"].value_counts()
by_status.to_csv(os.path.join(OUT, "plants_by_status.csv"), header=["plants"])
by_tech = pd.crosstab(df["technology"], df["status_group"])
by_tech.to_csv(os.path.join(OUT, "plants_by_technology_status.csv"))
by_prov = df["province"].value_counts()
by_prov.to_csv(os.path.join(OUT, "plants_by_province.csv"), header=["plants"])
by_prod = df["product"].value_counts()
by_prod.to_csv(os.path.join(OUT, "plants_by_product.csv"), header=["plants"])

line("Plants by technology:")
for t, c in df["technology"].value_counts().items():
    line(f"  {t}: {c}")
line()
line("Plants by province (top):")
for p, c in by_prov.head(6).items():
    line(f"  {p}: {c}")
line()

# ---------- Ni-basis capacity ----------
ni = df.dropna(subset=["capacity_ni_tpa"])
line(f"Ni-basis capacity published for {len(ni)} of {N} rows "
     f"({len(ni) / N:.0%}); product-basis for {df['capacity_product_tpa'].notna().sum()} rows.")
op_ni = op.dropna(subset=["capacity_ni_tpa"])
op_ni_total = op_ni["capacity_ni_tpa"].sum()
line(f"Operating Ni-basis nameplate (rows with Ni figures, n={len(op_ni)} of {len(op)} operating): "
     f"{op_ni_total:,.0f} t Ni/yr")
for tg in ["Pyrometallurgy", "HPAL"]:
    sub = op_ni[op_ni["tech_group"] == tg]
    line(f"  Operating {tg}: {sub['capacity_ni_tpa'].sum():,.0f} t Ni/yr (n={len(sub)})")
pipe_ni = pipe.dropna(subset=["capacity_ni_tpa"])
line(f"Pipeline (commissioning+construction+announced) Ni-basis nameplate: "
     f"{pipe_ni['capacity_ni_tpa'].sum():,.0f} t Ni/yr (n={len(pipe_ni)} of {len(pipe)})")
op_ni.groupby("tech_group")["capacity_ni_tpa"].agg(["sum", "count"]).to_csv(
    os.path.join(OUT, "ni_capacity_operating_by_technology.csv"))
df.groupby(["status_group"]).agg(plants=("smelter_id", "count"),
                                 ni_capacity_tpa=("capacity_ni_tpa", "sum"),
                                 ni_rows=("capacity_ni_tpa", "count")).to_csv(
    os.path.join(OUT, "ni_capacity_by_status.csv"))
line()

# product-basis totals for pyro (never mixed with Ni)
prod = df[df["capacity_product_tpa"].notna()]
line(f"Product-basis nameplate (gross tonnes, NOT Ni content): "
     f"{prod['capacity_product_tpa'].sum():,.0f} t product/yr across {len(prod)} rows, of which "
     f"operating {op['capacity_product_tpa'].sum():,.0f} t/yr.")
prod[["smelter_id", "company_pt", "product", "capacity_product_tpa"]].to_csv(
    os.path.join(OUT, "product_capacity_rows.csv"), index=False)
line()

# ---------- origin ----------
op_origin = op_ni.groupby("origin_bucket")["capacity_ni_tpa"].agg(["sum", "count"])
op_origin.to_csv(os.path.join(OUT, "ni_capacity_operating_by_origin.csv"))
line("Operating Ni-basis capacity by investor origin:")
for b, r in op_origin.sort_values("sum", ascending=False).iterrows():
    line(f"  {b}: {r['sum']:,.0f} t Ni/yr ({int(r['count'])} plants)")
line()

# ---------- groups ----------
grp = op_ni.copy()
grp["group_short"] = grp["group_owner"].str.slice(0, 42)
top_plants = op_ni.sort_values("capacity_ni_tpa", ascending=False).head(12)
top_plants[["smelter_id", "company_pt", "technology", "product",
            "capacity_ni_tpa", "province"]].to_csv(
    os.path.join(OUT, "top_plants_ni_capacity.csv"), index=False)
line("Largest operating plants (Ni basis):")
for _, r in top_plants.head(8).iterrows():
    line(f"  {r['company_pt']}: {r['capacity_ni_tpa']:,.0f} t Ni/yr ({r['technology']}, {r['product']})")
line()

# ---------- timeline ----------
tl = op_ni.dropna(subset=["start_year"]).sort_values("start_year")
tl = tl.assign(cum_ni=tl["capacity_ni_tpa"].cumsum())
tl[["start_year", "company_pt", "capacity_ni_tpa", "cum_ni"]].to_csv(
    os.path.join(OUT, "cumulative_ni_capacity.csv"), index=False)
if len(tl):
    line(f"Cumulative operating Ni-basis nameplate: {tl['cum_ni'].iloc[-1]:,.0f} t Ni/yr "
         f"by {int(tl['start_year'].iloc[-1])} (rows with both Ni figure and start year, n={len(tl)}).")
line()

# ---------- HPAL story ----------
hpal_op = op[op["tech_group"] == "HPAL"]
line(f"HPAL operating plants: {len(hpal_op)} "
     f"({', '.join(sorted(hpal_op['smelter_id']))}); Ni-basis total "
     f"{hpal_op['capacity_ni_tpa'].sum():,.0f} t Ni/yr.")
line(f"HPAL share of operating Ni-basis capacity: "
     f"{hpal_op['capacity_ni_tpa'].sum() / op_ni_total:.1%}")
line()

# ---------- benchmarks ----------
bench = pd.DataFrame([
    ("This dataset (verified plant rows)", len(op) + (df['status_group'] == 'Commissioning').sum(), "Bottom-up, per-plant, Nov 2026"),
    ("Kemenperin, IUI licence holders (Mar 2024)", 44, "Counts only IUI-licensed smelters"),
    ("ESDM via press (early 2025)", 54, "Of 190 total projects"),
    ("Univ. of Maryland CGS dataset (Dec 2025)", 59, "Verified operational, academic dataset"),
    ("Petromindo Nickel Map (2025)", 64, "Industry publication"),
    ("ESDM, Wamen Yuliot (Dec 2025)", 79, "Official count of smelter units"),
], columns=["source", "operating_smelters", "basis"])
bench.to_csv(os.path.join(OUT, "benchmark_counts.csv"), index=False)
line("Benchmark operating counts: this dataset "
     f"{len(op) + (df['status_group'] == 'Commissioning').sum()} vs Kemenperin 44 (2024), "
     "ESDM 54 (early 2025), CGS 59, Petromindo 64, ESDM 79 (Dec 2025).")
line("FINI benchmark: installed capacity 2.8 Mt Ni/yr (2.3 RKEF + 0.5 HPAL), Jan 2026. "
     "This dataset's bottom-up Ni-basis operating total is a FLOOR: the largest Chinese "
     "NPI plants publish gross product tonnes, not Ni content, so their Ni capacity is "
     "not in the Ni-basis sum.")
line("USGS MCS 2026: Indonesia mine production 2.60 Mt Ni (2025e) = 66.7% of world; "
     "reserves 62 Mt Ni, largest in the world.")

with open(os.path.join(OUT, "findings.md"), "w", encoding="utf-8") as f:
    f.write("# Key findings (generated by analysis.py)\n\n" + "\n".join(F) + "\n")

# ================= CHARTS =================
def save(fig, name):
    fig.tight_layout()
    fig.savefig(os.path.join(CH, name), bbox_inches="tight")
    plt.close(fig)
    print("chart:", name)


# 1 status
fig, ax = plt.subplots(figsize=(7.2, 3.4))
order = ["Operating", "Construction", "Announced", "Commissioning", "Stopped / Suspended / Cancelled"]
vals = [by_status.get(o, 0) for o in order]
cols = [C_OP, C_PIPE, "#7fb3d5", "#f0b429", C_DEAD]
ax.barh(order[::-1], vals[::-1], color=cols[::-1])
for i, v in enumerate(vals[::-1]):
    ax.text(v + 0.4, i, str(v), va="center")
ax.set_xlabel("Plants / projects")
ax.set_title("Indonesia nickel smelters in this dataset, by status (n=51)")
save(fig, "plants_by_status.png")

# 2 technology x status stacked
fig, ax = plt.subplots(figsize=(7.2, 3.8))
techs = ["RKEF", "RKEF + Converter", "Blast Furnace", "Pyrometallurgy (unspecified)", "HPAL"]
ct = pd.crosstab(df["technology"], df["status_group"]).reindex(techs).fillna(0)
x = np.arange(len(techs))
bottom = np.zeros(len(techs))
for sg, col in [("Operating", C_OP), ("Commissioning", "#f0b429"), ("Construction", C_PIPE),
                ("Announced", "#7fb3d5"), ("Stopped / Suspended / Cancelled", C_DEAD)]:
    v = ct.get(sg, pd.Series(0, index=techs)).values
    ax.bar(x, v, bottom=bottom, label=sg, color=col)
    bottom += v
ax.set_xticks(x, ["RKEF", "RKEF +\nConverter", "Blast\nFurnace", "Pyro\n(unspec.)", "HPAL"])
ax.set_ylabel("Plants / projects")
ax.legend(fontsize=8, loc="upper left")
ax.set_title("Technology split: pyrometallurgy is built, HPAL is the pipeline")
save(fig, "plants_by_technology_status.png")

# 3 Ni capacity operating vs pipeline by tech group
fig, ax = plt.subplots(figsize=(7.2, 3.8))
cats = ["Pyrometallurgy", "HPAL"]
opv = [op_ni[op_ni["tech_group"] == c]["capacity_ni_tpa"].sum() / 1000 for c in cats]
piv = [pipe_ni[pipe_ni["tech_group"] == c]["capacity_ni_tpa"].sum() / 1000 for c in cats]
x = np.arange(len(cats))
ax.bar(x - 0.2, opv, width=0.4, label="Operating", color=C_OP)
ax.bar(x + 0.2, piv, width=0.4, label="Pipeline (construction + announced + commissioning)", color=C_PIPE)
for xi, v in zip(x - 0.2, opv):
    ax.text(xi, v + 12, f"{v:,.0f}", ha="center")
for xi, v in zip(x + 0.2, piv):
    ax.text(xi, v + 12, f"{v:,.0f}", ha="center")
ax.set_xticks(x, cats)
ax.set_ylabel("Nameplate capacity, thousand t Ni / yr")
ax.set_title("Ni-basis capacity: operating vs pipeline (only rows publishing Ni figures)")
ax.legend(fontsize=8)
save(fig, "ni_capacity_by_technology.png")

# 4 province
fig, ax = plt.subplots(figsize=(7.2, 3.6))
pv = by_prov.sort_values()
ax.barh(pv.index, pv.values, color=C_PIPE)
for i, v in enumerate(pv.values):
    ax.text(v + 0.3, i, str(v), va="center")
ax.set_xlabel("Plants / projects")
ax.set_title("Two provinces host almost everything: North Maluku and Central Sulawesi")
save(fig, "plants_by_province.png")

# 5 origin
fig, ax = plt.subplots(figsize=(7.2, 3.6))
oo = op_origin.sort_values("sum")
ax.barh(oo.index, oo["sum"] / 1000, color=C_HPAL)
for i, v in enumerate(oo["sum"] / 1000):
    ax.text(v + 8, i, f"{v:,.0f}", va="center")
ax.set_xlabel("Operating nameplate, thousand t Ni / yr")
ax.set_title("Operating Ni-basis capacity by investor origin")
save(fig, "ni_capacity_by_origin.png")

# 6 cumulative timeline
fig, ax = plt.subplots(figsize=(7.2, 3.8))
if len(tl):
    yrs = tl["start_year"].astype(int)
    ax.fill_between(yrs, tl["cum_ni"] / 1000, step="post", color=C_OP, alpha=0.25)
    ax.plot(yrs, tl["cum_ni"] / 1000, drawstyle="steps-post", color=C_OP, lw=2)
    ax.scatter(yrs, tl["cum_ni"] / 1000, s=14, color=C_OP)
ax.set_ylabel("Cumulative nameplate, thousand t Ni / yr")
ax.set_xlabel("Start year")
ax.set_title("The build-out is recent: cumulative operating Ni-basis capacity by start year")
save(fig, "cumulative_ni_capacity.png")

# 7 top plants
fig, ax = plt.subplots(figsize=(7.2, 4.4))
tp = top_plants.sort_values("capacity_ni_tpa")
labels = [f"{r.company_pt.replace('PT ', '')} ({r.technology})" for r in tp.itertuples()]
ax.barh(labels, tp["capacity_ni_tpa"] / 1000,
        color=[C_HPAL if t == "HPAL" else C_RKEF for t in tp["technology"]])
for i, v in enumerate(tp["capacity_ni_tpa"] / 1000):
    ax.text(v + 3, i, f"{v:,.0f}", va="center")
ax.set_xlabel("Nameplate capacity, thousand t Ni / yr")
ax.set_title("Largest operating plants on a contained-Ni basis (orange = pyro, green = HPAL)")
save(fig, "top_plants_ni_capacity.png")

# 8 benchmark counts
fig, ax = plt.subplots(figsize=(7.2, 3.8))
b = bench.sort_values("operating_smelters")
ax.barh(b["source"], b["operating_smelters"],
        color=[C_OP if "This dataset" in s else C_DEAD for s in b["source"]])
for i, v in enumerate(b["operating_smelters"]):
    ax.text(v + 1, i, str(v), va="center")
ax.set_xlabel("Smelters counted as operating")
ax.set_title("Why official counts disagree: the count depends on the counting rule")
save(fig, "benchmark_counts.png")

print("\nDone. Outputs in outputs/, charts in charts/.")
