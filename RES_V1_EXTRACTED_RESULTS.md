# Results recovered from `Res V1.ipynb`

**Purpose:** Preserve the results that are visibly embedded in the notebook after the Kaggle working directory became unavailable. This is an extraction of saved notebook outputs, not a rerun or an independent audit of the experiment.

**Source:** `Res V1.ipynb` from `iotmehdi61-oss/Ahlam-Manuscript` on `main`; GitHub file blob SHA `4908c57da3915a9a57db622c6a17964f35dcc154` (uploaded in commit `c56087cc4f719ec1c9d85c5a1c56b096d7f9fadf`). The notebook reports version `1.0.2`.

## Run-completion records shown in the notebook

### Smoke profile

- Status: `complete` / smoke test passed (the notebook explicitly labels smoke as validation only, not manuscript results)
- Mixtures: 64/64
- Unique audio conditions: 320/320
- Clean ASR references: 16/16
- Mixture failures: 0
- Condition-ASR errors: 0
- Clean-ASR errors: 0
- Recorded elapsed time: 115.6 seconds
- Assertions shown: all metric finite fractions 1.0; maximum length delta 0 samples; resume no-op true; forced-recompute deterministic true; shared enhancer input true

### Full profile

- Status: `complete`
- Mixtures: 16,800/16,800
- Unique audio conditions: 84,000/84,000
- Clean ASR references: 700/700
- Mixture failures: 0
- Condition-ASR errors: 0
- Clean-ASR errors: 0
- Recorded elapsed time: 33,667.9 seconds (about 9 h 21 min)
- The notebook reports the analysis artifacts were written to `/kaggle/working/ahlam_artifacts/full/analysis`; that directory and the SQLite database are not included in this file.

The notebook reports the dataset sample as 400 English utterances from LibriSpeech and 300 Darija utterances from DODa, with 40 English speakers and 7 Darija contributors.

## Descriptive metrics printed by the notebook

These are the displayed aggregate means. WER is transcribed in the notebook's chosen normalization; verify the exact metric definition against the source analysis code before quoting it.

| Language | Condition | PESQ | STOI | WER |
|---|---|---:|---:|---:|
| Darija | Noisy | 1.807528 | 0.872792 | 1.319804 |
| Darija | MetricGAN+ α=0.5 | 2.152530 | 0.874119 | 1.422097 |
| Darija | MetricGAN+ α=1 | 2.307330 | 0.846924 | 1.568153 |
| Darija | Oracle Wiener α=0.5 | 2.132234 | 0.890259 | 1.260861 |
| Darija | Oracle Wiener α=1 | 2.633639 | 0.904072 | 1.220116 |
| English | Noisy | 1.857025 | 0.912171 | 0.117226 |
| English | MetricGAN+ α=0.5 | 2.340922 | 0.922322 | 0.122311 |
| English | MetricGAN+ α=1 | 2.577371 | 0.911218 | 0.181837 |
| English | Oracle Wiener α=0.5 | 2.256716 | 0.926484 | 0.101291 |
| English | Oracle Wiener α=1 | 2.825422 | 0.934339 | 0.086865 |

## Printed paired WER contrasts

Delta is `left - right`; negative values favor the left-hand condition (lower WER). The notebook labels the p-values as Holm-adjusted within language (`p_holm`).

| Language | Left condition | Right | Delta | 95% CI shown | p | Holm p |
|---|---|---|---:|---:|---:|---:|
| Darija | MetricGAN+ α=0.5 | Noisy | 0.102293 | [0.005652, 0.240809] | 0.064494 | 0.240376 |
| Darija | MetricGAN+ α=1 | Noisy | 0.248349 | [0.131055, 0.356485] | 0.000300 | 0.001500 |
| Darija | Oracle Wiener α=0.5 | Noisy | −0.058943 | [−0.114169, 0.010525] | 0.060294 | 0.240376 |
| Darija | Oracle Wiener α=1 | Noisy | −0.099689 | [−0.149427, −0.046014] | 0.000100 | 0.000600 |
| English | MetricGAN+ α=0.5 | Noisy | 0.005085 | [0.002234, 0.008154] | 0.001300 | 0.001300 |
| English | MetricGAN+ α=1 | Noisy | 0.064611 | [0.057226, 0.072650] | 0.000100 | 0.000600 |
| English | Oracle Wiener α=0.5 | Noisy | −0.015935 | [−0.018469, −0.013491] | 0.000100 | 0.000600 |
| English | Oracle Wiener α=1 | Noisy | −0.030361 | [−0.035993, −0.025429] | 0.000100 | 0.000600 |

## Caveats visible in the saved outputs

1. During analysis, `statsmodels` emitted divide-by-zero and invalid-value runtime warnings from its covariance-structure code. The saved output does not show that these warnings were investigated or that the affected models were validated.
2. The Darija sample has only seven speaker/contributor clusters. Cluster-bootstrap inference with so few independent clusters requires strong caution and sensitivity analysis.
3. This notebook contains aggregate tables and completion summaries, but not the raw paired rows, database, detailed bootstrap draws, or the generated artifact directory. Therefore the numeric results cannot be independently reproduced from this notebook alone.
4. Treat these as **recovered, reported outputs**, not independently verified manuscript findings. Preserve the original notebook and its provenance; do not silently edit the embedded outputs.
