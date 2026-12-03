# Research and methods dossier — Ahlam 2027 notebook

**Status:** this is a design and reproducibility dossier, not experimental evidence. No full
experiment was run while preparing the notebook, and no improvement is promised. The only local
execution performed was a synthetic-data integration test with deterministic model stubs. It
verified orchestration, schemas, checkpoint/resume, metric plumbing, and artifact generation;
it did **not** validate MetricGAN+, Whisper, real-data performance, or any scientific hypothesis.

## 1. Research question and defensible contribution

The experiment asks whether a perceptual-quality improvement from speech enhancement translates
into better downstream ASR, and whether that relationship changes with language, input SNR,
environmental-noise regime, and the weight given to the enhanced waveform.

The strongest defensible contribution is the **joint, paired evaluation design**:

- English and Moroccan Darija are analyzed separately under identical mixture and decoding rules;
- every enhancer and alpha receives exactly the same noisy waveform for a given
  `(utterance, noise, SNR)`;
- alpha is a dose–response manipulation rather than a new enhancement algorithm;
- calibration/shift noise labels are crossed with language and SNR;
- corpus-level WER is paired with PESQ, STOI, ESTOI, SI-SDR, clean-reference ASR, and
  speaker-cluster uncertainty;
- the full pipeline is deterministic, checkpointed, and auditable.

This is **not** a claim to be the first enhancer–ASR study, the first observation-adding study,
or the first Darija ASR evaluation. A fresh literature and novelty search is still required at
submission time. In particular, Wang et al. already integrate pretrained enhancement and
recognition with an observation-adding coefficient and a learned bridge [10], and recent work
continues to analyze non-monotonic interpolation paths and ASR-specific degradation [19]. Our
contribution is the controlled bilingual evaluation and its reproducibility, not alpha itself.

## 2. What the literature changes in the design

### 2.1 Quality and recognition are different endpoints

MetricGAN+ was designed to optimize a metric-based discriminator and reports strong
VoiceBank–DEMAND results [1], but the model card explicitly limits any warranty off-dataset.
PESQ is a perceptual listening-quality predictor [5], STOI/ESTOI predict intelligibility under
specific degradation models [2,3], SI-SDR measures waveform distortion up to a scale [4], and WER
measures token edits after a particular ASR model and text normalizer. None is a sufficient
substitute for another.

Recent enhancer–ASR work shows why the distinction matters: gains on PESQ/STOI do not guarantee
Whisper WER gains, and observation adding can help by retaining noisy-speech information [10].
The original artifact-decomposition analysis identifies enhancement artifacts, rather than residual
noise alone, as a major cause of ASR degradation and motivates observation adding [16]. A 2025
systematic study of MetricGAN+ with modern ASR reports degradation across its medical-speech
conditions [17], while a 2026 real-world Dutch evaluation finds no statistically significant ASR
improvement from any tested enhancer over the noisy baseline [18]. A 2026 diagnostic study further
shows that the best interpolation strength can be ASR-dependent and non-monotonic [19]. These
results reinforce that enhancement benefit is an empirical question, not a premise.

Recent evaluation work also shows that ASR model choice, normalization, and catastrophic
hallucination outliers can materially change conclusions [14]. Accordingly, the notebook:

1. makes paired corpus-level WER the primary task endpoint;
2. reports quality and intelligibility metrics separately rather than combining them into a
   single score;
3. includes clean ASR, empty-output rates, and failure rates;
4. publishes both primary and basic text normalization results;
5. treats metric–WER correlations as secondary associations, not causal evidence.

### 2.2 Pairing is a correctness requirement, not a statistical refinement

The old notebook drew noise independently for the MetricGAN+ and Wiener rows. That would confound
enhancement method with noise segment and level. The new pipeline constructs one mixture per
`(utterance, noise_id, SNR)`, records its SHA-256, and uses it for every method and alpha. The
smoke test asserts that all conditions derived from a mixture have the same input hash.

### 2.3 Speaker dependence must be represented honestly

LibriSpeech supplies speaker IDs in its paths [6]. DODa's dataset card documents 12,743 items,
seven contributors, and index-to-contributor ranges [7]. Those ranges are release-level
documentation, not per-row speaker labels, so the notebook records this as a limitation. It does
not turn each utterance into a fictitious independent speaker.

