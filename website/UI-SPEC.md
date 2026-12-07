# UI spec: root finding in random nearest neighbour trees

## Audience and job

A reader who knows some probability (a theory faculty member or a student) and has two minutes. Their job: see what the paper proves about finding the root of a 1-NN tree on the circle, see what we measured when the covering step is removed, then open one real cohort tree and check the result for themselves.

## Research object and visual direction

The object is a tree grown on a circle: each new point joins its nearest earlier point, and the task is to name a small set of vertices that holds the first one. The page borrows the look of a seminar handout set on lined paper: warm off-white sheet, dark ink text, one claret ink for Algorithm 2 and a graphite grey for the metric rule. Two inks, one per rule, carry through the chart, the case table and the export, so the comparison reads the same everywhere.

## Type pairing

- Headings: Hoefler Text, then Iowan Old Style, then Georgia (system serif stacks, no downloads).
- Text and controls: Seravek, then Avenir Next, then system-ui.
- Figures and tree ids: Menlo, then ui-monospace, with tabular figures.
- Sizes: 1rem body, 1.25rem section headings, 1.75rem page title. Weights 400 and 600 only.

## Palette and contrast

| Role | Light | Dark |
|---|---|---|
| Sheet | #f7f4ee | #17140f |
| Ink text | #1f1b16 | #ece6dc |
| Muted text | #574f45 | #b9b0a3 |
| Algorithm 2 (accent) | #770325 | #f08aa2 |
| Metric rule | #4f5760 | #a9b2bc |
| Rule lines | #8a8174 | #8d8478 |

Every text pair clears 4.5:1 and every line pair clears 3:1; the declared pairs live in palette.json and the QA runner checks them.

## Spacing

4px base: 4, 8, 12, 16, 24, 32, 48. Sections are 48 apart, items inside a section 12 to 16 apart.

## Layout archetype

Handout split. First screen: on the left, the question, the headline finding with its denominator and the control result; on the right, the one measured chart. Below: the case inspector (the one application view), then disclosures for the paper, our extension, the reproduction, methods and limits, evidence and sources. One column under 56rem.

## Signature visualisation

Paired miss-count dots: for each budget k = 1, 2 and 3, one claret dot for Algorithm 2 and one graphite dot for the metric rule on a shared axis of misses out of 3000 trees, joined by a thin line whose length is the gap. Values come from claim C5.

## Control states

Buttons and selects: 44px minimum, 1px rule border, sheet fill; hover darkens the border to ink; focus is a 3px ink outline offset 2px; pressed buttons (aria-pressed true) fill with the accent and sheet text; disabled lowers contrast to the muted ink and keeps the label.

## Motion

One finite playback: "Step through k" highlights the rows k = 1, 2, 3 of the case table at 900 ms each, then stops. It starts only on click, pauses on hidden tabs and is replaced by a static view (all rows shown, Play hidden) under reduced motion. No other animation.

## Copy tone

Plain and specific, numbers with denominators, sentence case, no exclamation marks. Headline numbers are claim texts from claims.json rendered as written. Per-tree values in the case inspector come from the validated cohort rows.

## References used

1. Printed seminar handouts (lined sheet, serif headings): set the sheet colour, the rule lines and the serif heading face.
2. Tufte's dot plots in "The Visual Display of Quantitative Information": chose paired dots on a shared axis over grouped bars.
3. Figures 1 to 3 of the paper (trees drawn on the circle in thin ink): set the thin line weights and the two-ink restraint.
4. Unslop signs list (Damir Sokolovsky, CC BY 4.0): ruled out gradients, glows, pills and uppercase labels, and set the one-accent rule.
