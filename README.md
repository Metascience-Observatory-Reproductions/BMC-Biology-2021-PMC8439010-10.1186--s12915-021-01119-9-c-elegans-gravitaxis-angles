# Reproducing data in "Caenorhabditis elegans exhibits positive gravitaxis" with a random number generator

**Summary**

- In the paper's supplementary workbook ("Additional file 2: Raw Data"), **2,886 "Theta" cells** (angles, one decimal) on 8 sheets equal `180 × rand` (or `180 − 180 × rand` on two columns) from MATLAB's default random stream, the Mersenne Twister seeded with 5489. The screen's own report covered 2,120 of them; the other 766 (most of Fig.3b2 and the start of Fig. S25 (A)) were found in this review.
- All blocks are consecutive stretches of **one** stream of 1,275 draws, used from position 0 to 1,274 with no gap. The same positions are reused across sheets labelled as different animals: heat-shocked paralysed worms (Figs 3B, S11, S14), sodium-azide-paralysed worms (Fig. S13), the wild isolate AB1 (Fig. S25 (A)), *dop-2* and *cat-2(n4547)* mutants (Fig. S20 (A)) and *mec-3* worms on vertical agar (Fig. S29).
- The paper presents these angles as measured descent angles ("The raw data from our experiments is provided in an accompanying excel file"). It does not say that any values were generated.
- One cell (Fig.3b2 B256) holds the draw unrounded, `102.784657108388`, and is followed by the same draw rounded to `102.8`.
- 8,256 other angle cells in the workbook (all wild-type motile data, other mutants, and the 200 mm paralysed groups) do not match this stream.

## Paper

