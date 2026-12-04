---
title: "Is Our Mental Health System Ready for the Covid-19 Aftermath?"
subtitle: "Supply-side analysis of U.S. mental health facilities and services using SAMHSA's 2019 National Mental Health Services Survey (N-MHSS)"
author: "José Manuel Ureña"
original_date: "2020-08-28"
revised_date: "2026-12-01"
original_publication: "Medium (archived; removed from publication)"
tags:
  - Mental Health
  - Mental Health Facilities
  - Data Science
  - Public Policy
  - Covid-19
---

# Is Our Mental Health System Ready for the Covid-19 Aftermath?

**USA Mental Health Facilities and Services: An Analysis of the National Mental Health Services Survey (N-MHSS), 2019**

> **Publication & Archive Note:** Originally published on Medium by [José Manuel Ureña](https://medium.com/@joseurena) on August 28, 2020 (8 min read). This version is archived here as an authentic **2020 time capsule**—preserving the original 2019 data and pre-vaccine perspective—as the original Medium post is being taken down. Analytical and numerical corrections made during this archival review are documented in the [Revision Note](#revision-note) below.

![Mental health silhouette illustration](images/hero-mental-health.png)
*Image credit: Paget Michael Creelman*

---

When we pair a baseline mental health statistic from the National Institute of Mental Health (NIMH) with a pandemic warning from *The New England Journal of Medicine*—and compare both against the actual number of U.S. mental health facilities—there is serious reason for concern.

> *"Mental illnesses are common in the United States. Nearly one in five U.S. adults live with a mental illness (46.6 million in 2017)."*
> — NIMH, *Mental Illness* (2019) [(1)](#work-cited)

> *"Uncertain prognoses, looming severe shortages of resources for testing and treatment and for protecting responders and health care providers from infection, imposition of unfamiliar public health measures that infringe on personal freedoms, large and growing financial losses, and conflicting messages from authorities are among the major stressors that undoubtedly will contribute to widespread emotional distress and increased risk for psychiatric illness associated with Covid-19."*
> — Pfefferbaum & North, *The New England Journal of Medicine* (2020) [(2)](#work-cited)

To see what the mental health system looked like heading into that surge, I analyzed the **2019 National Mental Health Services Survey (N-MHSS)** [(3)](#work-cited) alongside **2019 U.S. Census population estimates** [(4)](#work-cited).

Mental health and substance use care are huge topics, and one post cannot cover every piece of a pandemic-driven rise in need. Instead, **this analysis looks at the supply side**: how many treatment facilities exist, where they are relative to the people who live there, and what services they actually offer.

---

## Where the Numbers Come From

Before looking at the charts, here is the simple version of how the data was put together:

- **The survey:** In 2019, federal health officials surveyed **14,936** mental health facilities across the U.S. After removing duplicates and ineligible locations, **12,472** facilities remained in the final public dataset.
- **Matching states to population:** Out of those `12,472` facilities, **12,463** sit across the 50 states, Washington, D.C. (`39`), and Puerto Rico (`79`), and `9` sit in other U.S. territories. To compare states fairly by population, we matched those 52 jurisdictions against their 2019 population estimates (**331.4 million** people total).
- **Handling skipped questions:** Some survey questions only apply to certain clinics (for example, asking *which* non-English languages staff speak only makes sense if a clinic offers non-English care). Skipped questions were left out of those averages instead of being counted as "No."

<details>
<summary><strong>For technical readers: ETL, skip-code cleaning, and feature selection</strong></summary>

- **Dataset shape:** `nmhss-puf-2019-csv.csv` contains `(12472, 140)` records and columns.
- **Geography alignment:** The `9` facilities coded `LST == "ZZ"` (other U.S. territories not present in `USApopestimate2019.csv`) are excluded from per-capita and state-PCA tables so numerators and denominators align (`12,463` facilities across 52 jurisdictions; `331,433,217` projected residents).
- **Survey skip codes (`-1`, `-2`):** N-MHSS encodes non-applicable or skipped items as negative integers rather than `0`. Converting non-`0/1` values to `NaN` (`df.isin([1, 0])`) ensures conditional items (e.g., `LANG16`, `LANG26`) are averaged only over facilities that answered them.
- **Feature subsets:** Dropping `CASEID`, `LST`, and `6` multi-category columns (`FACILITYTYPE`, `FOCUS`, `OWNERSHP`, `PUBLICAGENCY`, `LANGPROV`, `SMOKINGPOLICY`) leaves `132` binary service indicators for state-level PCA. For the Florida vs. Pennsylvania t-tests, `7` language columns (`LANG1`–`LANG5`, `LANG11`, `LANG21`) with no FL/PA data were also removed, leaving **125 binary features**.

</details>

---

## Looking at the Forest Before the Trees

- **2019 Projected U.S. Population (50 states + DC + PR):** **331,433,217** [(4)](#work-cited)
- **Eligible Mental Health Facilities (N-MHSS 2019):** **12,472** [(3)](#work-cited)
- **State Average:** **5.00 facilities per 100,000 people** across the 52 jurisdictions.
- **State Median:** **4.48 facilities per 100,000 people** (the middle jurisdiction).

<details>
<summary><strong>For technical readers: state average (5.00), state median (4.48), and overall U.S. ratio (3.76)</strong></summary>

- **State Average (`5.00` per 100k):** The unweighted mean across the 52 jurisdictions (50 states + DC + PR). Smaller-population jurisdictions with high per-capita counts (like Maine at `13.47`, Alaska at `12.71`, and Vermont at `10.90`) pull this average up.
- **State Median (`4.48` per 100k):** The midpoint of the 52 jurisdictions, sitting halfway between #26 Iowa (`4.53`) and #27 New York (`4.42`).
- **Overall U.S. Ratio (`3.76` per 100k):** Dividing all `12,472` facilities by the combined `331,433,217` population (`12,472 / 3,314.33`) yields `3.76`—lower than both the state average and state median because the largest-population states (CA, TX, FL) have the lowest per-capita rates.

</details>

![2019 Eligible Mental Health Facilities by U.S. State](images/01-facilities-by-state-map.png)
*[Open interactive map](https://urenajose.github.io/Mental-Health-Covid-19-aftermath/interactive/01-facilities-by-state-map.html)*

At first glance, raw facility counts look like what you would expect for big states: California leads with **952** facilities, followed by New York (**860**), Ohio (**616**), Pennsylvania (**585**), and Florida (**520**), while Texas ranks **10th** with **384**.

In the charts below, **five states are highlighted in orange—California, New York, Texas, Florida, and Pennsylvania—so you can track them across the rest of this post.** The first four are the largest states in the country by population, and Pennsylvania is included because it turns out to be Florida's closest match when we compare services later on.

![Top 15 States by Total Mental Health Facilities (2019)](images/01b-facilities-by-state-bar.png)

### Why Raw Counts Can Mislead: Facilities per 100,000 Residents

Counting total buildings without looking at how many people live in a state can hide real shortages. When we adjust for population across all 52 jurisdictions, the rankings flip:

- **Highest per-capita capacity:** Maine (**13.47** per 100k, 181 facilities), Alaska (**12.71**, 93), Vermont (**10.90**, 68), Montana (**7.95**, 85), and Idaho (**7.83**, 140).
- **Our five focus states:** **Pennsylvania (4.57 per 100k, #25)** sits just above the **state median (`4.48`)** but below the **state average (`5.00`)**, while **New York (4.42, #27)** sits just below both the median and the average. **Florida (2.42, #47)**, **California (2.41, #48)**, and **Texas (1.32, #52 — last in the nation per 100k population)** fall far below both benchmarks.

![Mental Health Facilities per 100,000 Residents](images/02-facilities-per-100k.png)
*[Open interactive per-capita chart](https://urenajose.github.io/Mental-Health-Covid-19-aftermath/interactive/02-facilities-per-100k.html)*

---

## What Services Do These Facilities Actually Provide?

Having a clinic in your state is only half the story; what matters to patients is whether clinics offer the specific help they need—such as mental health intake, suicide prevention, court-ordered outpatient care, or therapeutic foster care. *(Quality of care is outside the scope of this survey.)*

To compare all 52 jurisdictions across **132** yes/no service questions at once, I first **standardized** the columns—putting every question on the same yardstick so common services offered by hundreds of clinics do not drown out rarer services. Then I used **Principal Component Analysis (PCA)**, a technique that compresses 132 overlapping columns into a few summary axes so we can see all 52 states on one chart:

- **PC1 (left to right)** measures **overall service volume**—states farther to the right have far more facilities offering services across the board.
- **PC2 (up and down)** and **PC3 (depth in 3D)** capture **differences in the mix of services** a state offers beyond its sheer size.

<details>
<summary><strong>For technical readers: how StandardScaler and PCA were computed</strong></summary>

Each of the `132` binary service indicators (`== 1`) was summed by state (`groupby("LST").sum()`), excluding `ZZ`. Columns were standardized to zero mean and unit variance with `StandardScaler()` before fitting `PCA(n_components=3)`:

- **PC1:** `72.6%` of total variance (driven by total facility/service volume because state sums scale with facility count)
- **PC2:** `6.3%` of total variance (`78.9%` cumulative in 2D)
- **PC3:** `4.2%` of total variance (`83.1%` cumulative in 3D)

</details>

![Grouping U.S. States by Total Mental Health Services Offered (2019)](images/03-pca-state-service-totals-2d.png)

![3D View: Grouping States by Total Mental Health Services (2019)](images/04-pca-state-service-totals-3d.png)
*[Open interactive 3D PCA plot](https://urenajose.github.io/Mental-Health-Covid-19-aftermath/interactive/04-pca-state-service-totals-3d.html)*

**What this view reveals:** Because this chart summarizes *total* service counts per state, California (**39.5M** residents, 952 facilities) and New York (**19.5M**, 860 facilities) stand far out to the right as high-volume outliers.

The surprise is **Texas** (**29.0M** residents, 384 facilities) and **Florida** (**21.5M** residents, 520 facilities). As the second- and third-most-populous states in the country, you might expect them to sit near California and New York. Instead, both cluster much farther left, with Florida sitting right next to **Pennsylvania** (**12.8M** residents, 585 facilities).

---

## Zooming In: Florida vs. Pennsylvania Across 125 Features

Florida and Pennsylvania sit side by side in total service volume—even though Florida has nearly **8.7 million more residents**. To see whether their clinics actually offer the same kinds of care, I checked **125 specific services** one by one.

Even when two states look similar in total volume, their day-to-day services diverge: **more than half of the measured services (66 out of 125, or 52.8%) show a real, statistically meaningful difference** between Florida and Pennsylvania, while **59 out of 125 (47.2%)** look roughly similar.

<details>
<summary><strong>For technical readers: two-sample t-test setup across 125 features</strong></summary>

Independent two-sample t-tests (`scipy.stats.ttest_ind(fl[col], pa[col], nan_policy="omit")`) were run at `alpha = 0.05` across all `125` valid `0/1` features (`520` facilities in FL vs. `585` in PA).

- **Statistically different (`p < 0.05`):** `66 / 125` (**52.8%**)
- **No significant difference (`p >= 0.05`):** `59 / 125` (**47.2%**)

</details>

![Service Availability Across 125 Binary Features: National vs. Florida vs. Pennsylvania](images/05-fl-pa-national-125-features.png)
*[Open interactive 125-feature comparison](https://urenajose.github.io/Mental-Health-Covid-19-aftermath/interactive/05-fl-pa-national-125-features.html)*

### Six Spotlight Services

To make those 125 features more digestible, let's spotlight six specific services and see how often they are offered in Florida and Pennsylvania compared with the national average:

![Six Spotlight Services: National vs. Florida vs. Pennsylvania](images/06-spotlight-services-comparison.png)
*[Open interactive spotlight chart](https://urenajose.github.io/Mental-Health-Covid-19-aftermath/interactive/06-spotlight-services-comparison.html)*

| Index | Survey Code | Service / Feature                                          | National  | Florida   | Pennsylvania |
| -----:| ----------- | ---------------------------------------------------------- | ---------:| ---------:| ------------:|
| #50   | `CHILDAD`   | Accepts children (12 years or younger)                     | **59.2%** | 56.0%     | **64.3%**    |
| #65   | `SRVC113`   | Dedicated mental health program for veterans               | **16.8%** | **25.8%** | 14.0%        |
| #75   | `LANG`      | Provides services in a non-English language                | **73.2%** | **81.7%** | 58.9%        |
| #76   | `LANG16`    | Staff provide services in Spanish *(conditional, n=4,421)* | **95.0%** | **98.0%** | 88.7%        |
| #86   | `LANG26`    | Staff provide services in Hindi *(conditional, n=1,486)*   | **16.2%** | 5.7%      | **25.9%**    |
| #100  | `REVCHK8`   | Accepts Medicare as payment                                | **67.7%** | 56.2%     | **66.5%**    |

*Note: `LANG16` (Spanish) and `LANG26` (Hindi) were only asked of clinics that already reported non-English/other-language staff, rather than all 12,472 facilities.*

These six snapshots show how local needs and state policies shape care on the ground: Florida facilities are much more likely to offer Spanish-language care and dedicated veteran programs, while Pennsylvania facilities more often accept Medicare, serve young children, and offer Hindi-speaking staff.

---

## Focus on Veterans: A High-Risk Group Meets Narrow Supply

Looking at Feature #65 (`SRVC113`), **2,090 facilities nationwide (16.8% of 12,472)** offer a dedicated mental health treatment program for veterans.

According to the U.S. Census Bureau and VA projections, roughly **18 million** Americans were veterans in 2018 (~7% of adults), with **19.5 million** projected for 2019–2020 [(5)](#work-cited) [(6)](#work-cited). Using the 19.5 million projection, that works out to **10.7 dedicated facilities per 100,000 veterans nationwide** (or **11.6** per 100k using the 18M baseline).

*Full disclosure: I am an Army veteran who uses VA health services.*

> *"Many military personnel experience high-intensity guerrilla warfare and the chronic threat of roadside bombs and improvised explosive devices. Some soldiers endure multiple tours of duty, many experience traumatic injury, and more of the wounded survive than ever before. Reports have suggested high rates of mental health disorders including posttraumatic stress disorder (PTSD), depression, and alcohol use disorders among active duty military personnel and veterans of Operation Iraqi Freedom (OIF) and, to a lesser extent, Operation Enduring Freedom (OEF)."*
> — K. H. Seal, *Archives of Internal Medicine* (2007) [(7)](#work-cited)

> *"In fiscal year (FY) 2017, over 1.7 million Veterans received mental health treatment in a VA mental health program; this number has risen each year from about 900,000 in FY2006. Nearly one-third (29.2 percent) of these patients received care from a mental health care provider working in the primary care clinic, while 350,000 (70.8 percent) had their depression documented by providers who only practice primary care."*
> — VA Office of Mental Health and Suicide Prevention Guidebook (2018) [(8)](#work-cited)

![Veteran mental health support photo](images/veteran-photo.png)
*U.S. Air Force photo by Staff Sgt. Joshua Joseph Magbanua*

As Ronald D. Hester noted in his work on veteran suicide, *"Lack of access to mental health services [is] contributing to the high suicide rates among veterans"* [(9)](#work-cited).

When you place an already at-risk group like veterans inside the broader stress of the Covid-19 pandemic—isolation, job loss, and disrupted care—two risks appear at once:

1. Veterans already managing combat trauma or service-connected conditions may face worsened symptoms and longer wait times.
2. Veterans who previously did not need mental health care may enter the system alongside the general public, competing for the **fewer than 1 in 6 facilities** equipped with dedicated veteran programs.

---

## Conclusion & Takeaways for Policymakers

Taking NIMH's benchmark of **46.6 million U.S. adults** living with a mental illness in 2017—**nearly 1 in 5 adults (~19%)**, or about **14% of the total U.S. population**—it is clear that demand was already heavy before 2020.

Covid-19 has exposed bottlenecks across American public systems—unemployment offices, schools, hospitals, and supply chains. The mental health system faces that same capacity test in the pandemic's aftermath, with potentially fatal consequences if supply and access are not expanded.

**Three practical takeaways from the 2019 baseline:**

1. **Per-capita capacity lags in the largest states:** Raw facility counts hide real shortages. Texas (`1.32` per 100k), California (`2.41`), and Florida (`2.42`) sit at less than half the **5.00 state average**—and well below the **4.48 state median**—meaning state-level policy cannot rely on headline facility totals.
2. **Coverage and language gaps matter as much as facility counts:** Even states with similar total service volume (like FL and PA) differ on more than half of measured services (`52.8%`), including Medicare acceptance (`56.2%` vs. `66.5%`) and pediatric access (`56.0%` vs. `64.3%`).
3. **High-risk groups need targeted capacity:** Only **16.8%** of facilities (`2,090` nationwide, or **10.7 per 100,000 veterans**) offer dedicated veteran programs, leaving a narrow buffer during a national crisis.

Facility counts and service checklists are only one piece of mental health outcomes—wait times, staffing, insurance networks, and care quality matter just as much. Readers interested in state-level mental health rankings can also explore [Mental Health America's state rankings](https://www.mhanational.org/issues/ranking-states).

---

## Revision Note

During the December 2026 archival review of this August 2020 post (keeping strictly to the original 2019 datasets), the following calculation and wording errors from the original Medium draft were corrected:

1. **Veteran facilities per 100,000 veterans (`1.07` → `10.7`):** The 2020 notebook accidentally divided `2,090` facilities by `195,000,000` instead of `19,500,000`, understating dedicated veteran capacity by 10×.
2. **Florida vs. Pennsylvania t-test interpretation (`66% commonality` → `52.8% significantly different`):** The original code counted features with `p < 0.05` (which indicate statistically *different* means, `66/125 = 52.8%`) and reported the raw count `66` as "66% commonality." In fact, `59/125` (`47.2%`) showed no significant difference.
3. **Florida & Pennsylvania Medicare rates (`REVCHK8`):** Swapped labels in the 2020 draft were corrected to **FL 56.2%** and **PA 66.5%**.
4. **Florida's total-facilities rank (`4th` → `5th`):** Corrected from `#4` (a 0-indexing slip) to `#5` (`520` facilities, behind CA, NY, OH, and PA).
5. **Adult prevalence wording:** Clarified that `46.6M` adults is **nearly 1 in 5 U.S. adults (~19%)** (or ~14% of the *total* U.S. population), and clarified that `LANG16` and `LANG26` are conditional subsets rather than all `12,472` facilities.
6. **Chart & code reproducibility:** Replaced broken Plotly Chart Studio links (`410 Gone`) with local static PNGs and standalone interactive HTML charts, and removed a deprecated Chart Studio credential from the [GitHub notebook](https://github.com/urenajose/Mental-Health-Covid-19-aftermath/blob/master/National_Mental_Health_Unit_1_build.ipynb).

---

## Work Cited

1. National Institute of Mental Health (NIMH). *Mental Illness Statistics* (2019). Available at: <https://www.nimh.nih.gov/health/statistics/mental-illness.shtml> (Accessed: 21 August 2020).
2. Pfefferbaum, B., & North, C. S. (2020). *Mental Health and the Covid-19 Pandemic*. The New England Journal of Medicine. Available at: <https://www.nejm.org/doi/full/10.1056/NEJMp2008017> (Accessed: 19 August 2020).
3. Substance Abuse and Mental Health Services Administration (SAMHSA). *National Mental Health Services Survey (N-MHSS): 2019. Data on Mental Health Treatment Facilities*. Rockville, MD: SAMHSA, 2020. Archive: <https://www.samhsa.gov/data/data-we-collect/n-mhss-national-mental-health-services-survey>.
4. U.S. Census Bureau. *State Population Totals and Components of Change: 2010–2019*. Available at: <https://www.census.gov/data/tables/time-series/demo/popest/2010s-state-total.html> (Accessed: August 2020).
5. U.S. Department of Veterans Affairs (VA). *VetPop2020 Infographic* (2020). Available at: <https://www.va.gov/vetdata/docs/Demographics/New_Vetpop_Model/Vetpop_Infographic2020.pdf> (Accessed: 26 August 2020).
6. U.S. Census Bureau. *Veterans Statistics* (2018/2019). Available at: <https://www.census.gov/topics/population/veterans.html> (Accessed: August 2020).
7. Seal, K. H., et al. (2007). *Bringing the War Back Home*. Archives of Internal Medicine, 167(5), 476. doi: `10.1001/archinte.167.5.476`.
8. U.S. Department of Veterans Affairs. *VA Office of Mental Health and Suicide Prevention Guidebook* (June 2018). Available at: <https://www.mentalhealth.va.gov/docs/VA-Office-of-Mental-Health-and-Suicide-Prevention-Guidebook-June-2018-FINAL-508.pdf> (Accessed: 26 August 2020).
9. Hester, R. D. (2017). *Lack of access to mental health services contributing to the high suicide rates among veterans*. Florida International University, Nicole Wertheim College of Nursing & Human Services.

### Code & Datasets

- **Cleaned Notebooks:** [National_Mental_Health_Unit_1_build.ipynb](https://github.com/urenajose/Mental-Health-Covid-19-aftermath/blob/master/National_Mental_Health_Unit_1_build.ipynb) (Jupyter) | [National_Mental_Health_Unit_1_build.py](https://github.com/urenajose/Mental-Health-Covid-19-aftermath/blob/master/National_Mental_Health_Unit_1_build.py) (Marimo)
- **N-MHSS 2019 Public-Use File:** `nmhss-puf-2019-csv.csv` — Shape `(12472, 140)` (available via [SAMHSA Data Archive](https://www.samhsa.gov/data/data-we-collect/n-mhss-national-mental-health-services-survey))
- **2019 State Population Estimates:** [`USApopestimate2019.csv`](https://raw.githubusercontent.com/urenajose/Mental-Health-Covid-19-aftermath/master/USApopestimate2019.csv) — Shape `(52, 6)`
- **U.S. Census Population Change Table:** [`nst-est2019-popchg2010_2019.csv`](https://www2.census.gov/programs-surveys/popest/datasets/2010-2019/national/totals/nst-est2019-popchg2010_2019.csv) — Shape `(57, 67)`
