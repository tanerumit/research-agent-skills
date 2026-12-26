# Quarto revealjs decks: runtime and delivery

Load when building, repairing, or checking a `format: revealjs` deck. The `.qmd`, YAML, SCSS, includes, and extensions are the maintained source; express every practice below there and re-render. Never edit generated HTML or swap Quarto's bundled Reveal.js for another release.

`presentation-designer` owns deck narrative and `scientific-slides` research-talk discipline; `dataviz-designer` owns analytical figures. This reference owns how the rendered deck behaves in a browser and when it counts as done.

For a new deck, copy the three files in `../assets/revealjs/` together and render `starter.qmd`. The example supplies nested format options, SCSS, notes, fragments, code emphasis, and a reduced-motion include that waits for Reveal initialization. Preserve an existing project's working configuration.

## Runtime and version

Quarto bundles Reveal.js (1.9 ships 5.1.0). Check `<deck>_files/libs/revealjs/dist/reveal.js` before using version-specific APIs or plugin paths. The runtime is `window.Reveal`; Quarto registers menu, search, zoom, notes, PDF export, and, unless math is disabled, MathJax. [Quarto Reveal.js](bibliography.md#^quarto-revealjs) · [Initialization](bibliography.md#^init)

## Layout and scaling

- Set `width`, `height`, and `margin` deliberately: Reveal renders the slide canvas at that size and scales it to the viewport, so viewport width alone is not a typography test.
- Reuse a small CSS vocabulary from a theme (`theme: [default, theme.scss]`, variables under `/*-- scss:defaults --*/`, rules under `/*-- scss:rules --*/`). Apply supplied brand tokens directly.
- Put grid or flex on inner wrappers, not on `section`, so Reveal keeps control of slide visibility.
- For overflow, inspect computed sizes and late-loading images; simplify, split, or recompose before shrinking text. Explicit image `height`/`width` attributes are the usual fix for a figure that pushes a caption off the slide. `.smaller` applies to whole slides; give notes under figures a custom class.

## Notes, disclosure, and motion

| Practice | Quarto form |
|---|---|
| Speaker notes | `::: {.notes}` inside the slide; notes ship in the HTML, so they are not confidential |
| List disclosure | `::: {.incremental}` around the list; a trailing `{.fragment}` on list text is ignored |
| Other fragments | `{.fragment}` on images, spans, or divs |
| Stepped figures | `::: {.r-stack}` with `{.fragment}` on the later images; export steps at identical geometry |
| Continuity | `{auto-animate=true}` on adjacent slides; match elements with `data-id="same-key"`, not HTML `id`; test both directions |
| Transitions | YAML `transition`, `background-transition` |

Respect reduced motion in three places: a theme media query that removes fragment and slide transitions, an `include-after-body` script that calls `Reveal.configure({ transition: "none", backgroundTransition: "none", autoAnimate: false })` when `prefers-reduced-motion: reduce` matches, and any chart or media code. Avoid autoplay unless the task needs it. [Speaker view](bibliography.md#^notes) · [Auto-Animate](bibliography.md#^animate)

## Code, math, and live charts

- Use a fenced code block such as `` ```{.python code-line-numbers="1|2-3"} `` for stepped emphasis. For executable cells, use `#| code-line-numbers: "1|2-3"` and enable `echo` when showing source. Check the highlighted lines after edits and avoid audience scrolling for wide code.
- Select math through Quarto's `html-math-method`; do not register a second Reveal math plugin. Verify supported macros and accessible output. Await the selected renderer's completion before measurement (for MathJax 3, its startup promise and any subsequent typesetting promise).
- A chart initialized on a hidden slide may measure zero space. Use its resize API on Reveal's `slidechanged` event, await its drawing completion, then call `Reveal.layout()`. Expose asynchronous initial work as `window.deckReady`; per-slide work needs a separate rendered signal or explicit manual wait. The checker does not infer completion of arbitrary chart code. Preserve units, uncertainty, provenance, and accessible text for canvas graphics.

[Quarto code options](bibliography.md#^quarto-options) · [Quarto animation recipes](bibliography.md#^quarto-advanced)

## Media and embedded apps

Prefer an existing PNG/SVG for fixed analytical results; Quarto already lazy-loads images through `data-src`. Give video `controls`, a poster, captions or a transcript, and a still for print. [Media](bibliography.md#^media)

For an embedded dashboard or app:

- Use an iframe at the app's design size, equal to the slide size, so Reveal scales it as one unit instead of the app reflowing to the viewport; set `margin` small and clear the slide padding.
- Load it with raw `<iframe data-src="…" data-preload>`. Reveal unloads such frames beyond `view-distance`, which resets in-app state such as filters; raise the distance or say so in the notes. Deep-link a view through the app's URL state when it supports one.
- Wait for the app's own rendered signal, not the frame's load event, before capture.
- Iframes do not print reliably and the app may apply its own print layout. Add a still captured at the same size, hidden on screen and shown under `html.print-pdf` (and `html.reveal-print`) while the iframe is hidden.
- Keep the slide heading in the accessibility tree with a visually-hidden class, not `display: none`.
- Warn presenters that a focused app captures arrow keys; Esc or clicking the slide edge returns control.

## Offline delivery

Choose delivery deliberately:

- Folder delivery keeps the HTML and generated dependencies together (often `<deck>_files/`; projects may share a library directory). Include local media, data, fonts, and embedded apps too.
- `format: revealjs: embed-resources: true` (nested YAML) embeds supported resources in one HTML file. It does not guarantee that dynamically fetched assets or iframe contents are included. Chalkboard is incompatible with this option. Keep folder delivery when these dependencies require it.

Use system or bundled fonts and remove remaining network dependencies. Set `html-math-method: plain` only when no rendered math is needed; otherwise package and verify the chosen math renderer's assets. Inspect the checker's external-origin list, then cold-cache reload with external networking disabled, visiting all slides and requested features. Neither packaging choice proves offline operation or `file://` compatibility: notes, fetches, and embedded apps may still need local HTTP serving. [Quarto delivery](bibliography.md#^quarto-presenting) · [Math](bibliography.md#^math)

## Print and PDF

Open the deck with `?print-pdf` and print from Chromium with no margins and background graphics, or use the checker's `--pdf`. Choose `pdf-separate-fragments` and `show-notes` deliberately. Extra pages signal overflow; repair layout rather than raising `pdf-max-pages-per-slide`. Put custom charts, video, and JS motion into a stable final state; CSS print rules cannot stop scripts. [PDF export](bibliography.md#^pdf)

## Verify

Serve through the host's HTTP preview workflow (`local-preview <explicit-path>` where provided) and stop it afterwards; file URLs do not exercise notes, fetches, or iframes reliably. Respect browser denials.

Run `node <skill-root>/scripts/check-deck.cjs <deck-url> <out-dir>` (Node 18+ and Puppeteer; `NODE_PATH` and `PUPPETEER_EXECUTABLE_PATH` reuse existing installs). `--frame-ready <css>` names an embedded app's rendered signal; `--pdf` adds a print export. It visits every slide, vertical, and fragment state with reduced motion emulated and reports readiness, overflow, notes, console and network problems, external origins, the deck's own transition settings, and, with `--pdf`, page count and iframes printing live. The checker waits for inspectable frames and reports each inaccessible frame once per slide for visual or app-specific verification. A missing same-origin readiness signal still times out. A state with an inaccessible frame has `ready: null` unless an automated check also timed out.

Print export honors the deck's CSS page size; the screenshot viewport is independent of paper size. Read `report.json`: exit 0 means automated checks passed, 3 means findings require review, 1 means execution failed, and 2 means usage or dependency failure. Overflow and console warnings need judgment; resolve or explicitly disposition findings before completion. A PDF produced after a readiness failure is diagnostic output, not a validated deliverable.

The checker records `transition`, `backgroundTransition`, and `autoAnimate` before disabling motion for capture and flags incompatible settings under `--motion reduce`. This checks configuration only: inspect CSS fragments and custom animations separately. Use `--motion no-preference` for an additional normal-preference capture; screenshots still suppress Reveal transitions for stability.

Then inspect every screenshot: the report flags geometry, not legibility, contrast, chart labels, or hierarchy. Also check, as used: keyboard navigation and visible focus, notes in speaker view (`S`), media controls, offline reload, and rendered PDF pages. Fix observed defects and repeat affected checks.

Report entry file, launch method, Quarto and Reveal versions, checks run, and remaining limits. Separate headless evidence from real-browser interaction, and never claim rendering, offline operation, or export from source inspection alone. Describe important visual evidence in notes or accessible text. [Accessible presentations](bibliography.md#^wai)
