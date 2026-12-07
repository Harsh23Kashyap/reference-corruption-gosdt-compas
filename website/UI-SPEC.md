# UI spec: the crossing of the guessed root bound

Written before any markup. The page reports one study of GOSDT's lower-bound guess (McTavish et al., AAAI 2022) and carries both halves: the paper and how close our dose-0 run came, then our extension and an application over its 40 recorded cells.

## Audience and job

- Readers: a decision-tree optimization researcher (the paper's authors or their students) and a reviewer who wants to check one number fast.
- Job of the page: answer one question in the first screen (how much reference error the lower-bound guess absorbs on COMPAS before the returned tree gets worse) with denominators, show the no-guess control beside it, and let the reader open any one fold-dose cell, compare it with its control and export it with provenance.
- Not the job: ranking people or describing the COMPAS population. The dataset is named and cited, never illustrated.

## Direction

- Product: a study page that shows where a guessed lower bound starts to cost objective, for researchers who know GOSDT.
- Character: exact, procedural, quietly dry.
- World: line-printer output from a solver batch. Fan-fold paper with pale green bars, run lines in a monospaced face, a pencil ring around the line that matters.
- Moment: the crossing chart. It is the only rich element on the page.
- Signature: the pale green-bar stripe, used only where the protocol draws a band (the 0.005 band past the crossing, the 0.001 tie band, and alternate run lines in the ledger).

## Type pairing

- Lucida Grande for headings and text (fallbacks Lucida Sans Unicode, Verdana, sans-serif). It reads like a systems lab's terminal era and holds up at small sizes.
- Andale Mono for figures, run lines and chart labels (fallbacks Menlo, DejaVu Sans Mono, monospace), with tabular figures.
- Weight 400 everywhere. Hierarchy from size and color. No uppercase labels, no italic for emphasis.
- Scale (1.25 ratio from 16px): 13, 14, 16, 18, 20, 25, 40. The h1 is 40px on desktop and 24px under 40rem, where h2 drops from 25px to 20px. Body line height 1.6 (1.5 under 40rem), headings 1.2. Reading measure capped at 68ch.

## Palette with contrast

One neutral ramp tinted toward moss, one accent. Ratios are WCAG 2.2 and are checked by `python3 -m prt contrast website/palette.json`.

| Role | Light | Dark | Ratio on paper (light / dark) |
|---|---|---|---|
| paper (page) | #f9f9f3 | #161913 | |
| bar (green-bar stripe, raised surface) | #e8eedb | #20261b | |
| ink (primary text, marks) | #22261d | #e6e9de | 14.58 / 14.44 |
| ink-2 (secondary text) | #454c3d | #c3c9b8 | 8.44 / 10.46 |
| muted (captions, axis labels) | #596050 | #a4ab97 | 6.18 / 7.48 |
| accent (selection ring, links, the one action) | #556731 | #a9bf73 | 5.90 / 8.78 |
| rule (axes, dashed band edges) | #7a816f | #7f8873 | 3.82 / 4.80 |

On the bar surface every text role stays at 5.25 or more in light and 6.53 or more in dark. Paper text on the accent button is 5.90 light and 8.78 dark. The accent is registered as #556731 and was claimed in the design registry before building.

## Spacing

4px grid, steps 4, 8, 16, 24, 32, 48, 64. Inside a group 8 or 16, between groups 32, between sections 64. Page edges 16 under 40rem, 24 up to 48rem, 32 above. Controls are at least 44px tall. Radius 4 on controls, 8 on the evidence panel; nothing is a pill.

## Layout archetype

Line-printer run sheet split.

1. First screen: left column holds the question (h1), the finding with denominators and the control result; right column holds one saved run line (fold 3 at dose 0.02) rendered from data.json, and one action that opens it in the ledger.
2. The paper: what it does in plain terms, then "Reproduced at dose 0" with the two claims that say how close our run came to Table 6.
3. Extended and measured: one sentence, the crossing chart and the rule's hit count.
4. The application: one sentence, then the one application view: a fold chooser, the fold's run ledger, the evidence panel comparing the guessed tree with the control, playback and export. The ledger and the evidence panel sit side by side from 80rem, where the ledger column holds all 8 columns of the run table, and the panel goes below the ledger under that. The comparison table keeps its three columns inside the panel from a 360px phone up: the measure labels wrap, and under 24em the values wrap too. A table or chart that is still wider than its region gets a muted line under it, "Scroll sideways for the rest of the table" (or chart), because overlay scrollbars hide that cue.
5. Disclosures: application, extension, reproduction, methods and limits, evidence, sources and licenses. Secondary claims live here under headings that name their setting.

Each of sections 2 to 4 opens with its own statement, so what was reproduced, what was extended and measured, and what the application does are stated separately.

Height budget: at 250% text on a 390px phone the page has to stay under 16,384px, the height at which a full-page capture starts repeating tiles. The phone type scale (h1 1.5rem, h2 1.25rem, body line height 1.5), 16px page edges, one-line rows in the comparison table once its panel is under 16em wide, and the disclosures keep it there.

```
+---------------------------------------------+-------------------------+
| On COMPAS, how much reference error can     | Saved run line          |
| GOSDT's lower-bound guess absorb ...?       | Fold 3, dose 0.02       |
| Below the crossing ... 15 of 15             | root bound past optimum |
| Above the crossing ... 21 of 23             | rule says, observed     |
| Control: no lower-bound guess ...           |                         |
| [Open the saved run line in the ledger]     |                         |
+---------------------------------------------+-------------------------+
| The paper ... Reproduced at dose 0 (Table 6)                          |
| Extended and measured ... crossing chart (one measured chart)         |
| The application: [Fold 0..4]  run ledger | evidence: guess vs control |
| Details: six disclosures                                              |
+-----------------------------------------------------------------------+
```

## Signature visualisation

The crossing chart, drawn from the study's own rule. Each of the 40 fold-dose cells is placed by x = guessed root bound e(p) + λ minus the no-guess optimum R_th, and y = ΔR, the objective the guessed tree lost. Both axes use a signed log scale with a linear core of 0.001 (one leaf's penalty), so the cells near the crossing are readable next to dose 0.3. The 0.005 band past the crossing and the 0.001 tie band are pale green-bar stripes; the crossing itself is a dashed rule. Ties are hollow rings, gaps are filled dots and the 2 band cells are diamonds, so shape alone carries the class. The selected cell gets the accent ring. Axis ticks use only values that appear in claims.json. The chart keeps a drawing of at least 640px (or 40rem, whichever is smaller) inside a labelled scroll region, so on a phone it scrolls sideways instead of shrinking its labels, and at 200% text on a tablet it still fits.

