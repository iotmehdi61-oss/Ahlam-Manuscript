# JTIT manuscript draft and figures

## Files

- `manuscript_jtit.tex` — anonymized research-article draft. It follows the JTIT-required section sequence and word/keyword limits where possible, but is a generic LaTeX article source rather than the journal's official class/template.
- `generate_manuscript_figures.py` — standalone Matplotlib script for the three figures currently supportable from saved notebook outputs.
- `figures/fig1_quality_metrics.{pdf,png}` — aggregate PESQ and STOI means by condition and language.
- `figures/fig2_wer_means.{pdf,png}` — aggregate WER means by condition and language.
- `figures/fig3_wer_contrasts.{pdf,png}` — notebook-reported paired WER contrasts and intervals.
- `RES_V1_EXTRACTED_RESULTS.md` — provenance notes and transcription of the output tables.

## Rebuild the figures

Requires Python 3.9+ and `matplotlib` (tested with a clean virtual environment):

```bash
python -m pip install matplotlib
python generate_manuscript_figures.py --outdir figures
```

The script emits vector PDF and 300-dpi PNG versions. Figure data are transcribed from the summary outputs embedded in `Res V1.ipynb`; they are not recomputed from the underlying observations.

## Before submission

1. Download JTIT's current official LaTeX template and transfer this draft into it; the journal prefers LaTeX template files. The journal also requests both a full version and an anonymized review PDF.
2. Replace author, affiliation, funding, conflict-of-interest, and CRediT placeholders with author-verified statements.
3. Verify every citation and bibliographic detail against the source publication.
4. Recover the Kaggle SQLite database and full analysis artifact directory if possible. Recompute the reported contrasts and investigate the statsmodels divide-by-zero/invalid-value warnings. The current manuscript labels the extracted values as provisional because these artifacts are unavailable.
5. Reconsider inferential wording for Darija given the seven-speaker/contributor sample and report uncertainty/sensitivity transparently.
6. Confirm abstract length, exact formatting, AI-use declaration wording, and any other submission requirements against the live JTIT instructions at submission time.
