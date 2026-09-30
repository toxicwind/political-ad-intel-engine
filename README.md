# political-ad-intel-engine

Python intelligence pipeline for forensic analysis of physical political
campaign direct mail: USPS presort/permit normalization, diffusion-artifact
(synthetic media) detection, campaign-finance entity resolution
(FEC / Colorado TRACER models), semantic contradiction scoring across
co-delivered mailers, and voter-file demographic receptivity profiling.

Zero third-party runtime dependencies — stdlib only.

## Layout

```
political_ad_intel/
  ocr_normalizer.py     USPS presort line, permit indicia, address plate,
                        disclaimer, and Gutenberg-zone layout parsing
  synthetic_detector.py diffusion typography / semantic-collision /
                        sheen / halftone heuristic detector
  campaign_finance.py   entity graph, transactions, messaging vectors,
                        donor-to-vector tracing
  contradiction_engine.py multi-mailer contradiction + signal-jamming metrics
  voter_profiler.py     Spanish-surname (Census) matching, TABOR fiscal
                        sensitivity, targeting-tier scoring
  pipeline.py           PoliticalAdIntelPipeline.run_comprehensive_audit
postal_spectre/         JS sibling module (USPS presort/indicia), kept in
                        place by design; the full JS engine lives in the
                        postal-spectre repos
```

## Run

```bash
python3 -m pytest tests/ -q
```

```python
from political_ad_intel import PoliticalAdIntelPipeline, VoterRecord

pipeline = PoliticalAdIntelPipeline()
report = pipeline.run_comprehensive_audit(
    raw_ocr_text=open("mailer_ocr.txt").read(),
    text_segments=["Make money fast from home with a hydraulic press"],
    voter_record=VoterRecord("V1", "Ortega", "Maria", "1234 W 100th Ave",
                             "80234", True, [68, 32], True, "U"),
    mail_batch=[...],
)
print(report.to_json())
```

Or as a console script after `pip install .`: `political-ad-intel`.

## Status

Working — 6/6 tests pass (2026-09-30 audit). Fixes applied:

- `RE_DISCLAIMER` had doubled escapes (`\\.`/`\\n`/`\\r`/`\\s` in a raw
  string), so the sponsor/registered-agent disclaimer **never matched**;
  `dossier.disclaimer` was always `None`. Fixed to single escapes —
  sponsor and agent now extract correctly.
- Test fixtures anonymized: the sample mailer previously contained a real
  residential name/address; replaced with synthetic values
  (assertions updated accordingly).

## Notes

- Heuristic engine, not ground truth: synthetic-probability scores and
  demographic tiers are investigative signals for analysts.
- Python 3.8+. MIT license.
