# Documentation review and accessibility

Use for a page, a reader journey, or an HTML comparison of documentation edits. Select checks from the changed content and plausible failure. Project testing policy governs scope. Reuse applicable execution and evaluation evidence.

## Review as a reader

Start at the intended entry point with the stated prerequisites. Check whether the reader can find the relevant page, choose the right supported path, perform the task, recognize success, and recover from a likely failure. For explanation pages, check whether the reader can identify assumptions, interpret the result, and understand the limits on its use. For pages read by domain practitioners rather than software developers, check wording against `plain-language-for-domain-readers.md`.

Inspect commands, links, citations, configuration keys, and expected outputs against their authoritative sources. Execute affected examples when required by the change and project policy; label retained outputs and unexecuted examples. Inspect render settings before a build that could fetch data or run expensive models. A successful render does not establish computational or scientific validity.

Check that intended readers can access cited material, including inline filenames and dependencies behind links. Public guidance must not rely on ignored files, private checkouts, or local agent instructions. Use publicly available evidence or state the necessary rationale and qualify unsupported claims; do not copy private material into public documentation without authorization.

For review comments embedded in source, locate the saved comment, verify the claim, and remove the comment only when resolved. Report unresolved comments. If quoted feedback is absent, check the source path or unsaved editor state before claiming it was addressed. Rebuild changed pages before presenting a preview as current; shared navigation or styles may require a wider build. Editing, rendering, visual inspection, and publication are distinct actions; follow the project's authorization boundaries.

## HTML comparison of documentation edits

Use the shared Workbench documentation review template as the default for HTML before-and-after reviews. Open the usage guide at `workbench:templates/documentation-review/README.md` in the local Workbench checkout and use `build_review.py` beside it. The guide owns the data schema and build commands. If the checkout is unavailable, report that before substituting a different format.

Build from the actual base and revised versions, with both versions identified in the review data. Supply the changed pages in the builder's documented format and save the generated HTML with the project or assignment under review. Open the generated page and check a representative edited passage in both Rendered and Source views, including any added or deleted page present in the comparison. Keep template and builder changes in Workbench.

## Accessible content and presentation

- Use a meaningful heading hierarchy and descriptive link text. Avoid instructions that depend only on visual position, color, or a screenshot. Supply text instructions for essential actions.
- Give figures useful alternative text; put complex explanations and numerical conclusions in nearby prose or an accessible table. Captions identify the scientific context, units, and uncertainty. A caption or alternative text written from a diagram's source is unverified until the rendered figure has been viewed; report it as such. Use `data-visualization` for quantitative encoding and figure accessibility decisions.
- Keep tables readable with explicit headers and units. Avoid layout tables and unnecessary merged cells; inspect wide tables at narrow viewport widths or provide a usable alternative.
- Define equation symbols in text and retain semantic mathematics where the publishing format supports it. An image of an equation needs a readable textual equivalent.
- Keep code selectable, label its language, and explain placeholders and relevant output. Avoid screenshot-only commands and unexplained terminal transcripts.
- For essential interactive content, check keyboard operation, visible focus, and understandable control labels. Provide a static explanation or equivalent route to the same information.

The content owner supplies meaning and alternatives; the format or UI owner repairs rendering, semantics, layout, and interaction. Use the project's accessibility target and relevant current standard when a formal conformance assessment is requested. These checks alone do not certify compliance.

## Proportionate evidence

For wording-only changes, source and rendered-page inspection may suffice. Changed commands or examples need affected execution checks or valid existing evidence. Changed navigation needs route and link checks; changed interactive components need the affected interaction checks. Use available automated checks, but inspect rendered meaning and usability where automation cannot establish them.

Report what was inspected, executed, or reused and what remains unverified. Distinguish an author walkthrough from observed use by representative readers; do not claim usability testing from a build. If rendering is blocked, retain the error and complete independent text, link, and source checks. Report the missing render or visual check explicitly; those independent checks do not replace it.