Wei-Long Chen, Hungtang Ko, Han-Sheng Chuang, David M. Raizen, Haim H. Bau, "Caenorhabditis elegans exhibits positive gravitaxis", *BMC Biology* 19, article 186 (2021).
DOI: [10.1186/s12915-021-01119-9](https://doi.org/10.1186/s12915-021-01119-9) · Europe PMC: [PMC8439010](https://europepmc.org/article/PMC/PMC8439010)

## Dataset

Additional file 2 (`12915_2021_1119_MOESM2_ESM.xlsx`) has one sheet per figure. Each block of columns is headed *Depth Beneath the Surface* (or *mins*), *Theta*, *Date*, *Location*, with a strain or treatment title above it. Methods, "Raw data": "The raw data from our experiments is provided in an accompanying excel file (Additional File 2: Raw Data). The excel sheets include the animal strain, place and date of the experiment, and the orientation angle as a function of the position of the animal's centroid beneath the liquid surface." Data availability: "All data generated or analyzed during this study are included in this published article and its supplementary information files."

Results, "Paralyzed animals do not align with the gravity direction": "Paralyzed animals did not align with the direction of gravity during downward sedimentation (heat-shocked: SI-Fig. S11 and S12, 4 mm < d < 100 mm, and Fig. 3B, 4 mm < d < 200 mm; sodium azide-paralyzed animals: Fig. S13, d = 100 mm and d = 200 mm, and unc-54: Fig. S14, d = 40 mm)."

The paper's only "random" wording concerns the animals' orientation ("characteristic of a uniform pdf in θ (random orientation)"). MATLAB is named for image processing, `ksdensity` and the KS test.

## Finding

`additional_file_2_theta.csv` transcribes every angle column of the workbook (11,262 rows, 25 sheets; `extract_csv.py` rebuilds it from `sources/`). The recipe, in MATLAB (positions are 0-based in the tables below, 1-based here):

```matlab
rng('default');            % a fresh MATLAB session: Mersenne Twister, seed 5489
u = rand(1275,1);          % one stream, positions 0..1274
theta = 180*u;             % degrees, printed to one decimal
% Fig. 3b1 and Fig. S11, rows 3-764:  theta(1:762)     (4, 12, 40, 60, 80, 100 mm, heat-shocked)
% Fig.3b2 rows 3-255: theta(763:1015); rows 257-516: theta(1016:1275)   (120-180 mm, heat-shocked)
% Fig. S13 rows 3-128: theta(1:126);   Fig. S14 rows 3-128: theta(253:378)
% Fig. S20 (A): 180 - theta(1:125) and 180 - theta(251:377)
```

- **Range and shape.** Every block is uniform on 0-180 degrees: the 1,275 draws have a share of 0.337 between 60 and 120 degrees (uniform: 0.333) and do not differ from a uniform distribution (KS p = 0.34), see check 4.
- **Stream positions.** Blocks are in the workbook's own order: Fig. 3b1 takes 0-761 (4 mm to 100 mm), Fig.3b2 continues at 762 (120 mm) through 1,274 (180 mm). Nothing in 0-1,274 is skipped. Details are in the table below.
- The article does not mention simulation for these values; they are labelled as orientation angles with a depth, date and place.
- Run `python replay.py` (NumPy only); it writes `compare.csv` and ends with
  `2886 of 2886 published cells reproduced (angles at the printed one decimal; one cell unrounded to 12 digits).`
  `octave --no-gui --quiet replay.m` ends with `2886 of 2886 published cells reproduced in MATLAB/Octave.`

| block | sheet | rows | cells | stream positions | map |
|---|---|---|---|---|---|
| 3b1 | Fig. 3b1 | B3-B764 | 762 | 0-761 | 180·u |
| S11 | Fig. S11 | B3-B764 | 762 | 0-761 | 180·u |
| 3b2-a | Fig.3b2 | B3-B255 | 253 | 762-1014 | 180·u |
| 3b2-b | Fig.3b2 | B257-B516 | 260 | 1015-1274 | 180·u |
| S13 | Fig. S13 | B3-B128 | 126 | 0-125 | 180·u |
| S14 | Fig. S14 | B3-B128 | 126 | 252-377 | 180·u |
| S20-dop-2 | Fig. S20 (A) | G3-G127 | 125 | 0-124 | 180 − 180·u |
| S20-n4547 | Fig. S20 (A) | V3-V129 | 127 | 250-376 | 180 − 180·u |
| S25A-4mm-a | Fig. S25 (A) | B3-B122 | 120 | 0-119 | 180·u |
| S25A-4mm-b | Fig. S25 (A) | B123-B127 | 5 | 376-380 | 180·u |
| S25A-12mm | Fig. S25 (A) | B128-B261 | 134 | 242-375 | 180·u |
| S29-420 | Fig. S29 | B3-B33 | 31 | 677-707 | 180·u |
| S29-440 | Fig. S29 | B34-B57 | 24 | 652-675 | 180·u |
| S29-460 | Fig. S29 | B58-B87 | 30 | 709-738 | 180·u |
| 3b2-unrounded | Fig.3b2 | B256 | 1 | 1015 | 180·u (12 digits) |

## Published vs generated values

First and last rows of each block (all cells: `compare.csv`).

<table>
<tr><th>block</th><th>sheet</th><th>cell</th><th>depth / time</th><th>stream position</th><th>Theta published</th><th>generated (as printed)</th><th>generated, exact</th></tr>
<tr><td>3b1</td><td>Fig. 3b1</td><td>B3</td><td>4 mm</td><td>0</td><td>146.7</td><td>146.7</td><td>146.6502635507722</td></tr>
<tr><td>3b1</td><td>Fig. 3b1</td><td>B4</td><td>4 mm</td><td>1</td><td>163.0</td><td>163.0</td><td>163.04254867361146</td></tr>
<tr><td>3b1</td><td>Fig. 3b1</td><td>B764</td><td>100 mm</td><td>761</td><td>16.2</td><td>16.2</td><td>16.180497139696513</td></tr>
<tr><td>3b2-a</td><td>Fig.3b2</td><td>B3</td><td>120 mm</td><td>762</td><td>14.6</td><td>14.6</td><td>14.55523616345646</td></tr>
<tr><td>3b2-a</td><td>Fig.3b2</td><td>B255</td><td>140 mm</td><td>1014</td><td>132.2</td><td>132.2</td><td>132.16134441479636</td></tr>
<tr><td>3b2-b</td><td>Fig.3b2</td><td>B257</td><td>160 mm</td><td>1015</td><td>102.8</td><td>102.8</td><td>102.7846571083882</td></tr>
<tr><td>3b2-b</td><td>Fig.3b2</td><td>B516</td><td>180 mm</td><td>1274</td><td>176.6</td><td>176.6</td><td>176.56265448843462</td></tr>
<tr><td>S13</td><td>Fig. S13</td><td>B3</td><td>100 mm</td><td>0</td><td>146.7</td><td>146.7</td><td>146.6502635507722</td></tr>
<tr><td>S13</td><td>Fig. S13</td><td>B128</td><td>100 mm</td><td>125</td><td>156.4</td><td>156.4</td><td>156.36504696543173</td></tr>
<tr><td>S14</td><td>Fig. S14</td><td>B3</td><td>40 mm</td><td>252</td><td>93.8</td><td>93.8</td><td>93.80444954472027</td></tr>
<tr><td>S14</td><td>Fig. S14</td><td>B128</td><td>40 mm</td><td>377</td><td>40.7</td><td>40.7</td><td>40.713782355481634</td></tr>
<tr><td>S20-dop-2</td><td>Fig. S20 (A)</td><td>G3</td><td>200 mm</td><td>0</td><td>33.3</td><td>33.3</td><td>33.349736449227805</td></tr>
<tr><td>S20-dop-2</td><td>Fig. S20 (A)</td><td>G127</td><td>200 mm</td><td>124</td><td>32.9</td><td>32.9</td><td>32.88542028238206</td></tr>
<tr><td>S20-n4547</td><td>Fig. S20 (A)</td><td>V3</td><td>200 mm</td><td>250</td><td>6.6</td><td>6.6</td><td>6.64406292835568</td></tr>
<tr><td>S20-n4547</td><td>Fig. S20 (A)</td><td>V129</td><td>200 mm</td><td>376</td><td>73.9</td><td>73.9</td><td>73.88865275488938</td></tr>
<tr><td>S25A-4mm-a</td><td>Fig. S25 (A)</td><td>B3</td><td>4 mm</td><td>0</td><td>146.7</td><td>146.7</td><td>146.6502635507722</td></tr>
<tr><td>S25A-4mm-a</td><td>Fig. S25 (A)</td><td>B122</td><td>4 mm</td><td>119</td><td>79.7</td><td>79.7</td><td>79.68208855958034</td></tr>
<tr><td>S25A-12mm</td><td>Fig. S25 (A)</td><td>B128</td><td>12 mm</td><td>242</td><td>144.2</td><td>144.2</td><td>144.18263209855297</td></tr>
<tr><td>S25A-12mm</td><td>Fig. S25 (A)</td><td>B261</td><td>12 mm</td><td>375</td><td>21.7</td><td>21.7</td><td>21.710090393489214</td></tr>
<tr><td>S29-420</td><td>Fig. S29</td><td>B3</td><td>420 min</td><td>677</td><td>9.4</td><td>9.4</td><td>9.374020251456532</td></tr>
<tr><td>S29-420</td><td>Fig. S29</td><td>B33</td><td>420 min</td><td>707</td><td>59.5</td><td>59.5</td><td>59.54921913659482</td></tr>
<tr><td>3b2-unrounded</td><td>Fig.3b2</td><td>B256</td><td>160 mm</td><td>1015</td><td>102.784657108388</td><td>102.7846571083882</td><td>102.7846571083882</td></tr>
</table>

## Supporting observations (`python checks.py`)

1. **Group sizes.** The group sizes in the sheets equal the N values in the Fig. 3 caption: heat-shocked 4, 12, 80, 140, 200 mm = 121, 131, 129, 128, 132; wild-type 145, 141, 132, 122, 124. The 200 mm heat-shocked group (132) is *not* among the reproduced cells.
2. **The same draws under different labels.** 762 of the 1,275 positions are used by two or more sheet columns. Fig. S14's "heat-shocked, 40 mm" column (dated 2020.01.06) holds the same 126 values as the 40 mm rows of Fig. 3b1 (dated 2019.05.13). Fig. S13 ("Sodium Azide", 100 mm, 2020.01.06) holds positions 0-125, i.e. the 4 mm heat-shocked values plus the first five 12 mm values. Fig. S20 (A) *dop-2* and *cat-2 (n4547)* (200 mm, 2020.11.07) hold 180 minus positions 0-124 and 250-376. Fig. S25 (A) AB1 4 mm and 12 mm (2019.05.08) hold positions 0-119 plus 376-380 and 242-375. Fig. S29 *mec-3* on vertical agar (2019.07.30) holds positions 652-675, 677-707 and 709-738, a subset of the heat-shocked 100 mm block (629-761), with 676 and 708 left out.
3. **An unrounded cell.** Fig.3b2 B256 is `102.784657108388`; 180 × draw 1015 is `102.7846571083882` (difference 2e-13). The next row, B257, is the same draw rounded to `102.8`. The group's count cell reads 134 (the sheet's `COUNT` includes B256) for 133 distinct draws.
4. **Shape.** The paper models paralysed animals with λ→0, which it writes as the density ½ sin(π−θ) (Methods, "Directional statistics"). The reproduced draws are uniform in θ instead: against the cdf (1−cos θ)/2 the pooled KS p is 2.7e-16 (for the ten reproduced heat-shocked depth groups, between 1e-6 and 0.16). The unmatched 200 mm paralysed group (132 values) has a share of 0.41 between 60 and 120 degrees.
5. **What does not match.** 8,256 angle cells in 77 groups lie outside the reproduced blocks. None sits in a run of 4 or more consecutive draws of the stream (positions 0-19,999, either mapping). A rank-correlation search for a monotone transform of the stream (30,000 positions) finds nothing above chance level (largest z = 5.1 against about 5.5 expected for the best of 77 × 30,000 tests). The detector's default CPU matchers (ordered, sorted and trend; not the GPU `--deep` pass) were also run on these 77 groups in seven files (677 sequences) and reported no hit; the inputs and JSON outputs are in `screen/`.
6. **Text statistics.** Means and SDs the text gives for unmatched columns recompute from the sheet: ADD 113 ± 53 (N = 70), M9DD 88 ± 56 (N = 84), AM9DD 133 ± 47 (N = 77), *unc-54* N = 52. For the reproduced blocks the text gives only the N values above and "λ of paralyzed animals ranged from 0.004 to 0.30".

