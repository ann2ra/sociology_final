# Analysis behind Right Turn

Scripts and results used to build the website. Raw survey files are not included: ESS and ANES require free registration, so download them from the original sites.

## Scripts (`scripts/`)

| File | What it does |
|---|---|
| `ess_model.py` | European Social Survey Round 11: codes a radical-right vote in 14 Western European countries (party family from the Chapel Hill Expert Survey 2024), fits a weighted logistic regression with country fixed effects, computes effects and group averages. |
| `ess_quiz.py` | The simplified Europe model used by the quiz (single survey questions). |
| `anes_model.py` | ANES 2024: weighted logistic regression of a Trump vote among Harris and Trump voters; the US quiz model. |
| `parlspeech_count.py` | Word counts and migration mentions in machine-translated ParlSpeech V2 speeches (Germany, Sweden, Denmark, Czechia). |
| `text.py` | Distinctive words (weighted log-odds with an informative prior, Monroe et al. 2008) for ParlSpeech, French manifestos and US speeches and platforms; topic shares in French manifestos. |
| `build_data.py` | Collects all results into `site_data.json`, the data the website reads. |

## Results (`results/`)

| File | Contents |
|---|---|
| `ess_results.json` | Europe model: coefficients, p-values, effect sizes, averages for radical-right and other voters. |
| `ess_quiz.json` | Europe quiz model coefficients and sample means. |
| `anes_results.json` | US model: coefficients, p-values, effect sizes, averages, sample means. |
| `parlspeech_wordcounts.json` | Word counts and yearly migration-mention counts per country. |
| `text_results.json` | Distinctive word lists and French topic shares. |
| `site_data.json` | Final data embedded in the website. |

## Data sources

- European Social Survey ERIC, ESS Round 11, edition 4.2
- American National Election Studies, ANES 2024 Time Series
- Chapel Hill Expert Survey 2024 and trend file 1999 to 2024
- Jabůrek, Černý, Rauh and Schwalbach, Machine-translated ParlSpeech V2, Harvard Dataverse (doi:10.7910/DVN/FNJCSB)
- French Manifesto Corpus, github.com/malojan/french_manifestos
- US convention speeches, inaugural addresses and 2024 party platforms, American Presidency Project

Scripts were written with AI assistance and use file paths from the working environment; change the paths to your own files before running.
