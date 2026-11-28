# External data register

Created 2026-11-27. Preserve earlier entries; append new entries rather than rewriting.

## Status summary

- **No external dataset was downloaded, merged, or analyzed.** No `data/external/` folder exists.
- **Access limitation:** attempts to open official source pages were denied by the environment's permission control and were not retried or worked around. Licences, definitions, publication dates, coverage, and quality notes are therefore **NOT VERIFIED from official pages**. The only evidence is search-result excerpts, which this project's rules say are not sufficient to rely on.
- **Company A's geography and period** are not stated in the supplied README or dataset overview. The customer table has about 20 metropolitan-style market labels that do not establish a country or years. Any use is illustrative.
- **Integration verdict (all sources):** not joinable to customer-level records. There is no country, date, ZIP code, or standard-geography key, and the market labels map to no census or administrative geography. No external feature is proposed for the model.
- **Where this is reflected:** `Final Assignment/retention_analysis.ipynb`, Section 1.1 and the limitations and references in Section 11.

## Access log (not retried)

| Date | Attempt | Result |
|---|---|---|
| 2026-11-27 | Research agent: five page fetches (World Bank indicator page, World Bank dataset terms, World Bank GDP indicator page, ITU DataHub landing page, BLS CPI landing page) | Denied |
| 2026-11-27 | `https://www.worldbank.org/en/about/legal/terms-of-use-for-datasets` | Denied |
| 2026-11-27 | `https://datacatalog.worldbank.org/public-licenses` | Denied |
| 2026-11-27 | `https://www.bls.gov/opub/copyright-information.htm` | Denied |
| 2026-11-27 | `https://datahub.itu.int/about/` | Denied |

Web-search queries were permitted and returned excerpts only. The user's latest message asked to request read-only access to official sources; that access was not available in this session, and no fetch was attempted again.

## Sources considered

Fields not listed were not verified. Dates marked "search-result metadata" come from the search tool, not the source's own page.

| ID | Source | Excerpt-level finding (not verified) | Class (provisional) |
|---|---|---|---|
| S1 | World Bank Open Data / World Development Indicators | CC BY 4.0 with additional terms unless labeled otherwise; attribution format "The World Bank: Dataset name: Data source (if known)". URLs seen: `https://www.worldbank.org/ext/en/legal/terms-conditions/datasets`, `https://datacatalog.worldbank.org/public-licenses`. Indicator code `IT.CEL.SETS.P2` (mobile subscriptions per 100 people) came from the research request, not an official page. Country-level. | CONTEXT ONLY |
| S2 | ITU DataHub | About 200 economies; licence excerpt says CC BY-NC-SA 3.0 IGO (non-commercial, share-alike, citation required); mobile price statistics in USD, PPP$, and percent of monthly GNI per capita. URL seen: `https://beta.datahub.itu.int/about/`. Redistribution terms need review. | CONTEXT ONLY |
| S3 | US Bureau of Labor Statistics, CPI for wireless telephone services | The series identifier `CUUR0000SEED03` and a "public domain" statement appeared only on a third-party aggregator, not on BLS; unverified, and no numbers from that aggregator were used. A Data.gov catalog page exists (`https://catalog.data.gov/dataset/consumer-price-index-cpi`, search-result metadata 2019-12-11). | CONTEXT ONLY, only if a US setting is assumed |
| S4 | US FCC, Communications Marketplace Report | Excerpt: the RAY BAUM'S Act of 2018 consolidated reports, including the Mobile Wireless Competition Report, into a biennial competition and deployment assessment. URL: `https://www.fcc.gov/communications-marketplace-report`. Reuse terms and data period not verified. | CONTEXT ONLY |
| S5 | US Census Bureau, American Community Survey | Excerpt: products are freely available and permission is not needed; cite the Census Bureau as source. URLs: `https://www.census.gov/about/policies/citation.html`, `https://www.census.gov/help/topics/faq.how-do-i-cite-or-source-acs-data.html`. No defensible mapping from the customer market labels to census geographies; the customer table already has its own income field. | CONTEXT ONLY |
| S6 | OECD | Excerpt: most content published from 1 July 2024 is CC BY 4.0, citation format "OECD (year), (dataset name), (data source) DOI or URL (accessed on (date))". URL: `https://www.oecd.org/en/about/terms-conditions.html`. No specific telecommunications dataset identified. | NOT ASSESSED |
| S7 | CRTC (Canada), Canadian Telecommunications Market Report 2026 | Excerpt defines churn as subscribers who left in a month divided by total subscribers, and says operator-reported mobile churn has risen since 2020. URL: `https://crtc.gc.ca/eng/publications/reports/PolicyMonitoring/2026/ctmr.htm`. Canadian market; reuse terms not verified; not numerically comparable with this sample's 31-60-day churn label. | CONTEXT ONLY |
| S8 | Ofcom (UK), Communications Market Reports | Existence only (`https://www.ofcom.org.uk/research-statistics-and-data/cmr`); terms not verified; not recommended given the geography. | CONTEXT ONLY |