## Not explained

- The 200 mm heat-shocked group (Fig.3b2, 132 values), the 200 mm sodium-azide group (Fig. S13, 122), *unc-54* (Fig. S14, 52), *dop-1*, *dop-3*, *cat-2 (e1112)* (Fig. S20 (A)) and AB1 at 40-100 mm (Fig. S25 (A)) do not match this stream. They may be measurements, or generated some other way.
- Why the draws at positions 676 and 708 are absent from Fig. S29, and why AB1 4 mm rows 123-127 continue the 12 mm block's stream.
- Why B256 holds an unrounded copy of a draw.
- The λ values of Fig. 3B (the fit is described only as a fit of the cdf; not recomputed).
- Whether the sheets were built for display, or how the values came to be in the workbook. The repository establishes a numerical match only.

## Open checks

- The bioRxiv preprint of the same work (doi 10.1101/658229, posted 2019-06-03, "Caenorhabditis elegans Exhibits Positive Gravitaxis", same authors) could not be retrieved (HTTP 429), so its paralysed-animal data are not compared.
- Additional file 1 (Figs S1-S30, Tables S1-S3, including the KS tests in Table S3 and Fig. S12) is not in the paper folder, so it was not checked.

## Status

- Found with `rngdetect` version 0.1.0 (PMC Open Access supplementary-spreadsheet screen, 2026-11-14).
- Reviewer verdict: *pending*.
- The authors and the journal have not been contacted.
- This repository documents a reproducible numerical match and does not establish how or why the values entered the paper.

