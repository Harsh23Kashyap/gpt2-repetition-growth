# UI spec

## Audience and job

A reader who knows language models and wants to see, in a few minutes, whether "a repeated phrase becomes more likely each time it repeats" holds across documents. The page has two halves. The paper half says what The Curious Case of Neural Text Degeneration set out to do, its method in plain terms, and how close our fresh repetition count came. Our half says what we added (a copy-growth measure against a matched control), the result on 30 documents, and gives one application: pick a real document, read its four completions, see its copy ladder beside the cohort mean, and export a case record that `tools/check_export.py` accepts.

## Visual direction from the research object

The object is a transcript that starts to loop. The page reads like a typed transcript sheet: plain warm paper, a typewriter face for headings, a reading serif for prose, and mono figures. The one accent is a dark ribbon green, used for the repeated span in a looping completion and for the repeat line in the chart. Nothing else is green.

## Type pairing

- Headings: American Typewriter, falling back to Courier New, then serif. Weight 400 or 500 only.
- Text: Charter, then Georgia, then serif. 1.0625rem, line height 1.55.
- Figures and completions: Menlo, then ui-monospace. Tabular figures.

## Palette with contrast

Light: page #f7f4ec, raised #fffdf7, text #1e1c18, muted text #5a554b, hairline #d8d2c4, accent #155540, control line #6b6458. Dark: page #16150f, raised #1f1d17, text #ece7db, muted #b3ac9c, hairline #3a372e, accent #7fc8a6, control #a59f90. Every text and line pair is in `palette.json` and checked by `prt contrast` (text 4.5:1, large text and lines 3:1).

## Spacing

A 4px base: 4, 8, 12, 16, 24, 32, 48. Gaps inside a group are 8 or 12, gaps between sections 48. Measure limited to 68ch for prose.

## Layout archetype

Transcript split. First screen: left column holds the question, what the paper showed, our headline result with its denominator, the control result and one action (go to the case viewer); right column holds one saved greedy completion from the evaluation cohort with its loop marked. Below, disclosures in this order: the paper, what we reproduced, our extension and its result, the case viewer, methods and limits, evidence, sources and licenses. Under 900px the columns stack.

## Signature visualisation

The copy ladder: for one document, the mean per-token log probability of a 20-token segment after 0 to 5 earlier copies of itself (the repeat line, accent, stepped) against the same segment after 0 to 5 copies of other text (the control line, muted). A thin dashed pair of lines shows the 30-document means for comparison. This is the one measured chart.

## Control states

Buttons and the select are at least 44px tall, with a 2px focus ring in the accent offset by 2px. Hover changes the surface by one step. Disabled controls are not used. The playback button reads Play, Pause or Replay.

## Motion

One user-started playback draws the ladder from 0 to 5 copies, one step every 500 ms, six steps, then stops. It pauses on a hidden tab. Under reduced motion the play button is hidden and the full ladder is shown at once. No other motion.

## Copy tone

Plain, specific sentences with denominators. Headings name their own setting (for example "Our extension: GPT-2 small, 30 documents"), so no claim about one condition sits under a heading about another. Every summary number comes from `claims.json`. Per-document values and completion text in the case viewer come from the validated raw results through `build/project_data.py`, and `build/check_projection.py` recomputes them.

## References used

1. The paper's Figure 4 (repeated phrase probability rising with each repetition): chose a per-copy ladder as the signature instead of a bar chart.
2. A typed lab transcript sheet: chose the typewriter heading face and the warm paper surface.
3. Unslop signs list (Damir Sokolovsky, CC BY 4.0): one accent used for one meaning, no gradients, sentence-case labels, weights 400 and 500.
4. The paper's Table 1 (repetition percentages by decoder): the reproduction section reports our counts beside the paper's percentages in one plain list.
