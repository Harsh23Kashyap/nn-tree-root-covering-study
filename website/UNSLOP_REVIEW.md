# Unslop review

Checked against the Unslop signs list (Damir Sokolovsky, CC BY 4.0, commit 620163e). Three QA screenshots were opened as images: desktop-home.png from the first QA run, then tablet-text-200.png and phone-text-250.png from the second run, viewed side by side as one image.

## Signs found and fixed

- Type: the heading serif drew old-style figures, so "k = 2" in headings read like "k = z". Fixed with lining figures on headings, the finding, the verdict, the summaries and the chart title.
- Components (chart): the axis ran to 3000 while the largest value is 829, so all six dots sat in the left quarter and the gaps were hard to read. The axis now runs to just above the largest count, with "0" at the left and "misses of 3000" at the right, so no unshown tick value is printed.
- Copy: a set size of 0 at k = 1 looked like a data error. The cell now reads "0 (empty set)", which matches claim C10.
- Type: the command in the export hint was hyphenated by the browser ("web-site"). Code now breaks without hyphens.
- Layout at 250% text: the page title had been capped smaller than the section headings. It now stays at least as large as a section heading.

## Signs checked and absent

No gradients, glows, blobs, glass cards, emoji, sparkles, badges, pills, uppercase tracked labels, exclamation marks, hype words or pulsing elements. One accent (claret) marks Algorithm 2 and the pressed control; the metric rule is graphite. Weights 400 and 600 only. Hover changes the border colour; press scales to 0.98; the only motion is the user-started, three-step row highlight.

## QA fixes from the first run

- Phone at 250% text: the tree select had a fixed minimum width and pushed the page sideways. It now shrinks to its column.
- Phone at 250% text: the title was squeezed into a narrow column. The title size and side padding now scale with the viewport.
- Lighthouse layout shift (0.20 mobile, 0.13 desktop): the footer jumped when the results appeared. The main area now reserves a full screen height.

## Not verified

No spoken screen-reader session and no usability test with people.
