# Data Dictionary — Indonesia Nickel Smelter Database

File: `data/indonesia_nickel_smelters.csv` · 51 rows · compiled 30 November 2026 from public sources.
One row = one smelter plant or one clearly separable smelter project. Integrated
multi-plant sites appear as separate rows when the owner reports them separately
(for example Harita's MSP, HJF and KPS plants on Obi Island).

| Column | Meaning |
|---|---|
| `smelter_id` | Short stable ID used in the analysis outputs. |
| `company_pt` | Legal entity (PT) that owns or operates the plant. For two JV projects whose PT name could not be verified, this says so explicitly instead of guessing. |
| `project_name` | Common project or plant name. |
| `group_owner` | Controlling group and, where published, the shareholding split. |
| `investor_origin` | Country or bloc of the controlling investors, as published. "Mixed" rows name the partners. |
| `province` | Province using Indonesian official names. |
| `regency` | Regency or city (kabupaten/kota). |
| `industrial_park` | Industrial park or site: IMIP, IWIP, Virtue Dragon Nickel Industrial Park (Morosi), Obi Island industrial area, Pomalaa, Sorowako, and others. |
| `technology` | `RKEF` (rotary kiln electric furnace), `RKEF + Converter` (RKEF with a converter stage producing nickel matte), `Blast Furnace`, `HPAL` (high-pressure acid leach), or `Pyrometallurgy (unspecified)` where the source does not state the furnace type. |
| `product` | Main product: NPI, Ferronickel, Nickel Matte, MHP, and for integrated HPAL refineries also Nickel Sulfate, Cobalt Sulfate, Nickel Cathode, Precursor. |
| `capacity_ni_tpa` | Nameplate capacity in **tonnes of contained nickel per year**. Filled only when a source publishes this basis directly. Blank means no Ni-basis figure could be verified, never zero. |
| `capacity_product_tpa` | Nameplate capacity in **tonnes of product per year** (gross weight). Filled only when a source publishes this basis directly. |
| `capacity_as_published` | The capacity figure exactly as published, including ranges, conflicts between sources, and line counts. Read this before using either numeric column. |
| `lines` | Number of furnace or process lines, where published. |
| `start_year` | Year operations or commissioning began. For pipeline projects, the targeted start year. Blank where not published. |
| `status` | `Operating`, `Operating (ramping)`, `Operating - Partial` (only part of the plant running), `Operating - Partial (ramp-up)` (phased build still scaling), `Operating - Partial (distressed)` (most lines idle, creditor process), `Commissioning`, `Construction`, `Announced`, `Stopped`, `Suspended`, `Cancelled`. Status is as of late November 2026. |
| `source` | Strongest sources used for the row. |
| `confidence` | `High` = company or official disclosure, cross-checkable. `Medium` = reputable secondary sources, some figures conflict. `Low` = thin or conflicting sourcing; treat with care. |
| `notes` | Conflicts, basis warnings, and context that affect how the row may be used. |

## The two rules that matter most

1. **Never add the two capacity columns together, and never compare them
   directly.** Indonesian official statements often quote tonnes of MHP
   *product*, while company and ASX disclosures quote tonnes of *contained
   nickel*. The extreme case is PT Halmahera Persada Lygend: 365,000 t of MHP
   product per year (Kemenperin) versus 55,000 to 100,000 t of contained Ni per
   year depending on the source. The dataset keeps both bases in separate
   columns for exactly this reason.
2. **ESDM "input capacity" figures are ore input, not product output**, and are
   excluded from both numeric columns. Likewise, park-level aggregates are not
   company capacity: the USGS figure of 2,300,000 t/yr attached to "PT Weda Bay
   Nickel" covers all IWIP tenants; Weda Bay Nickel's own lines are 30,000 t
   Ni/yr.

## Known coverage limits

- The dataset is plant-level and verified row by row, so its operating count
  (31 operating plus 1 commissioning) sits below official unit counts
  (ESDM: 79 units, December 2025). The gap is definitional: officials count
  units and integrated lines that cannot all be verified individually from
  public sources. Several IMIP tenants named in ESDM lists could not be
  verified individually and are excluded rather than guessed.
- Four plants that appear in official lists are **not operating** and are
  included with their true status: PT Huadi Nickel-Alloy (stopped July 2025),
  PT COR Industri Indonesia (suspended since 2022), PT Bintang Smelter
  Indonesia (stopped), and PT Fajar Bhakti Lintas Nusantara (recorded as not
  operating by Ditjen Minerba).
- PT Gunbuster Nickel Industry is counted as operating-partial: most of its
  24 lines have been idle since early 2024.
