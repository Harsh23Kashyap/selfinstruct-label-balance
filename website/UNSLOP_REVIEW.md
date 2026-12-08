# Unslop review

Signs list: Unslop by Damir Sokolovsky, CC BY 4.0, commit 620163e. Screenshots opened: desktop-home, tablet-text-200, phone-text-250 (3 of 3 allowed).

## Audit

Light slop. The page already had one neutral surface, one graphite accent, no gradients, glows, emoji, badges or pulsing elements, sentence-case labels and one chart.

Signs found:

- Copy: the "Saved results loaded" status line sat at body size above the headline and read as page content.
- Type: automatic hyphenation split words in the finding paragraphs ("in-stances"), which made the main sentence harder to read.
- Spacing (found by QA, not by eye): 24 px side padding plus a 2rem minimum headline left the headline and the saved-task caption squeezed at 250% text on a phone.

## Fixes

- Status line kept as a live region (screen readers still hear it) but set in small muted text. A visually hidden version failed the QA squeeze check, so it stays visible.
- Hyphenation turned off for the first-screen and case-viewer paragraphs.
- Side padding set to max(16px, 3vw) and the headline minimum lowered to 1.75rem.

## Checked and left as is

- The accent appears in the interval strokes, the yes marks and the case rules only.
- The chart has one series per row, a muted axis with three mono labels, and a dashed stroke for the descriptive control.
- At 200% and 250% text the chart and table scroll inside named regions; the table repeats every chart value.

## Final QA

`node qa.mjs` passed 38 of 38 checks after the fixes. Earlier failing reports are in qa/history.