**Official churn benchmarks:** no official US benchmark was found; only the Canadian excerpt above.

**Rejected:** none outright. No source qualifies as a predictive feature candidate.

## Requirements before any external source is cited or used

1. Read-only access to the official terms and metadata pages (or pasted page text) to verify licence, attribution wording, publication date, data period, and variable definitions.
2. A decision on the assumed geography (US-illustrative or global).
3. If any file is ever downloaded: keep the unmodified original under `data/external/` and record URL, retrieval date, version, checksum, licence, and transformations here. Separate approval is required.
4. Any source cited in the slides must also appear in the Omnicampus reference list.

## Update 2026-11-27 (about 17:40 local): official-page verification (read-only; no files downloaded)

After the user directed P3 (verify provenance, definitions, licences), official pages were opened read-only. One fetch of the World Bank dataset terms succeeded, so further read-only fetches of official pages were attempted once each. HTTP 403 responses are site-side blocks, not permission denials, and were not retried. Quotations below are from the pages as fetched.

| ID | Page opened | Result | Verified content |
|---|---|---|---|
| S1 | `https://www.worldbank.org/ext/en/legal/terms-conditions/datasets` | Opened | "Unless specifically labeled otherwise, these Datasets are provided to you under a Creative Commons Attribution 4.0 International License (CC BY 4.0), with the additional terms below" (additional terms: mediation/arbitration of disputes). Attribution format: "The World Bank: Dataset name: Data source (if known)". Exceptions: third-party datasets and indicators "may not be redistributed or reused without the consent of the original data provider, or may be subject to terms and conditions that are different", stated in indicator metadata. No endorsement or use of World Bank name or logo. |
| S1 | `https://data.worldbank.org/indicator/IT.CEL.SETS.P2` | HTTP 403 | Indicator metadata (source, definition, period) **not verified**. Indicator **not used**. |
| S2 | `https://beta.datahub.itu.int/about/` | Opened | "The Data is licensed to the public through a Creative Commons Attribution-Non-Commercial-ShareAlike 3.0 IGO license ... you may copy, redistribute, and adapt the Data for non-commercial purposes, provided the work is appropriately cited." Suggested citation: "International Telecommunication Union, ITU DataHub, https://datahub.itu.int/"; access date recommended. No suggestion of ITU endorsement. Some third-party data follow the owners' terms. Page text on price baskets: harmonized monthly prices in USD, PPP$, and percent of monthly GNI per capita. Specific indicator values, coverage, and periods **not retrieved**. |
| S3 | `https://data.bls.gov/timeseries/CUUR0000SEED03` | Opened | Series definition: Consumer Price Index for All Urban Consumers (CPI-U), wireless telephone services, U.S. city average, not seasonally adjusted, base December 1997 = 100. Page states "Data extracted on: November 27, 2026 (6:40:03 PM)"; table runs through October 2026 (eleven rows; the fetched table lacked year labels, so years were inferred from the graph file name `..._2016_2026_all_period_M10_data.gif` and row count). Values quoted in the notebook: 55.850 (first row, January 2016), 47.525 (October 2026), 46.148 (October 2025). The October 2024 value (47.116) was used only in a verification calculation, not quoted. |
| S3 | `https://www.bls.gov/opub/copyright-information.htm` | HTTP 403 | BLS reuse terms **not verified**. No BLS data file stored or redistributed; two or three values are cited with attribution. |
| S5 | `https://www.census.gov/about/policies/citation.html` | Opened (first 5,000 characters) | Public-use statement: users who create their own estimates "should cite the Census Bureau as the source of the original data only." Citation format given for tables, APIs and publications. No Census data used. |
| S6 | `https://www.oecd.org/en/about/terms-conditions.html` | HTTP 403 | Not verified; not used. |
| S7 | `https://crtc.gc.ca/eng/publications/reports/PolicyMonitoring/2026/ctmr.htm` | HTTP 403 | Not verified; the earlier search-excerpt claims about its churn definition and trend are **not relied upon**. Not used. |
| S4 | `https://www.fcc.gov/communications-marketplace-report` | HTTP 403 | Not verified; not used. |

### Classification after verification
- **S3 BLS wireless-services CPI:** CONTEXT ONLY. Provenance and definition verified; reuse terms not verified; values cited in text with attribution; no data file. Illustrative because Company A's geography is undocumented.
- **S1 World Bank, S2 ITU, S5 Census:** CONTEXT ONLY, licence or citation terms verified from the official page; no data used. Note the ITU non-commercial, share-alike licence before any use or redistribution. Third-party indicators on World Bank pages may carry different terms.
- **S4 FCC, S6 OECD, S7 CRTC, S8 Ofcom:** not verified; not used.
- **PREDICTIVE FEATURE CANDIDATE:** none. Condition failed for every source: no valid matching key, geography, or time period exists in the customer table.
- **Rejected:** none outright.

