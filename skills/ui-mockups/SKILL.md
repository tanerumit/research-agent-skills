---
name: ui-mockups
description: >
  Use when building HTML web/app prototypes, interactive terminal previews,
  or session-created review and comparison tools such as figure viewers and
  before/after comparisons. Covers browser review and responsive states.
  Production code follows host conventions; diagram-design owns diagrams,
  obsidian-dashboards owns Obsidian views, and analytical-dashboards
  owns interactive dashboards with embedded data.
theme: visual-design
version: v0.5.0
---

# UI Mockups

## Scope

Build reviewable browser prototypes that let a reader judge a web interface's layout, content, states, and essential interactions before production implementation. Also build session-created HTML review tools for inspecting existing artifacts: figure viewers, document comparisons, and before/after design reviews. These are working review utilities, not simulated interfaces. This includes HTML previews of terminal and console output. Choose the smallest artifact that expresses the design: a single self-contained HTML file by default, or a small multi-file prototype when reuse, assets, or navigation make that clearer. The browser review checklist also supports host-integrated UI; prototype packaging and simulated or inactive controls do not establish production acceptance.

## Non-Goals

- Production frontend architecture, framework integration, backend behavior, and deployment belong to the host project.
- Use `frontend-design` when creating or materially revising visual direction; this skill owns prototype fidelity, review-tool behavior, packaging, and review.
- Use `diagram-design` for a standalone diagram, `obsidian-dashboards` for an Obsidian view, and `scientific-slides` with `pptx` or `quarto` for slides.
- Use `analytical-dashboards` when controls filter or aggregate embedded data into coordinated analytical views. Selecting existing artifacts or comparing rendered versions belongs here; authoring the figures themselves stays with the relevant visualization skill.
- Use `console-formatting` to decide terminal output hierarchy, glyphs, colors, modes, and acceptance criteria; this skill builds and reviews its interactive HTML preview.
- Label template output as illustrative until its Current view has been checked against the real formatter on the same fabricated inputs.
- Keep reusable application components or generators used outside agent work in a shared tool or host project, rather than in this skill package.

## Operating Rules

- State the audience, screen or flow being tested, key decision the mockup should enable, and desired fidelity before building. If the brief is thin, make a concrete assumption and label it.
- For consequential choices, distinguish supplied user evidence from inferred needs and aesthetic judgment. Link research used and state unresolved assumptions in the existing brief or handoff; no separate research report is needed.
- Choose a realistic reviewer task and an observable outcome for the decision. Put the task in the handoff, keep hints out of the interface, and distinguish what a reviewer actually did from what the prototype is expected to support.
- Use the same representative fixture across competing designs. Include a case that could change the decision, such as similar names, missing evidence, or a long label at narrow width. Prefer sanitized host examples when available.
- Use representative content and believable data. Mark invented content and simulated behavior so reviewers do not mistake either for live product state.
- Implement only interactions needed to judge the concept. Make visible controls respond coherently, or label them as nonfunctional.
- Review-tool controls must operate on the supplied artifacts; labelling a broken required interaction as simulated does not satisfy delivery. Identify each version and its source, distinguish placeholders, and disclose scaling, cropping, alignment, or synchronization that could affect comparison.
- Apply reusable review-tool improvements to the owning HTML starter first. Populate session copies with their records, context, and provenance; keep shared layout and interaction code in the starter. Keep generic session review tools in this skill and populated pages in host scratch; tracking a copy in a product repository requires a product use case.
- Include relevant loading, empty, error, and success states when they affect layout or the decision under review. Avoid making every state by default.
- Match the host project's visual and technical conventions when the mockup extends an existing interface; reuse tokens and components unless visual changes are authorized. Keep the prototype independent of the host build when portability is the purpose.
- The HTML starters share compact Segoe UI typography (14 px body, 23 px title) and a light blue/gray palette. Keep that default unless the user requests another direction or host conventions apply. Terminal output uses Consolas.
- Keep dependencies explicit. Prefer local assets and portable relative paths; do not embed credentials, private URLs, or production data.

## Workflow

1. Inspect the brief, existing interface, and target viewing environment. Identify the screen, states, interactions, breakpoints, and review decision.
2. Select fidelity and packaging. Start with one self-contained HTML file; choose multiple files only when that makes the prototype easier to use or revise. State any required local server or build command. Follow the host's scratch, retention, and preview-server lifecycle conventions.
3. Plan the page structure; consult `frontend-design` when creating or materially revising web visual direction. For terminal output, use `console-formatting`'s layout contract and `references/terminal-preview.md`. Choose a matching starter from the assets below; adapt it to the review decision rather than treating its layout or controls as mandatory. For artifact comparisons, load `references/artifact-review.md` before selecting sources or populating the starter.
4. Build with semantic HTML, responsive CSS, and minimal JavaScript for the agreed interactions. Keep sample data and simulated behavior easy to find.
5. Open the result in a browser and inspect the states and viewport sizes relevant to the review. Apply `references/review-checklist.md`.
6. Deliver the artifact with its opening instructions, what is simulated, and the reviewer task and its success condition. Supply a link to the starting figure and view, or a named fixture that opens in the intended state.

## Verification

- Open the deliverable and check that assets load, navigation and controls behave as described, and the layout stays usable at every viewport in scope. Desktop and laptop windows, about 1280 px and wider, are in scope by default; check phone or tablet widths only when the request or host asks for them.
- Choose the browser driver by what the check needs. Use Playwright driving the installed Chrome or Edge (`executable_path`) headless from the start when the check needs exact viewport sizes, saved screenshots, downloads, or console capture. Otherwise use the session's browser automation, and fall back to Playwright when it refuses `file:` pages or is unavailable, before reporting the review as blocked.
- Apply the component-appropriate accessibility checks in the review checklist.
- Report the browsers, viewport sizes, and states actually checked; name any unverified interaction or environment.

## References

- Reviewing in the browser and handing off: `references/review-checklist.md`
- Building an artifact review page, from selecting sources to delivery: `references/artifact-review.md`
- Previewing console output, modes, or terminal widths: `references/terminal-preview.md`
- Starting a web or app prototype: `assets/ui-prototype.html`, with working sample filters and a detail disclosure.
- Starting a figure review or comparison page: `assets/artifact-comparison.html`, a full starter with navigation, linked zoom/pan, a revised-figure view, captions, source metadata and labelled SVG samples. It keeps the comparison mode while moving between figures and remembers the selected figure and view options in browser-local storage, scoped to the page. A link from Options opens a particular figure and view, taking precedence over remembered settings. Use Consistent scale to compare text and mark sizes across figures; Fit figure provides a whole-canvas overview. Larger grids may require panning at consistent scale. Preserve its toolbar/card layout for artifact reviews; replace sample records and provenance before using it for actual review.
- Starting an interactive console preview: copy `assets/terminal-preview.html` and replace its illustrative scenarios and renderer.
- Seeing how the three starters render: `assets/previews/`, on desktop and narrow screens. Regenerate affected images from the HTML after visual changes; use the capture's actual image format and file extension. The HTML remains authoritative.

## Output

Provide the runnable prototype or review tool and its entry point, opening instructions, implemented states and interactions, simulated behavior, review questions, and the browser and viewport checks actually performed.