## Control states

- Fold buttons and dose buttons: idle (ink on paper, hairline border), hover (bar fill, pointer devices only), focus-visible (3px accent outline, 2px offset), selected (`aria-pressed="true"`, ink fill with paper text).
- Play: shows "Play doses" when stopped and "Pause" while playing; `#playstate` reads Stopped, Playing, Paused or Finished with the dose. Hidden under reduced motion.
- Export: one button; the download carries package version, data sha256 and claim ids.
- Loading: the saved-run slot shows "Loading saved results" with `aria-busy="true"`. Error: a plain sentence saying what did not load and what still works, with a Retry button.

## Motion

One user-started playback that steps the selected fold through its 8 doses, 900 ms a step, then stops. It pauses on a hidden tab and is replaced by the static ledger under reduced motion. Hover and press change color only (120 ms ease-out). Nothing loops, nothing enters on scroll.

## Copy tone

Plain and procedural, sentence case, numbers with denominators, no exclamation marks, no trailing periods on labels or buttons. Every claim sentence is copied verbatim from claims.json and sits under a heading that names its own setting (dose 0 reproduction, corrupted-reference extension, no-guess control, checks or limits). Per-cell values in the application come from data.json, which `build/project_data.py` projects from the validated results and `build/check_projection.py` compares back field by field.

## References used

1. Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e), SKILL.md and references/signs.md: weight 400 only, sentence-case labels, one accent used once or twice per screen, one main chart with muted grid and mono labels, the template check on the first screen.
2. The /ui skill (local), its spacing and type scales and its self-check: the 1.25 type scale, the 4px-based spacing steps, the 68ch measure, visible focus and hover only behind `(hover: hover)`.
3. Green-bar continuous-form line-printer paper: the moss tint of the ramp and the stripe that marks bands and alternate run lines.
4. Figure 1 of the paper, which marks runs with guesses and runs without them by shape: our tie, gap and band classes differ by shape, not only by color.
5. WCAG 2.2 contrast thresholds (4.5 to 1 for text, 3 to 1 for marks and control edges): every declared pair in palette.json.

## Deviations from the /ui skill

The /ui floating toolbar, inline editor and code copy buttons are left out. This is a static study page whose QA runs at 200% and 250% text through the browser, and the package standard fixes its structure; the page has no code blocks to copy.
