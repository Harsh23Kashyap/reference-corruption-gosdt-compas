# Unslop review

Review of the site against Unslop by Damir Sokolovsky (CC BY 4.0, commit 620163e): its SKILL.md passes and every group in references/signs.md. Three images were opened in total, the limit set for this stage. Checks after the last fixes were made by measurement, not by opening more images.

## Direction

- Product: a study page that shows where GOSDT's guessed lower bound starts to cost objective, for researchers who know the method.
- Character: exact, procedural, quietly dry.
- World: line-printer output from a solver batch, fan-fold paper with pale green bars, run lines in a monospaced face.
- Moment: the crossing chart, the one rich element on the page.
- Signature: the pale green-bar stripe, used only where the protocol draws a band (the 0.005 band, the 0.001 tie band) and on alternate run lines of the ledger.

## Images opened

1. A pre-build composite of the first screen, the crossing chart and the run ledger at 1280px, taken from the local dev server.
2. A contact sheet of qa/screenshots/tablet-text-200.png from the first QA run (768 by 15730px, cut into 6 strips).
3. A contact sheet of qa/screenshots/phone-text-250.png from the first QA run (390 by 38391px, cut into 14 strips).

The composites were built in private/scratch and deleted with it at the end of the stage.

## Audit by group

- Surfaces and color: no gradients, glows, blobs or glass. One moss-tinted ramp, three text roles (ink, ink-2, muted), hairlines at 10% of the ink color. On the first screen the accent appears twice, the masthead link and the one action; in the chart it is only the selection ring.
- Type: Lucida Grande at weight 400 throughout, Andale Mono for figures, no uppercase labels, no italic, tabular figures in claims, tables and pair lists. Negative tracking only on the desktop h1 (-0.01em at 40px).
- Icons: none in the chrome. The legend glyphs are the chart's own marks at one size.
- Spacing: values on the 4px scale, 44px controls, one padding for the two raised panels.
- Copy: no exclamation marks, no trailing periods on headings, labels or buttons, no hype words. Every claim sentence is the claims.json text word for word (22 of 22, checked by build/check_projection.py).
- Components: no pills or badges, one chart with a muted grid and mono tick labels, ties and gaps told apart by shape.
- Landing pages and heroes: the headline is the study's own question, one primary action, an asymmetric split with the saved run line as the visual.
- Visuals: no decorative images; the chart is the only visual.
- Motion: one user-started playback that stops by itself; hover changes color only.
- Template look: the ramp and the stripe come from the printout world, the type pairing is not a default sans, and the headline names this study's dataset, solver and guess, so it would not fit another study.

## Signs found and fixed

From image 1, before the first build:

- The run ledger table overflowed its column at 1280px and scrolled sideways. The ledger now takes 3 of 5 columns above 64rem, its headers wrap and the solver status reads "converged" or "not converged", with the gosdt warning moved into the evidence panel.
- Automatic hyphenation split words in desktop paragraphs ("boost-ed", "per-cent"). It is now limited to screens under 40rem, where long words would otherwise overflow at 250% text.
- The saved run line squeezed values into a narrow second column at 200% text. Its list now stacks each label above its value.

From images 2 and 3, after the first QA run (which passed 40 of 40):

- At 250% text the phone page was 38391px tall, more than the 16384px a full-page capture holds, so the screenshot repeated the masthead and the question in later tiles. Secondary claims and the method detail moved into the disclosures, the copy above them got shorter, the comparison rows stay on one line inside their scroll region, phones get a smaller type scale (h1 24px, h2 20px, line height 1.5) and 16px page edges. The rebuilt page is 15383px at 250% on the phone and 8415px at 200% on the tablet.
- At 200% text on the tablet the chart drew at 1280px inside its region and showed only its left half. It now keeps a 640px drawing, which fits the tablet and still scrolls inside its region on a phone.
- The two value columns of the comparison table ran together ("converged converged"). Value cells are now 16px apart.
- Legend items wrapped to two lines at 250%. They are now "Tie", "Gap", "Band, not scored" and "Chosen run".
- The ledger header "Root bound past optimum" stacked into four lines. It now reads "Past optimum".

## After the fixes

- QA rerun: 40 of 40 checks passed (qa/qa-report.json; the first report is in qa/history). Lighthouse localhost lab, mobile and desktop: performance 100, accessibility 100, CLS 0. Axe found no violations in any captured state, light or dark.
- Both enlarged-text screenshots are now single captures under 16384px: tablet-text-200.png is 768 by 8415 and phone-text-250.png is 390 by 15383. A pixel comparison found no second copy of the masthead band in either (closest mean difference 9.5 and 17.7 grey levels, where a repeated tile would be near 0). The QA runner reports no horizontal overflow and no text squeezed into a narrow column at either size.
- Not verified by eye: the rebuilt screenshots themselves, because the image limit was reached.

## Fix after the final verification

The final verifier found the comparison table "Guessed tree against the control on this fold" wider than the evidence panel at 1440px, light and dark, so its Control column showed as "C" inside a scroll region whose scrollbar macOS hides. The QA runner skips content inside scroll regions, so it passed. A Playwright script in private/ measured every region of the ledger over all 5 folds and 40 cells.

- Before, on the build the verifier saw: the comparison table was wider than its region in 40 of 40 cells at 1440px (53px at most), 1024px (156px) and 390px (153px). The run table was 5px too wide on the tablet in 2 of 5 folds, which cut the Solver column, and 152px too wide at 1024px.
- Changes: the measure labels of the comparison table wrap, with each count kept beside its word, and its values wrap only when the panel is under 24em. The control's label in the run table may wrap. The ledger and the panel sit side by side only from 80rem and stack below that. A region still wider than its content shows a muted line under it, "Scroll sideways for the rest of the table" (or chart).
- After, on the rebuilt site: the comparison table fits its region in 40 of 40 cells at 1440px light and dark, 1280, 1024, 960, 768 light and dark, 390 and 360px, and at 200% text on the tablet. The run table fits in 5 of 5 folds at 768, 960, 1024, 1280 and 1440px. On a phone the run table and the chart still scroll inside their regions, now with that line under them. At 250% text on a phone no three columns fit, so the comparison table keeps one-line rows and scrolls, and the page stays at 15827px, under the 16384px a capture holds.
- The Sources and licenses disclosure now says that COMPAS holds records about real defendants and that the study draws no conclusion about people.
- Images opened in this pass: 3 contact sheets of the ledger from the dev server (1440px light and dark, twice; 768, 390 and 360px), then 2 sheets cropped from the rebuilt QA screenshots (desktop-home.png and desktop-dark.png; tablet-home.png and phone-home.png). In all 4 QA crops the comparison table shows its Measure, Guessed tree and Control columns in full. QA rerun: 40 of 40 checks passed.