Sampling is round-robin over speakers: 400 LibriSpeech items from the 40 `test-clean` speakers
(10 per speaker when the standard split is attached), and 300 DODa items spread over the seven
contributors (42–43 each). DODa extraction uses a deterministic 100% duration/transcript reserve before selecting the
final 300, avoiding a silent change in sample size if a clip is invalid.

Speaker-cluster resampling is used because sentence-level bootstrap intervals can be too
optimistic when the same speaker occurs repeatedly [11]. Seven DODa clusters remain a small
population; Darija intervals therefore support only cautious contributor-level generalization.

### 2.4 “Shifted” is an experimental label, not a training-membership claim

DEMAND provides the four acoustic environments [8]. The MetricGAN+ model card identifies
VoiceBank–DEMAND training [1,15]. Therefore DKITCHEN/NPARK versus STRAFFIC/TMETRO must not be
called “seen versus unseen” without inspecting the exact pretraining partition. The notebook uses
`calibration` and `shift` only as names for two environment groups and includes this warning in
the provenance and manuscript summary.

### 2.5 The classical condition must be described with its information advantage

The reference `oracle_wiener` uses the exact simulated noise waveform to estimate noise power.
It follows the decision-directed/Wiener family [13], with a 512-point STFT, 128-sample hop,
five-frame noise-power smoothing, and gain floor 0.05. This is a useful controlled reference but
is neither blind nor an upper bound. A MetricGAN+–oracle difference must not be described as a
fair comparison between two deployable denoisers.

## 3. Data and deterministic signal formation

| Component | Implementation |
|---|---|
| English | LibriSpeech `test-clean` when present, FLAC decoded to mono 16 kHz; transcript from the chapter `.trans.txt` |
| Darija | DODa indexed across all five parquet shards, selected audio decoded; corrected Arabic `darija_Arab_new`; Latin and English retained as metadata |
| Noise | One deterministically selected 16 kHz channel from each of DKITCHEN, NPARK, STRAFFIC, TMETRO |
| SNR | −5, 0, 5, 10, 15, 20 dB |
| Speech duration | 1–30 s after decoding |
| Mixture | Seeded temporal offset; RMS noise scaling; common gain for mixture and reference if peak limiting is needed |
| Alpha | 0, 0.5, 1; observation adding `(1-alpha)*noisy + alpha*enhanced` |
| ASR | `Systran/faster-whisper-tiny`, pinned revision, multilingual transcription, beam 5, temperature 0, VAD off |
| Text | Primary and basic WER, normalization-specific word denominators, and CER |

The DODa English translation is never the ASR target. Darija decoding uses `language="ar"` and
`task="transcribe"`, not `translate`. The corrected Arabic transcript is the primary reference;
Latin script remains available for a future explicitly defined sensitivity analysis.

The primary Darija normalizer applies NFKC, removes tatweel, combining marks and format
characters, folds documented alef/ya/hamza variants, and removes punctuation. The basic
normalizer retains those distinctions. These are lossy choices, so both WER versions and CER
are reported. WER can exceed one and must not be compared naively across languages with
different tokenization.

## 4. Factorial size and artifact contract

The full design has:

- 700 clean utterances (400 English, 300 Darija);
- 16,800 unique noisy mixtures: `700 × 4 × 6`;
- 100,800 balanced design rows: `16,800 × 2 enhancers × 3 alphas`;
- 84,000 unique scored audio conditions: five per mixture (one noisy plus two methods at two
  nonzero alphas);
- 84,700 ASR decodes including 700 clean references.

The manifest retains both alpha-zero design rows, but `audio_id` canonicalizes them to one noisy
condition. This preserves the factorial table without duplicating computation or creating
artificially different enhancer inputs.

There is one versioned CSV schema. `mix_id` identifies a paired mixture and `audio_id` identifies
a scored waveform. `noise_path` is used consistently; there is no CSV/parquet handoff and no
manual conversion. A design fingerprint covers sample identity, text, source indices, noise,
SNRs, model revisions, and schema version.

SQLite transactions make each mixture atomic across its condition rows and completion marker.
The design fingerprint also covers clean/noise paths and durations so a different corpus mount
cannot silently reuse an incompatible checkpoint.
Audit WAVs are a convenience subset and are not needed for metric computation. On rerun,
committed mixtures are skipped, unresolved mixtures are retried, mixtures containing a prior
condition-ASR exception are atomically reopened, and clean-ASR rows with a prior ASR error are
retried. A wall-clock guard stops cleanly between mixtures. The 600-minute guard
leaves room to resume within a 12-hour Kaggle session; actual runtime is hardware-dependent.

