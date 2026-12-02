# Indonesia Nickel Smelter Database

A plant-level, source-verified database of Indonesia's nickel smelters, built entirely from public sources, with an analysis of who owns the capacity, where it sits, and how fast it was built.

Indonesia is the world's dominant nickel producer (USGS estimates **2.60 million tonnes of nickel mine production in 2025, 66.7% of the world total**, and the world's largest reserves at 62 Mt). Yet there is no free, plant-level public database of its smelters. Commercial providers (SMM, Fastmarkets, Wood Mackenzie) sell exactly this data. This project rebuilds an open version from company and stock-exchange disclosures, ESDM and Kemenperin statements, USGS publications, and reputable trade press, and is explicit about every conflict it found along the way. Status as of **late November 2026**.

## The dataset

`data/indonesia_nickel_smelters.csv` — **51 plants and projects**, one row each, with owner, controlling group, investor origin, province and industrial park, technology, product, nameplate capacity, start year, status, sources, a confidence grade, and notes. Column definitions and methodology are in [DATA_DICTIONARY.md](DATA_DICTIONARY.md).

- **27 pyrometallurgical plants** (21 RKEF, 3 RKEF + converter, 2 blast furnace, 1 unspecified)
- **24 HPAL projects** (9 operating, 7 in construction, 5 announced, 1 suspended, 1 cancelled, 1 withdrawn)
- **31 operating** (including partial and ramping plants), 1 commissioning, 7 construction, 5 announced, **7 stopped, suspended, or cancelled**

## Key findings

**Two provinces host almost everything.** North Maluku and Central Sulawesi hold 19 plants each (Obi Island and Weda Bay in the north; Morowali in Sulawesi), Southeast Sulawesi holds 8, South Sulawesi 4, and just one plant sits outside Sulawesi and Maluku, in East Kalimantan.

**HPAL is half the operating story and nearly all of the growth.** The 9 operating HPAL plants total **544,000 t Ni/yr** of nameplate capacity, **47.2%** of all operating capacity that is published on a contained-Ni basis. That figure independently matches FINI's industry benchmark of about 0.5 Mt/yr of installed HPAL capacity. The pipeline adds another **676,497 t Ni/yr** of nameplate capacity (commissioning, construction, and announced rows with Ni-basis figures), most of it HPAL.

**Bottom-up Ni totals are a floor, and the dataset says so.** Operating nameplate capacity sums to **1,151,900 t Ni/yr**, but only 21 of 31 operating rows publish a contained-Ni figure. The largest Chinese NPI plants publish gross product tonnage instead (7.08 million t of product per year across operating product-basis rows), so their nickel content is not in the Ni sum. FINI's installed-capacity benchmark is 2.8 Mt Ni/yr (2.3 RKEF + 0.5 HPAL). The two capacity bases are never mixed anywhere in this project; that is the single most common error in published Indonesian nickel figures.

