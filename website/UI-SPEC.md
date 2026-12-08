# UI spec: yes/no labels in Self-Instruct

## Audience and job

A reader who knows instruction tuning, or wants to: a professor, a student, a reviewer. In under a minute they should learn the question (does output-first generation in Self-Instruct give balanced yes/no labels?), the answer with its denominator, and the control. Then they can open one real generated task, read every instance and its label, compare it with a second task and export the comparison.

## Visual direction from the research object

The object is a tally: a model writes a label first, then an input that fits it, and we count the yes and no marks per task. The page is a tally sheet in graphite on off-white paper. Yes marks are filled pencil squares, no marks are open squares, so the two never depend on color. The accent is graphite #555566, the color of pencil lead, used for the interval strokes and the selected case only.

## Type pairing

Didot for headings at weight 400 (falls back to Bodoni 72, then Georgia). Seravek for text and controls (falls back to Avenir Next, then system sans). Menlo for figures, labels and the generated text, so model output reads as quoted data.

## Palette with contrast

Light: paper #faf8f2, ink #1d1d24 (15.8:1), muted ink #55556a (6.8:1), graphite accent #555566 (6.9:1), margin band fill #e8e5da, rules drawn in ink at low opacity, decorative only; every UI edge uses ink or accent.
Dark: paper #17171c, ink #ecebe4, muted #b0afbd, accent #a9a9bd. Every pair is listed in palette.json and checked by `prt contrast`.

## Spacing

4 px base: 4, 8, 12, 16, 24, 32, 48. Reading column 68ch. Sections separated by 48, items inside by 12.

## Layout archetype

Tally-sheet split. First screen: left column holds the question, the finding with its denominator, the control and one action (open the case viewer); right column holds one saved task's pencil tally. Below: the interval ruler (the one measured chart), then the case viewer (the one application view), then disclosures for the paper, the reproduction, the extension, methods and limits, evidence, sources and licenses.

## Signature visualisation

Pencil interval ruler: a horizontal axis from 0.44 to 0.56 with the registered margin 0.45 to 0.55 as a pale band. Each of the four yes-share estimates is a graphite stroke for its 95% interval with a small tick at the point estimate, labelled by its setting. The SuperNI stroke is drawn dashed because it is descriptive only.

## Control states

Buttons and selects: 44 px minimum, 1 px ink border, 2 px graphite focus ring offset 2 px. Hover darkens the surface one step. Pressed: surface step plus inset border. Disabled: muted ink, no pointer. Selected case row: accent left rule 4 px and bold label.

## Motion

One user-started playback: "Draw intervals" draws the four strokes one at a time, 600 ms each, then stops. Pause button stops it, a hidden tab pauses it, reduced motion hides the button and draws all four at once. No other motion.

## Copy tone

Plain declarative sentences, the denominator next to every share, the caveat beside the claim it limits. No exclamation marks, no hype, sentence-case labels.

## References used

1. Edward Tufte, range-frame and dot-dash plots: decided the bare ruler with no box and no gridlines.
2. Paper tally sheets used for vote counting: decided filled and open squares for yes and no.
3. The Self-Instruct paper's own Figure 4 and Table 1 typesetting: decided serif headings with monospaced figures.
4. Unslop signs list (Damir Sokolovsky): decided one accent used twice, no uppercase tracked labels, one chart.