## 5. Smoke gate versus full evidence

The mandatory smoke profile uses 16 utterances, two noises, two SNRs, both methods, and all
alphas: 64 mixtures and 320 scored conditions. It checks finite metrics, PESQ coverage,
ASR success, shared input hashes, unique IDs, lengths, no-op resume, and deterministic forced
recomputation. It is intentionally a real-data gate.

Smoke outputs are stored under `smoke/` with an explicit warning. The analysis cell reads only
`full/results.sqlite`. No manuscript table or claim is generated until all of the following hold:

- 16,800/16,800 mixtures complete;
- 84,000/84,000 conditions present;
- 700/700 clean-ASR rows present;
- zero unresolved mixture failures, condition-ASR exceptions, or clean-ASR exceptions.

This strict gate avoids presenting a partially completed factorial design as a full result.

## 6. Statistical analysis plan

### Primary endpoint and contrasts

For condition $c$, corpus-level WER is
\[
\mathrm{WER}_c = \frac{\sum_i S_{ic}+D_{ic}+I_{ic}}{\sum_i N_i}.
\]
The primary effect is `WER(condition) − WER(noisy)` on the same mixtures, in percentage points;
negative values favor the condition. Four enhancement-versus-noisy contrasts per language are
primary. Two additional alpha contrasts per language (`alpha=1` versus `alpha=0.5`) characterize
the dose response.

Speakers are resampled with replacement and all of a selected speaker's paired outcomes enter
the replicate. This follows the speaker-based paired bootstrap logic used in recent enhancement /
recognition evaluation [18] and addresses the dependence that makes sentence-level bootstrap
intervals over-optimistic [11]. The primary contrasts use 10,000 bootstrap replicates; secondary
summaries use 2,000. Percentile 95% intervals and effect sizes are emphasized. A null-centered
two-sided bootstrap p-value is included, with Holm adjustment [12] within language across the six
WER contrasts.

### Secondary analyses

- PESQ, STOI, ESTOI and SI-SDR means with speaker-bootstrap intervals;
- CER, basic-normalized WER, empty-output and ASR-failure rates;
- WER trajectories over the six SNRs;
- calibration/shift summaries;
- per-utterance Spearman associations between quality metrics and WER;
- supportive Poisson GEE word-error models with log word-count offset and exchangeable speaker
  clusters, plus speaker-clustered OLS for quality outcomes;
- metric coverage and peak-gain summaries rather than silent deletion of failed metric values.

The GEE/OLS models are not substitutes for the paired bootstrap. Seven Darija clusters are too
few for dependable model-based standard errors, so those models are explicitly supportive.

## 7. Threats to validity and claims to avoid

1. **Synthetic additive noise:** there is no reverberation, measured room impulse response,
   microphone/channel variation, or Lombard adaptation.
2. **One channel per environment:** temporal offsets vary, but spatial/channel generalization
   is limited and environment is confounded with the selected channel.
3. **Small speaker population:** 40 English speakers and seven DODa contributors do not represent
   all English or Moroccan Darija speakers.
4. **Release-derived DODa speaker labels:** index ranges can change between releases.
5. **Oracle reference:** the classical condition receives privileged noise information.
6. **ASR specificity:** `whisper-tiny` is one model. Results do not automatically transfer to
   larger Whisper models or other ASR architectures.
7. **Normalization specificity:** Arabic orthographic folding can erase meaningful distinctions;
   English and Darija WER are not directly comparable.
8. **Three-point alpha grid:** it can reveal a coarse dose response but cannot identify a
   precisely optimized per-utterance coefficient.
9. **Pretraining opacity:** noise-role labels are not verified seen/unseen labels.
10. **No human listening test:** objective metrics do not establish human preference or actual
    intelligibility for Moroccan listeners.

## 8. Reproducibility and reporting checklist for the manuscript

Report the exact notebook version, dependency lock, model commits and hashes, dataset versions,
selected channels, speaker mapping, mixture seeds, decoding parameters, and both normalizers.
Include the clean-ASR table and metric coverage alongside enhancement results. Distinguish
calibration/shift design labels from pretraining membership. State that alpha is observation
adding. Include paired confidence intervals and absolute percentage-point effects, not only
p-values or relative percentages. Archive the generated CSV/SQLite outputs and figure scripts.