## About this reproduction

This repository documents one paper. A short script reproduces values that the paper presents as data or results exactly from a standard random-number generator with a well-known seed. The scripts are self-contained (NumPy, and MATLAB/GNU Octave or R where the authors probably used that language), so you do not need to trust any detection tool: run them and compare the output with the published values.

The match was replayed independently and reviewed against the paper's text. The scripts and this write-up were prepared with AI assistance (Claude Sonnet 5.5); `replay.py` fails unless every cell it reports as reproduced equals the published value, and any published cell that does not reproduce is listed under "Not explained".

**Reading it.** A reproduced column shows that the published numbers equal a generator's output. It does not show how they got there. There can be innocent explanations, such as a placeholder table left in by mistake, a disclosed simulation we missed, or undisclosed anonymisation. The sections above state what the paper says about the values and what is still unexplained.

<!-- rngdetect-kit:start -->
## Generator details

Every block the `rngdetect` screen matched in this paper, with the call that regenerates it.
`rngdetect_replay_kit/` replays each block in a fresh session and checks it cell by cell against the
published values (`published_values.csv` gives each value's sheet and cell). The kit is
written automatically from the screen's fits and covers only those blocks; the sections above
cover the rest of the reproduction.

| block | where | Python (NumPy) | MATLAB / R | stream positions | values reproduced |
|---|---|---|---|---|---|
| F1B1 | 12915_2021_1119_MOESM2_ESM.xlsx [Fig. 3b1], column 'Theta' | `np.random.seed(5489)`, then `0 + 180 * np.random.random_sample(762)` | `rng('default')`, then `0 + 180 * rand(762, 1)` | 0–761 | 762 of 762 |
| F2B1 | 12915_2021_1119_MOESM2_ESM.xlsx [Fig. S11], column 'Theta' | `np.random.seed(5489)`, then `0 + 180 * np.random.random_sample(762)` | `rng('default')`, then `0 + 180 * rand(762, 1)` | 0–761 | 762 of 762 |
| F3B1 | 12915_2021_1119_MOESM2_ESM.xlsx [Fig. S13], column 'Theta' | `np.random.seed(5489)`, then `0 + 180 * np.random.random_sample(126)` | `rng('default')`, then `0 + 180 * rand(126, 1)` | 0–125 | 126 of 126 |
| F4B1 | 12915_2021_1119_MOESM2_ESM.xlsx [Fig. S14], column 'Theta' | `np.random.seed(5489)`, then `0 + 180 * np.random.random_sample(378)` | `rng('default')`, then `0 + 180 * rand(378, 1)` | 252–377 | 126 of 126 |
| F5B1 | 12915_2021_1119_MOESM2_ESM.xlsx [Fig. S20 (A)], column 'Theta' | `np.random.seed(5489)`, then `180 + -180 * np.random.random_sample(377)` | `rng('default')`, then `180 + -180 * rand(377, 1)` | 250–376 | 127 of 127 |
| F5B2 | 12915_2021_1119_MOESM2_ESM.xlsx [Fig. S20 (A)], column 'Theta' | `np.random.seed(5489)`, then `180 + -180 * np.random.random_sample(125)` | `rng('default')`, then `180 + -180 * rand(125, 1)` | 0–124 | 125 of 125 |
| F6B1 | 12915_2021_1119_MOESM2_ESM.xlsx [Fig. S29], column 'Theta' | `np.random.seed(5489)`, then `0 + 180 * np.random.random_sample(708)` | `rng('default')`, then `0 + 180 * rand(708, 1)` | 677–707 | 31 of 31 |
| F6B2 | 12915_2021_1119_MOESM2_ESM.xlsx [Fig. S29], column 'Theta' | `np.random.seed(5489)`, then `0 + 180 * np.random.random_sample(739)` | `rng('default')`, then `0 + 180 * rand(739, 1)` | 709–738 | 30 of 30 |
| F6B3 | 12915_2021_1119_MOESM2_ESM.xlsx [Fig. S29], column 'Theta' | `np.random.seed(5489)`, then `0 + 180 * np.random.random_sample(676)` | `rng('default')`, then `0 + 180 * rand(676, 1)` | 652–675 | 24 of 24 |
| F7B1 | 12915_2021_1119_MOESM2_ESM.xlsx [Fig.3b2], column 'Theta' | `np.random.seed(5489)`, then `0 + 180 * np.random.random_sample(880)` | `rng('default')`, then `0 + 180 * rand(880, 1)` | 873–879 | 7 of 7 |

- **Stream positions** are 0-based draws after seeding. A block starting at position *k* takes
  the values that follow the first *k* draws; the code draws through the block's last position
  and keeps the block's slice (see `replay.py`).
- **Consecutive blocks.** Blocks under one seed whose positions follow on from each other are
  consistent with one run of the generator drawing them in order.
- **MATLAB.** `rng(seed); rand` gives the same stream as NumPy's `RandomState(seed).random_sample`;
  `rng('default')` is seed 5489. `replay.m` runs in MATLAB and in GNU Octave (Octave loads the
  MT19937 state file).
<!-- rngdetect-kit:end -->

## Files

| file | contents |
|---|---|
| `README.md` | this write-up |
| `additional_file_2_theta.csv` | transcription of every angle column of Additional file 2 |
| `extract_csv.py` | rebuilds the CSV from `sources/12915_2021_1119_MOESM2_ESM.xlsx` (standard library only) |
| `replay.py` | regenerates the 2,886 cells with NumPy, writes `compare.csv`, exits non-zero on a mismatch |
| `replay.m`, `mt19937_seed5489_state.txt` | the same in MATLAB / GNU Octave |
| `compare.csv` | published, generated (exact) and difference for every reproduced cell |
| `checks.py` | the supporting observations above |
| `screen/` | the unmatched angle groups as seven CSVs and the `rngdetect screen` JSON output for each (no hits) |
| `requirements.txt` | `numpy`, `scipy` (for `checks.py`) |
| `rngdetect_replay_kit/` | the `rngdetect` replay kit: `published_values.csv` (each matched value with its sheet and cell), `replay.py`, `replay.m` (MATLAB/Octave), and the `compare.csv` they write |

## Run

```
pip install -r requirements.txt
python replay.py
python checks.py
octave --no-gui --quiet replay.m
cd rngdetect_replay_kit && python replay.py && octave --no-gui --quiet replay.m
```

**Funding stated** (Funding). "WLC was funded by the Ministry of Science and Technology of Taiwan (grant 108-2628-E-006-002-MY3), the Ministry of Education of Taiwan, Global Networking Talent 3.0 Plan (GNT3.0), and the Medical Device Innovation Center, National Cheng Kung University. The funders did not participate in the design of the study or the collection, analysis, and interpretation of data and in writing the manuscript."

## Important

Findings discussed in this README file are presented for informational purposes only. Nothing shown or expressed is intended to be an accusation of misconduct against any party, nor should be used in place of an independent investigation by responsible authorities. We believe the material included here is accurate; however, this material has not been independently verified, audited, or tested. We cannot and do not guarantee that it is error-free. Everything here is based on publicly available information, which may be incomplete or in error. Additional information, such as raw data or clarification by the authors, could affect the information presented and any concerns expressed. So far as we know, none of the authors involved in the production of this material have any financial conflicts of interest with the research or researchers discussed.
