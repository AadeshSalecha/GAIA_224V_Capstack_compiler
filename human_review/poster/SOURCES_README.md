# fin poster draft — sources and reproduction

This is a **36 × 24 inch landscape, editable PowerPoint poster draft** following the supplied Stanford-maroon three-column structure. It contains **422 visible words**. The large center holds the method/worked example; side columns hold motivation, data, results, pending human review and next steps.

## Deliverables

- `fin_climate_finance_poster_draft.pptx` — editable text, workflow, data charts and QR modules, all native PowerPoint shapes.
- `fin_climate_finance_poster_draft.pdf` — one full-size print page.
- `fin_climate_finance_poster_preview.png` — 2400 × 1600 preview.
- `build_poster.py` — source and build script.
- `poster_text.txt` — exact visible copy for review.
- `poster_manifest.json` — dimensions, counts, frozen plotted values and shape-bounds check.

## Source scope

1. **User-supplied project report**, extracted read-only at `/workspace/artifacts/poster-plan/report-extracted.txt`: abstract; §§3–7; Tables 3–5; method and CGIF example in §4.
2. **Supplied structure template**: `/workspace/attachments/ee5c7947-65fd-49b7-878b-a19fc10ea2c1/poster-template-alice-kim.pptx`. Its maroon `#8C1515`, physical size and three-column structure are retained. The Stanford seal and template author/project placeholders are omitted; no affiliation is inferred from them.
3. **Approved poster instructions**: title, six sections, author/course line `Aadesh Salecha · CS224V`, public demo URL, frozen benchmark numbers and pending human-audit scope.
4. **Current repository status**, consulted only to distinguish the evaluated original system from the separately implemented reranking prototype. Its live counts and functional verification results are **not** substituted for report results.
5. **Hyfin claims guidance** was consulted for GAIA terminology and sourced-number discipline. The user's requested academic template style takes precedence over Hyfin palette/type guidance.

No grading key, grades CSV, live database, model API or new benchmark was consulted. The poster generator does not edit the supplied report or application source. No private dossiers, contact records or underlying datasets are copied into these artifacts.

## Frozen figures

| Poster figure / statement | Value | Source / interpretation |
|---|---:|---|
| Capital providers | 4,667 | Report §3.1; benchmark snapshot |
| Typed mandate clauses | Approximately 31,400 | Report §3.1; benchmark snapshot |
| Held-out deals / investors | 161 / 64 | Report §3.3; deal and derived clauses removed |
| Briefs / capital-stack slots | 7 / 11 | Report §3.3 |
| Top-10 recall: fin | 41% | Abstract, §5.2; all 161 held-out deals |
| Top-10 recall: SatIR only | 29% | Abstract, §5.2; same 161 deals |
| Top-10 recall: deal-count lookup | 36% | Abstract, §5.2; same 161 deals |
| GPT-supported claim share: fin | 93.9% | Report Table 4; reported **GPT**, not human; reconstructed archives, 88 rationales per method |
| GPT-supported claim share: SatIR@20 → LLM | 81.2% | Report Table 4; reported **GPT**, not human; reconstructed archives |
| GPT-supported claim share: SQL + web agent | 68.5% | Report Table 4; reported **GPT**, not human; reconstructed archives |
| Contradicted fin claims | None in this GPT audit | Report Table 4; reconstructed archives |
| True investors eliminated by missing-as-reject | 52 / 151 reaching the solver (34% rounded) | Report §5.3; denominator is the 151 true investors reaching the solver, not all 161 held-out deals |
| Restriction violations rejected with correct fact | 97 / 97 | Report §5.5; restrictions treated as validated in stress test |

The two charts use native vector rectangles whose widths are calculated from these literal values. Axis ranges are labeled (0–50% for recall; 0–100% for claim support). Recall point estimates use the report’s rounded percentages. No unprovided uncertainty intervals are drawn. Their numerical labels and bars remain editable; regenerate from the script to keep them synchronized.