The notebook writes environment, provenance, model checksums, smoke checks, full run status, and
a final run report. `full/analysis/manuscript_summary.md` is auto-populated only after complete
coverage. Smoke output must never appear as a manuscript result.

## References

[1] Fu et al., *MetricGAN+: An Improved Version of MetricGAN for Speech Enhancement*,
Interspeech 2021, pp. 201–205. [1](https://www.isca-archive.org/interspeech_2021/fu21_interspeech.html)

[2] Taal et al., *An Algorithm for Intelligibility Prediction of Time–Frequency Weighted Noisy
Speech*, IEEE TASLP 19(7), 2125–2136, 2011. [2](https://doi.org/10.1109/TASL.2011.2114881)

[3] Jensen and Taal, *An Algorithm for Predicting the Intelligibility of Speech Masked by
Modulated Noise Maskers*, IEEE/ACM TASLP 24(11), 2009–2022, 2016.
[3](https://doi.org/10.1109/TASLP.2016.2585878)

[4] Le Roux et al., *SDR — Half-Baked or Well Done?*, ICASSP 2019, pp. 626–630.
[4](https://doi.org/10.1109/ICASSP.2019.8683855)

[5] ITU-T, *P.862.2: Wideband Extension to Recommendation P.862*.
[5](https://www.itu.int/rec/T-REC-P.862.2)

[6] Panayotov et al., *LibriSpeech: An ASR Corpus Based on Public Domain Audio Books*, ICASSP
2015, pp. 5206–5210. [6](https://doi.org/10.1109/ICASSP.2015.7178964)

[7] AtlasIA/BIDRY/ZAIDOUNE, *Moroccan Darija Speech Dataset* (DODa), dataset card and index
ranges. [7](https://www.kaggle.com/datasets/youneseloiarm/moroccan-darija-voice-dataset)

[8] Thiemann, Ito and Vincent, *The Diverse Environments Multichannel Acoustic Noise Database
(DEMAND)*, 2013. [8](https://doi.org/10.5281/zenodo.1227121)

[9] Radford et al., *Robust Speech Recognition via Large-Scale Weak Supervision*, 2022/2023.
[9](https://arxiv.org/abs/2212.04356)

[10] Wang et al., *Bridging the Gap: Integrating Pre-trained Speech Enhancement and Recognition
Models for Robust Speech Recognition*, EUSIPCO 2024.
[10](https://eurasip.org/Proceedings/Eusipco/Eusipco2024/pdfs/0000426.pdf)

[11] Bisani and Ney, *Bootstrap Estimates for Confidence Intervals in ASR Performance Evaluation*,
ICASSP 2004. [11](https://doi.org/10.1109/ICASSP.2004.1326009)

[12] Holm, *A Simple Sequentially Rejective Multiple Test Procedure*, Scandinavian Journal of
Statistics 6(2), 65–70, 1979. [12](https://doi.org/10.2307/4615733)

[13] Ephraim and Malah, *Speech Enhancement Using a Minimum Mean-Square Error Short-Time
Spectral Amplitude Estimator*, IEEE TASSP 32(6), 1109–1121, 1984.
[13](https://doi.org/10.1109/TASSP.1984.1164453)

[14] *Too Good to Be True: A Study on Modern Automatic Speech Recognition for the Evaluation of
Speech Enhancement*, 2026. [14](https://arxiv.org/html/2605.12107v1)

[15] SpeechBrain, *metricgan-plus-voicebank* model card. [15](https://huggingface.co/speechbrain/metricgan-plus-voicebank)

[16] Iwamoto et al., *How Bad Are Artifacts? Analyzing the Impact of Speech Enhancement Errors on
Speech Recognition Performance*, Interspeech 2022.
[16](https://www.isca-archive.org/interspeech_2022/iwamoto22_interspeech.pdf)

[17] Chondhekar et al., *When De-noising Hurts: A Systematic Study of Speech Enhancement Effects on
Modern Medical ASR Systems*, 2025. [17](https://arxiv.org/abs/2512.17562)

[18] *A Semi-Spontaneous Dutch Speech Dataset for Speech Enhancement and Speech Recognition*, 2026.
[18](https://arxiv.org/html/2603.09725)

[19] *Where Speech Enhancement Hurts Recognition: An Inference Time Polar Projection Diagnosis*,
2026. [19](https://arxiv.org/html/2607.11157v1)