**Ownership is more mixed than the headlines suggest.** Of operating Ni-basis capacity, mixed joint ventures hold 551,000 t Ni/yr across 13 plants, Indonesian-controlled plants 320,900 t Ni/yr (Harita's Obi complex, Antam, Ceria), and China-led plants 280,000 t Ni/yr across the rows that publish Ni figures. The Tsingshan ecosystem touches more rows than any other group, directly, through Shanghai Decent, and through tenancy at IMIP and IWIP, but much of its tonnage is published only as product weight.

**The build-out is very recent.** Cumulative operating Ni-basis capacity reaches 1,029,900 t Ni/yr by 2026 (rows with both a Ni figure and a start year). Before Vale (1978) and Antam (1976) there was nothing; the RKEF wave follows the 2014 and 2020 ore export bans, and the HPAL wave starts with Indonesia's first HPAL plant, HPL on Obi Island, in 2021.

**Status is a fact with a date.** Four plants that appear in official lists are not operating: PT Huadi Nickel-Alloy (stopped July 2025), PT COR Industri Indonesia (suspended since 2022), PT Bintang Smelter Indonesia (stopped), and PT Fajar Bhakti Lintas Nusantara (recorded as not operating by Ditjen Minerba). PT Gunbuster Nickel Industry, one of the largest RKEF plants at 1.8 Mt/yr of product nameplate, has had most of its 24 lines idle since early 2024 and is counted as operating-partial (distressed), not fully operating.

**Official counts disagree because the counting rules differ.** This dataset verifies 31 operating plants plus 1 commissioning, row by row. Kemenperin counted 44 operating IUI-licensed smelters in March 2024, ESDM cited 54 operating in early 2025, the University of Maryland CGS dataset verified 59, Petromindo's Nickel Map counts 64, and ESDM's December 2025 statement says 79 units. The honest answer to "how many nickel smelters does Indonesia have?" is a range with the counting rule attached.

## Charts

![Plants by status](charts/plants_by_status.png)

![Technology by status](charts/plants_by_technology_status.png)

![Ni capacity by technology](charts/ni_capacity_by_technology.png)

![Plants by province](charts/plants_by_province.png)

![Ni capacity by investor origin](charts/ni_capacity_by_origin.png)

![Cumulative Ni capacity](charts/cumulative_ni_capacity.png)

![Top plants by Ni capacity](charts/top_plants_ni_capacity.png)

![Benchmark counts](charts/benchmark_counts.png)

## Repository structure

- `data/indonesia_nickel_smelters.csv` — the dataset (51 rows, 19 columns)
- `DATA_DICTIONARY.md` — column definitions, the two capacity-basis rules, known coverage limits
- `build_dataset.py` — builds the CSV from the hand-verified research rows (provenance lives here)
- `analysis.py` — regenerates every table in `outputs/` and every chart in `charts/`
- `notebooks/indonesia_nickel_smelter_database.ipynb` — the full analysis as an executed notebook with embedded charts
- `outputs/` — result tables and a generated `findings.md`

## How to run

```bash
python build_dataset.py   # writes data/indonesia_nickel_smelters.csv
python analysis.py        # writes outputs/ and charts/
```

The notebook reads the CSV from `data/` locally, or from any attached dataset folder on Kaggle (`/kaggle/input/**`). Run it on Kaggle: [Indonesia Nickel Smelter Database Analysis](https://www.kaggle.com/code/andikapratamazaid/indonesia-nickel-smelter-database-analysis).

## Limitations

- Capacities are nameplate figures as published, not measured output. Several plants run above nameplate (Huayue produced 85,031 t Ni in MHP in 2025 against a 60,000 t nameplate) or far below it (Gunbuster).
- 17 of 51 rows publish no contained-Ni capacity, including several of the largest NPI plants; all Ni totals are floors with their coverage stated.
- A handful of IMIP tenants named in ESDM lists could not be verified individually from public sources and are excluded rather than guessed. Two JV projects are listed under descriptive names because their legal PT names could not be verified.
- Statuses move quickly in this industry (a 2026 moratorium on new HPAL approvals, RKAB ore quota cuts). This is a November 2026 snapshot; every row carries its sources so it can be re-verified.

## Main sources

Kementerian ESDM and Ditjen Minerba statements; Kemenperin (Ditjen ILMATE); FINI (Forum Industri Nikel Indonesia); APNI; USGS Minerals Yearbook 2023 and Mineral Commodity Summaries 2026; IDX and ASX disclosures of PT Vale Indonesia, PT Aneka Tambang, Harita Nickel (NCKL), Merdeka Battery Materials (MBMA), Central Omega (DKFT), Ifishdeco (IFSH), and Nickel Industries (ASX: NIC); Ford's 2023 Pomalaa announcement; BASF and Eramet releases on the Sonic Bay cancellation (June 2024); Petromindo, Bloomberg Technoz, SMM, and AidData records. Row-level sourcing is in the dataset itself.

## Author

Andika Pratama Zaid — data analyst portfolio project. Other projects: [github.com/andikapratamazaid](https://github.com/andikapratamazaid)