The CGIF example is from report §4.3: Pakistan / USD 10M guarantee, tenor and currency unstated, an unvalidated ASEAN+3 restriction. USD 10M is the normalized ticket amount; the financing currency is unstated. It yields **inconclusive**, with a geography counterfactual. It does not claim a human has validated this restriction or that it justifies exclusion.

## Human preference review is pending

Both human-preference frames are intentionally empty: **no data marks, fake bars, values, numerical axes or confidence intervals**. “Awaiting completed review” and “HUMAN REVIEW PENDING” are visible. The study presents **23 matched comparison screens containing 69 original rationales, three methods, seven briefs and nine financing slots**. Each screen compares the same provider for the same brief and slot across all three methods. Comparisons come from providers common to the three methods' original top-eight recommendation lists; no new rationales are generated. The full report benchmark remains seven briefs/11 slots, separately labeled in the data section.

The reviewer selects the best and worst explanation, with explicit ties, skip and none-useful options. Notes remain optional. These are **explanation preferences**, not human judgments of grounding, factual accuracy, provider eligibility or overall capital-provider ranking. Older absolute usefulness/source-support ratings are preserved separately and are not converted into preference votes. No individual rating or private item-to-method mapping is read by this poster generator.

The design is identity-masked, single-author and exploratory. The author has prior familiarity with the systems, so masking does not establish independent evaluation. Selecting recommendations shared by all three methods improves comparison of explanations for the same institution, but restricts the sample; results cannot represent recommendations unique to a method. Any completed figure must report tie/skip/none-useful handling and denominators, and aggregate by original brief rather than treating the 69 rationales as independent observations.

The pending plot labels are **Preferred explanation share** and **Mean preference rank (lower is better)**. Human results must be inserted only after the actual preference review is completed and locked. The public QR remains `https://gaia-224v.pages.dev/`; the gated review flow is `https://gaia-capital-stack.pages.dev/review` and is not the QR destination.

### Grounding limitation

The numerical GPT claim-support values remain the supplied report's frozen values, unchanged. Their archived evidence packets are reconstructed archives, which do not establish a complete contemporaneous record of each original model input. The poster now labels the chart **Reported GPT claim support** and explicitly states that grounding uses reconstructed archives. These numbers must not be presented as human-confirmed factual accuracy or as an independent audit of exactly what the original models saw. The existing single-GPT-grader limitation is retained. This preference study adds no human grounding result.

The poster states the measured tradeoff: SatIR@20 → LLM and the SQL + web agent ranked more plausibly to the GPT grader. The evaluated system is the original **SatIR@300 → VERDICT**. The trace-based LLM reranking prototype is explicitly **not benchmarked here**.

## Reproduce

Python dependencies: `python-pptx`, `reportlab`, and, for rendering, `PyMuPDF`. Rendering requires LibreOffice `soffice` on PATH (the workspace runtime path is also supported).

```bash
python /workspace/artifacts/poster-draft/build_poster.py --render
```

For a different template location:

```bash
python build_poster.py --template /path/to/poster-template-alice-kim.pptx --render
```

The build writes only beside its script. It uses a temporary unique LibreOffice profile there, then removes it. It does not edit the input template. PowerPoint objects are all native shapes; changing bar-chart values through the script preserves precise geometry.

## Verification performed

- PPTX re-opened successfully; one slide, exactly 36 × 24 inches.
- 344 native editable shapes; zero picture objects.
- All shapes lie inside the slide bounds.
- PDF rendered at 2592 × 1728 points; preview at 2400 × 1600 pixels.
- Rendered PDF preserves all 422 words and all required numeric/pending labels.
- Visual inspection completed after fixing the header spacing and removing inherited theme shadows, including from QR modules.
- QR modules were generated with a standard QR encoder for the approved public URL. A QR decoder was unavailable; no scan verification is claimed.
