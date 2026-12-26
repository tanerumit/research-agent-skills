# Revising a documentation set

Load for a revision that spans several pages: tightening dense sections, restructuring, renaming or moving pages, or taking developer detail out of user pages. A single-page edit does not need it.

## Run the revision so it can be reviewed

- Commit one page, or one kind of change, at a time. Where the owner reviews visually, rebuild the before-and-after review page from the changed files after each commit, so review proceeds while the work continues.
- Return a conservation list with every restructuring or tightening pass: each passage removed from a page, with its new home or "deleted: already in <page>".
- When a pass adds guidance, list the source of each new recommendation (manual, method page, code, measured run). A recommendation with no source is not added.

## Find dense sections

Screen by measure, then judge. A section is a candidate when it has about 22 or more prose lines under one heading, or a paragraph of about 110 words or more. Report the count before and after, and name the sections deliberately left dense.

## Restructure without changing facts

- Use subheadings of two to four words, bullets for enumerations, and tables for lists of files, columns or settings. Keep paragraphs for reasoning. Leave a section under about 15 lines whole.
- Assemble a section's opening from sentences it already has. A new summary, signpost or framing sentence is new content: check it against the source like any other statement, or do not write it.
- When a list becomes a table, every new cell is new content. Take cell text from the code or the existing prose, not from a file or column name.
- Reflow only the paragraphs you changed. Keep link text and code spans on one line, and preserve each file's line endings.

Checks for a structure-only pass: every original sentence survives or appears in the conservation list; no duplicate headings; backticks balance; links and anchors resolve; the density screen improved.

## Move developer detail out of user pages

Find the owning development reference through its index. If it already states the detail, delete it from the user page; if not, move it there and confirm the file is tracked. Leave a reader-level summary on the user page: what is recorded, where to look, and what to do when a check refuses. Add a conservation entry.

## Rename or move a page

1. Keep the old address working: the site's redirect for the page, and stable ids on moved headings. Try one such redirect or anchor through every output format when you introduce the mechanism; a form that works in HTML can break the PDF.
2. Update inbound links in every tracked file that links into the documentation: READMEs, configuration comments, development references and package docs, not only the documentation folder.
3. Check anchors by the id rules of the place each file is read: the site renderer for published pages, the hosting platform for files read in the repository.
4. Find test fixtures and build lists that copy documentation sources by name, and update them.
5. Remove generated or staged copies of the old page through their owning tool, or state who removes them. A stale copy can block the next build.
