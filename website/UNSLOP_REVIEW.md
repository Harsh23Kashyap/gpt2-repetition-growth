# Unslop review

Checklist: Unslop signs list by Damir Sokolovsky (CC BY 4.0, commit 620163e). Screenshots looked at as images, 3 of 14: qa/screenshots/desktop-home.png, tablet-text-200.png and phone-text-250.png, from the QA run that passed 40 of 40 checks.

## Signs checked and found absent

- Surfaces and color: one warm paper surface and one raised step with a hairline; no gradients, glows or blobs. The green accent marks only the repeated sentences, the repeat line in the chart, the one primary link and focus rings.
- Type: headings at weight 400, sentence case everywhere, no wide-tracked uppercase labels, no italics for emphasis. Figures are mono with tabular digits in one format (three decimals).
- Icons: none used, no emoji.
- Copy: no greeting, no exclamation marks, no hype words; every comparison names its reference (copies of other text, the 30-document mean).
- Components: one chart with two series and a dashed mean, muted grid, mono tick labels; no pills or badges.
- Hero: an asymmetric split with a real saved completion from the run as the visual, one action.
- Motion: one user-started, six-step ladder playback, hidden under reduced motion.

## Signs found and fixed

- Hyphenation split the checker command and file names in the export note (check_ex-port.py) on desktop. Fixed by turning hyphenation off for code and transcripts.
- Earlier QA runs: the case select widened the page at phone width, a rotated axis label and the growth values were squeezed at 200% and 250% text, and the footer shifted when the data loaded (CLS 0.23 on mobile). Fixed with a full-width select, an axis note in HTML, a stacked fact list and a minimum page height.

## Not verified

The phone 250% screenshot is 22,427 px tall and was viewed scaled down to 35 px wide, so line-level legibility at that size was judged from the QA checks (no overflow, no squeezed text) rather than by eye.
