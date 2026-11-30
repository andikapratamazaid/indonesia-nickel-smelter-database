#!/usr/bin/env python3
"""Builds notebooks/indonesia_nickel_smelter_database.ipynb (unexecuted).
Run analysis.py first for the standalone charts/outputs; the notebook
reproduces the same analysis inline and is executed separately."""
import json
import os

BASE = os.path.dirname(os.path.abspath(__file__))


def md(src):
    return {"cell_type": "markdown", "metadata": {}, "source": src.splitlines(True)}


def code(src):
    return {"cell_type": "code", "execution_count": None, "metadata": {},
            "outputs": [], "source": src.splitlines(True)}


cells = [
    md("# Indonesia Nickel Smelter Database\n"
       "\n"
       "A plant-level, source-verified database of Indonesia's nickel smelters, built entirely from public sources: company and stock-exchange disclosures, ESDM and Kemenperin statements, USGS publications, and reputable trade press. Status as of late November 2026.\n"
       "\n"
       "Indonesia refines more nickel than any other country (USGS estimates 66.7% of world mine production in 2025), yet there is no free, plant-level public database of its smelters. Commercial databases (SMM, Fastmarkets, Wood Mackenzie) sell exactly this. This project rebuilds an open version and analyses it.\n"
       "\n"
       "**The one rule that shapes everything below:** capacity is published on two different bases, tonnes of *product* and tonnes of *contained nickel*, and Indonesian sources mix them freely. This dataset keeps them in separate columns and only ever aggregates the contained-Ni basis."),
    code("import glob\n"
         "import numpy as np\n"
         "import pandas as pd\n"
         "import matplotlib.pyplot as plt\n"
         "\n"
         "pd.set_option('display.width', 200)\n"
         "plt.rcParams.update({'figure.dpi': 110, 'font.size': 10})\n"
         "\n"
         "def find_file(name, local):\n"
         "    hits = sorted(glob.glob(f'/kaggle/input/**/{name}', recursive=True))\n"
         "    if hits:\n"
         "        return hits[0]\n"
         "    for base in ['.', '..', '../..']:\n"
         "        hits = sorted(glob.glob(f'{base}/**/{name}', recursive=True))\n"
         "        if hits:\n"
         "            return hits[0]\n"
         "    return local\n"
         "\n"
         "PATH = find_file('indonesia_nickel_smelters.csv', 'data/indonesia_nickel_smelters.csv')\n"
         "print('Dataset file:', PATH)\n"
         "df = pd.read_csv(PATH)\n"
         "print('rows:', len(df), '| columns:', len(df.columns))\n"
         "df.head(3)"),
    md("## 1. What is in the dataset\n"
       "\n"
       "51 plants and projects: 27 pyrometallurgical and 24 HPAL. Each row carries the legal owner, controlling group, investor origin, location and industrial park, technology, product, nameplate capacity on both published bases, start year, status, sources, a confidence grade, and notes recording every material conflict between sources."),
    code("def status_group(s):\n"
         "    if s.startswith('Operating'):\n"
         "        return 'Operating'\n"
         "    if s in ('Stopped', 'Suspended', 'Cancelled'):\n"
         "        return 'Stopped / Suspended / Cancelled'\n"
         "    return s\n"
         "\n"
         "df['status_group'] = df['status'].map(status_group)\n"
         "df['tech_group'] = np.where(df['technology'] == 'HPAL', 'HPAL', 'Pyrometallurgy')\n"
         "df['capacity_ni_tpa'] = pd.to_numeric(df['capacity_ni_tpa'], errors='coerce')\n"
         "df['capacity_product_tpa'] = pd.to_numeric(df['capacity_product_tpa'], errors='coerce')\n"
         "\n"
         "display(df['status_group'].value_counts().rename('plants'))\n"
         "display(pd.crosstab(df['technology'], df['status_group']))"),
    code("counts = df['status_group'].value_counts()\n"
         "order = ['Operating', 'Construction', 'Announced', 'Commissioning', 'Stopped / Suspended / Cancelled']\n"
         "cols = ['#c2571b', '#2e6da4', '#7fb3d5', '#f0b429', '#8a8a8a']\n"
         "fig, ax = plt.subplots(figsize=(7.2, 3.2))\n"
         "ax.barh(order[::-1], [counts.get(o, 0) for o in order][::-1], color=cols[::-1])\n"
         "ax.set_xlabel('Plants / projects')\n"
         "ax.set_title('Dataset composition by status (n=51)')\n"
         "plt.tight_layout(); plt.show()"),
    md("## 2. Geography: two provinces host almost everything\n"
       "\n"
       "North Maluku (Obi Island and Weda Bay) and Central Sulawesi (Morowali) dominate. Southeast Sulawesi (Konawe, Pomalaa, Kolaka) is third. Only one plant in the dataset sits outside Sulawesi and Maluku: PT Kalimantan Ferro Industry in East Kalimantan."),
    code("pv = df['province'].value_counts().sort_values()\n"
         "fig, ax = plt.subplots(figsize=(7.2, 3.4))\n"
         "ax.barh(pv.index, pv.values, color='#2e6da4')\n"
         "ax.set_xlabel('Plants / projects')\n"
         "ax.set_title('Plants by province')\n"
         "plt.tight_layout(); plt.show()\n"
         "display(df['industrial_park'].value_counts().rename('plants'))"),
    md("## 3. Capacity on a contained-Ni basis\n"
       "\n"
       "Only 34 of 51 rows publish a contained-Ni capacity. Every total below is therefore a **floor**, and the coverage count is printed next to it. The gap is structural: the largest Chinese NPI plants (Gunbuster, Obsidian, Tsingshan's IMIP plants) publish gross product tonnage, 7.08 million t/yr of product across the operating product-basis rows, and their Ni content is not in the Ni-basis sum."),
    code("op = df[df['status_group'] == 'Operating']\n"
         "pipe = df[df['status_group'].isin(['Construction', 'Announced', 'Commissioning'])]\n"
         "op_ni = op.dropna(subset=['capacity_ni_tpa'])\n"
         "print(f\"Ni-basis coverage: {df['capacity_ni_tpa'].notna().sum()} of {len(df)} rows\")\n"
         "print(f\"Operating Ni-basis nameplate: {op_ni['capacity_ni_tpa'].sum():,.0f} t Ni/yr (n={len(op_ni)} of {len(op)} operating)\")\n"
         "display(op_ni.groupby('tech_group')['capacity_ni_tpa'].agg(['sum', 'count']))\n"
         "print(f\"Pipeline Ni-basis nameplate: {pipe['capacity_ni_tpa'].sum():,.0f} t Ni/yr\")\n"
         "print(f\"Operating product-basis nameplate (gross, NOT Ni): {op['capacity_product_tpa'].sum():,.0f} t product/yr\")"),
    code("cats = ['Pyrometallurgy', 'HPAL']\n"
         "opv = [op_ni[op_ni['tech_group'] == c]['capacity_ni_tpa'].sum() / 1000 for c in cats]\n"
         "piv = [pipe.dropna(subset=['capacity_ni_tpa']).query('tech_group == @c')['capacity_ni_tpa'].sum() / 1000 for c in cats]\n"
         "x = np.arange(len(cats))\n"
         "fig, ax = plt.subplots(figsize=(7.2, 3.6))\n"
         "ax.bar(x - 0.2, opv, width=0.4, label='Operating', color='#c2571b')\n"
         "ax.bar(x + 0.2, piv, width=0.4, label='Pipeline', color='#2e6da4')\n"
         "ax.set_xticks(x, cats); ax.set_ylabel('Thousand t Ni / yr')\n"
         "ax.set_title('Ni-basis capacity: operating vs pipeline')\n"
         "ax.legend(); plt.tight_layout(); plt.show()"),
    md("**Reading the chart:** HPAL is 47% of operating Ni-basis capacity and almost the entire growth story. FINI (the Indonesian nickel industry forum) puts total installed capacity at 2.8 Mt Ni/yr (2.3 RKEF + 0.5 HPAL); this dataset's HPAL total, 544,000 t Ni/yr across 9 operating plants, lands right on FINI's HPAL figure, while the pyrometallurgy total is understated for the product-tonnage reason above."),
    md("## 4. Who owns the capacity\n"
       "\n"
       "On a Ni basis, mixed joint ventures hold the largest share of operating capacity, ahead of purely Indonesian and purely China-led plants. The Tsingshan ecosystem (directly, via Shanghai Decent, and via park tenancy at IMIP and IWIP) touches more rows than any other single group, but much of its tonnage is published only as product weight."),
    code("def origin_bucket(o):\n"
         "    if o.startswith('China'): return 'China-led'\n"
         "    if o.startswith('Indonesia'): return 'Indonesia'\n"
         "    if o.startswith('Mixed'): return 'Mixed / JV'\n"
         "    return 'Other / n.a.'\n"
         "\n"
         "df['origin_bucket'] = df['investor_origin'].map(origin_bucket)\n"
         "op_ni2 = op.dropna(subset=['capacity_ni_tpa']).copy()\n"
         "op_ni2['origin_bucket'] = op_ni2['investor_origin'].map(origin_bucket)\n"
         "oo = op_ni2.groupby('origin_bucket')['capacity_ni_tpa'].agg(['sum', 'count']).sort_values('sum')\n"
         "display(oo)\n"
         "fig, ax = plt.subplots(figsize=(7.2, 3.2))\n"
         "ax.barh(oo.index, oo['sum'] / 1000, color='#1b7a4d')\n"
         "ax.set_xlabel('Operating nameplate, thousand t Ni / yr')\n"
         "ax.set_title('Operating Ni-basis capacity by investor origin')\n"
         "plt.tight_layout(); plt.show()"),
    md("## 5. The build-out is very recent\n"
       "\n"
       "Before Vale (1978) and Antam (1976), nothing. The saprolite RKEF wave follows the 2014 and 2020 ore export bans; the HPAL wave for battery materials starts with HPL in 2021 and accelerates sharply from 2023."),
    code("tl = op_ni.dropna(subset=['start_year']).sort_values('start_year')\n"
         "tl = tl.assign(cum_ni=tl['capacity_ni_tpa'].cumsum())\n"
         "fig, ax = plt.subplots(figsize=(7.2, 3.6))\n"
         "ax.fill_between(tl['start_year'], tl['cum_ni'] / 1000, step='post', color='#c2571b', alpha=0.25)\n"
         "ax.plot(tl['start_year'], tl['cum_ni'] / 1000, drawstyle='steps-post', color='#c2571b', lw=2)\n"
         "ax.set_ylabel('Cumulative, thousand t Ni / yr'); ax.set_xlabel('Start year')\n"
         "ax.set_title('Cumulative operating Ni-basis capacity by start year')\n"
         "plt.tight_layout(); plt.show()\n"
         "display(tl[['start_year', 'company_pt', 'technology', 'capacity_ni_tpa', 'cum_ni']])"),
    md("## 6. Largest operating plants (contained-Ni basis)"),
    code("top = op_ni.sort_values('capacity_ni_tpa', ascending=False).head(12)\n"
         "display(top[['company_pt', 'technology', 'product', 'capacity_ni_tpa', 'province']].reset_index(drop=True))\n"
         "tp = top.sort_values('capacity_ni_tpa')\n"
         "fig, ax = plt.subplots(figsize=(7.2, 4.2))\n"
         "ax.barh([c.replace('PT ', '') for c in tp['company_pt']], tp['capacity_ni_tpa'] / 1000,\n"
         "        color=['#1b7a4d' if t == 'HPAL' else '#c2571b' for t in tp['technology']])\n"
         "ax.set_xlabel('Thousand t Ni / yr')\n"
         "ax.set_title('Largest operating plants, Ni basis (orange = pyro, green = HPAL)')\n"
         "plt.tight_layout(); plt.show()"),
    md("## 7. Why the official counts disagree\n"
       "\n"
       "This dataset verifies 31 operating plants plus 1 commissioning. ESDM's December 2025 count says 79 units operating. Both can be true: ministries count units, lines, and integrated facilities under different licence regimes (IUP-integrated vs IUI-licensed vs all units), while a bottom-up public-source dataset can only include plants it can individually verify. The honest comparison is a range, not a single number."),
    code("bench = pd.DataFrame([\n"
         "    ('This dataset (verified plant rows)', 32),\n"
         "    ('Kemenperin, IUI holders (Mar 2024)', 44),\n"
         "    ('ESDM via press (early 2025)', 54),\n"
         "    ('Univ. of Maryland CGS (Dec 2025)', 59),\n"
         "    ('Petromindo Nickel Map (2025)', 64),\n"
         "    ('ESDM, Wamen Yuliot (Dec 2025)', 79),\n"
         "], columns=['source', 'operating_smelters']).sort_values('operating_smelters')\n"
         "fig, ax = plt.subplots(figsize=(7.2, 3.6))\n"
         "ax.barh(bench['source'], bench['operating_smelters'],\n"
         "        color=['#c2571b' if 'This dataset' in s else '#8a8a8a' for s in bench['source']])\n"
         "ax.set_xlabel('Smelters counted as operating')\n"
         "ax.set_title('The count depends on the counting rule')\n"
         "plt.tight_layout(); plt.show()"),
    md("## 8. Status is a fact with a date\n"
       "\n"
       "Four plants that appear in official lists are not operating: Huadi (stopped July 2025), COR Industri (suspended since 2022), Bintang Smelter (stopped), Fajar Bhakti (recorded not operating by Ditjen Minerba). Gunbuster, one of the largest RKEF plants, has had most lines idle since early 2024. Any smelter dataset without a dated status field will quietly overstate the industry."),
    code("display(df[df['status_group'] == 'Stopped / Suspended / Cancelled']\n"
         "        [['company_pt', 'technology', 'status', 'province']].reset_index(drop=True))\n"
         "display(df[df['status'].str.contains('Partial')]\n"
         "        [['company_pt', 'status', 'notes']].reset_index(drop=True))"),
    md("## Limitations\n"
       "\n"
       "- Capacities are nameplate figures as published, not measured output; several plants run above (Huayue, Huafei) or far below (Gunbuster) nameplate.\n"
       "- Ni-basis totals are floors: 17 of 51 rows publish no Ni-basis figure, including several of the largest NPI plants.\n"
       "- Statuses move fast in this industry (moratorium on new HPAL approvals and RKAB ore quota cuts in 2026); the dataset is a November 2026 snapshot.\n"
       "- Two JV projects (BNSI Sambalagi, MBMA-Brunp IKIP) are included under descriptive names because their PT names could not be verified; inventing legal names would be worse.\n"
       "- Full sourcing, conflicts, and definitions: see `DATA_DICTIONARY.md` and the `source`, `confidence`, and `notes` columns of the dataset."),
]

nb = {"cells": cells, "metadata": {"kernelspec": {"display_name": "Python 3",
                                                  "language": "python",
                                                  "name": "python3"},
                                   "language_info": {"name": "python", "version": "3.12"}},
      "nbformat": 4, "nbformat_minor": 5}

out_dir = os.path.join(BASE, "notebooks")
os.makedirs(out_dir, exist_ok=True)
out = os.path.join(out_dir, "indonesia_nickel_smelter_database.ipynb")
with open(out, "w", encoding="utf-8") as f:
    json.dump(nb, f, ensure_ascii=False, indent=1)
print("Wrote", out, "with", len(cells), "cells")
