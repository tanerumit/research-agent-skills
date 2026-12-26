# Site structure and lifecycle

Use when arranging or maintaining an online documentation collection. The writing owner decides content placement and reader journeys; the format skill owns site configuration and rendering.

## Organize around reader questions

Identify the intended readers, their domain and software knowledge, and the tasks they need to complete. Map the main entry routes: first encounter, installation, first useful result, recurring task, method explanation, interface lookup, and recovery. Add only routes the software actually supports.

Give each page one primary purpose. Tutorials teach through a worked example; task guides accomplish a goal; method pages explain rationale and limits; reference pages expose precise contracts. Link between these purposes at the point of need instead of repeating full explanations or schemas. Generate interface reference from the source, and write maintainer lookup with `maintained-references.md`.

Use task and domain terms in titles and navigation. Keep an authoritative home for each concept, parameter, and rule. Define unfamiliar terms where needed; add a shared glossary when terminology recurs across pages. Distinguish a scientific concept from its implementation-specific field name. Check that likely search terms lead to a useful page and that important pages have incoming links.

Section numbers come from the renderer. Never type a number into a heading, and cite a section by its name as a link, not by its number: typed numbers show twice once numbering is on and go stale at every restructure.

When revising a collection, reassess page boundaries: merge overlapping guidance and split distinct reader tasks only when that improves navigation or maintenance. Remove repetition before adding headings or callouts. Keep project-specific conventions with the project; place reusable authoring procedures in the relevant authoring skill instead of copying them into each repository.

## Keep versions and changes intelligible

Identify which software version or supported range the documentation describes. Where behavior differs, state the affected versions beside the instruction. Separate released behavior from development plans. Use versioned documentation only when readers need concurrent instructions for supported releases; otherwise maintain current documentation with explicit migration and historical links.

Treat changes to commands, schemas, defaults, algorithms, outputs, and dependencies as documentation review triggers. Inspect affected tasks, examples, reference pages, and method claims. Assign each update to the existing change or release workflow; do not create a separate tracking system by default. Generated reference content stays generated through its owning tool.

Before building a migration or changes page, ask whether any reader outside the development team ran the old version. If none did, renamed settings, old layouts and version-to-version notes are development records, and public pages describe current behaviour only. A public migration page starts with the first release external users can upgrade from.

For a deprecation, state the affected interface, replacement, applicable versions, and migration action. Preserve useful historical explanations with clear version labels. When moving pages or headings, preserve stable identifiers where feasible and use the site's redirect mechanism for changed URLs. Check incoming links and navigation; deletion without a replacement needs an intentional disposition.

## Verify the journey

Walk the affected route from an actual entry page to the reader's result or answer. Check navigation, search discovery where relevant, links, version labels, and onward actions. When a revision introduces a structural convention (numbering, redirects, anchor stubs, an id scheme), render one page through every output format at that point, even if visual review of the pages waits. Use the site's existing build and link checks; `quarto` owns Quarto navigation, search, redirects, and rendering mechanics. Publishing or changing hosting remains governed by the user's authorization and project workflow.