### Integration checks (customer-level)
Matching key: none. Geographic compatibility: country unknown; about 20 marketing-market labels map to no administrative geography. Temporal compatibility: observation dates undocumented. Feature availability at prediction time: not applicable. Leakage and population comparability: cannot be assessed. Conclusion: no external data are merged into the customer table, and no external feature experiment was run.

### Open requirements
1. If any external series is to be stored locally or analyzed quantitatively, verify its licence from an official page; BLS reuse terms, OECD, FCC and CRTC pages returned HTTP 403.
2. If the ITU or World Bank indicator data are wanted, retrieve indicator metadata from an accessible official page and record URL, retrieval date, version, checksum, licence, and transformations here; separate approval is required for downloads.

## Update 2026-11-27 (evening session): BLS series CUUR0000SEED03 - explicit-date verification (Phase A of the P3 visualization; read-only, nothing stored)

Pages and API responses read once each. HTTP 403 responses were not retried.

| Item | Source | Result |
|---|---|---|
| Series identity, definition, base | `https://data.bls.gov/timeseries/CUUR0000SEED03` (opened earlier today) | CPI-U, wireless telephone services, U.S. city average, all urban consumers, not seasonally adjusted, base December 1997 = 100; "Data extracted on: November 27, 2026 (6:40:03 PM)". |
| Explicit dates 2024-01 to 2026-10 | `https://api.bls.gov/publicAPI/v1/timeseries/data/CUUR0000SEED03` | `REQUEST_SUCCEEDED`; each record has `year`, `period` (M01-M12; M13 = annual average), `periodName`, `value`; `"latest":"true"` on October 2026 (47.525); footnotes empty. v1 ignored `startyear`/`endyear` and returned only these three years. |
| Explicit dates 2016-01 to 2023-12 | `https://api.bls.gov/publicAPI/v2/timeseries/data/CUUR0000SEED03?startyear=2016&endyear=2023` (read in two parts of the same response) | `REQUEST_SUCCEEDED`; same record structure, no `latest` flag; first observation January 2016 = 55.850; December 2016 = 53.522. |
| Reuse terms | `https://www.bls.gov/opub/copyright-information.htm`, `https://www.bls.gov/developers/termsOfService.htm`, `https://www.bls.gov/bls/pss.htm`, `https://www.bls.gov/cpi/` | All HTTP 403. **BLS reuse conditions and API terms not verified.** |
| Supportive (not BLS-specific) | `https://catalog.data.gov/dataset/consumer-price-index-cpi` | Publisher "Bureau of Labor Statistics"; resources point to BLS files; access level "public"; a licence field was not seen (the page's metadata table was truncated by padding). |
| Supportive (general) | `https://www.usa.gov/government-copyright` (page last updated 2026-04-30) | Federal government works are described as not subject to copyright protection, but "not everything on a federal government website is a government work"; users should check with the agency; agencies may request specific attribution language. Not conclusive for BLS data. |

**Consequences.** (1) Dates for all 130 monthly observations from 2016-01 to 2026-10 are now verified from explicit `year`/`period` fields, not row positions. The earlier row-position mapping used in notebook Section 1.1 agrees with them for the values compared (for example January 2016 = 55.850, January 2017 = 53.435, October 2024 = 47.116, October 2025 = 46.148, October 2026 = 47.525). (2) The statement in notebook Section 1.1 that the year mapping was "inferred" is now out of date and should be corrected when the notebook is next edited (needs approval). (3) The "latest" flag and the extraction time show currency as of 2026-11-27, but the release date of the October 2026 index is not stated in what was read. (4) The two responses together (v2 for 2016-2023; v1 for 2024-2026) have not yet been stored or checked for gaps; completeness (130 consecutive months, no duplicates) must be asserted when the snapshot is built. (5) No cause for the abrupt level shifts in the series (for example February-March 2017, October-November 2018, July 2020, August 2026) is stated in the sources read; none may be asserted.

**Status:** series provenance, definition, units, base, geography, and observation dates VERIFIED; reuse terms NOT VERIFIED. No snapshot has been stored; the proposal and the approvals needed are in the session report.

## Update 2026-11-27 (evening session): BLS snapshot created and integrated (user-approved Phase C)

**Authorization.** The user approved the snapshot, the folder `data/external/`, and the two-panel visualization, on the condition that BLS reuse terms are not claimed as confirmed and that the snapshot is not redistributed outside the authorized project environment until reuse conditions are resolved.

**Files (all under `data/external/`; none overwritten).**

| File | Role | SHA-256 | Size (bytes) |
|---|---|---|---:|
| `bls_api_v2_CUUR0000SEED03_2016-2023_raw.json` | Original API v2 response, saved unmodified with `curl` | `CEC33605D4BA847EE10AE09E7B2E3C89A53BAF885F48ADB98FD8B28AF5C26906` | 8,494 |
| `bls_api_v1_CUUR0000SEED03_2024-2026_raw.json` | Original API v1 response, saved unmodified with `curl` | `D9CD9AB0F15DFD2EAA74E98E5A375F96EF32244CA1B7FF95CC2077A5781C22E1` | 3,276 |
| `bls_CUUR0000SEED03_2016-01_2026-10.csv` | Normalized snapshot read by the notebook | `CF288A25AF260A16932E2396BEEC1E03A3205C13F1E379377EDB9100A1FDD4C1` | 6,451 |

**Provenance.**
- **Endpoints (retrieval date 2026-11-27; the two `curl` downloads were made at 17:53:05 local time, UTC-6):** `https://api.bls.gov/publicAPI/v2/timeseries/data/CUUR0000SEED03?startyear=2016&endyear=2023` (observations 2016-01 to 2023-12) and `https://api.bls.gov/publicAPI/v1/timeseries/data/CUUR0000SEED03` (2024-01 to 2026-10; flags October 2026 as `latest`). Both returned `REQUEST_SUCCEEDED` with an empty message list. The v1 endpoint ignored `startyear`/`endyear`, which is why v2 was used for the earlier years. No API key was used. Dataset version: not stated by the API; the retrieval date and checksums identify this snapshot.
- **Series:** `CUUR0000SEED03`, Consumer Price Index for All Urban Consumers (CPI-U), wireless telephone services in U.S. city average, not seasonally adjusted, index base December 1997 = 100. **Geographic coverage:** United States, city average (national). Company A's geography is unverified.
- **Observation period:** January 2016 to October 2026; 130 monthly observations.

**Transformations (normalized CSV).** Columns: `series_id, year, period, period_name, observation_date, index_value`. The 2 annual-average records (period M13: 2024 = 47.075, 2025 = 46.510, kept in the raw JSON) were excluded; `observation_date` is the first day of the month built from the explicit `year` and `period` fields; values were written with three decimals as published; no interpolation, smoothing, rounding beyond the published precision, or imputation.

**Validation performed before the CSV was written (all passed).** Both responses succeeded and contained only series `CUUR0000SEED03`; 132 raw records = 130 monthly + 2 annual; no unexpected period codes; month names agree with period codes; no duplicate months; the 130 months are exactly the consecutive months from 2016-01 to 2026-10; no missing or non-numeric values; footnotes empty; January 2016 = 55.850, October 2025 = 46.148, October 2026 = 47.525; and all 130 values match the table on the official BLS series page (`https://data.bls.gov/timeseries/CUUR0000SEED03`, which showed "Data extracted on: November 27, 2026 (6:40:03 PM)", time zone not stated), a second route to the same data.

**Notebook use.** `Final Assignment/retention_analysis.ipynb`, Section 1.2 reads only the local CSV by a relative-path search, re-checks the series identifier, checksum, months, and missing values, recomputes the statistics, and draws the figure. Static scan: no network calls in any code cell; the cell was also executed with all socket access blocked and ran to completion.

**Attribution used.** "Source: U.S. Bureau of Labor Statistics, CPI-U wireless telephone services, U.S. city average, series CUUR0000SEED03; BLS Public Data API, retrieved 2026-11-27." BLS-specific attribution wording is not verified.

**Remaining reuse limitations.** BLS reuse conditions and API terms are NOT verified: `copyright-information.htm`, `developers/termsOfService.htm`, `bls/pss.htm`, and `/cpi/` returned HTTP 403. Supportive but non-conclusive: the Data.gov catalog record lists BLS as publisher with access level "public" (no licence field seen), and USA.gov states that federal works are generally not subject to copyright but that users should check with the agency. **The licence has not been confirmed.** The snapshot and raw files must stay inside the authorized project environment and must not be redistributed (for example in a public repository or an attachment to a submission beyond the notebook itself) until reuse conditions are resolved. Note that the notebook reads the snapshot, so a submitted notebook that is run elsewhere needs the file; this is a decision for the user.

**Other limitations.** National series and undocumented Company A geography (illustrative only); the index measures relative price movement for a basket, not what a customer pays; not seasonally adjusted; the release date of the October 2026 index is not stated in the sources read; the sources do not explain the abrupt level shifts; the 2024-2026 values come from the v1 response and 2016-2023 from v2 (both validated and consistent with the web page).
