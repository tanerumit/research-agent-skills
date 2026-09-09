# Audit checklist

Load when running `SKILL.md` workflow step 8 (anti-pattern audit before declaring a revision done) or when auditing an existing README that arrived as someone else's work. The catalogue operationalises Aghajani et al.'s taxonomy of documentation issues at the README level [@aghajani-2019](bibliography.md#^aghajani-2019), using Schneeman's "Art of README" for the operational form of each failure mode [@schneeman-2013](bibliography.md#^schneeman-2013).

Aghajani provenance note: the source is a citation-stub (paywalled IEEE Xplore; no preprint located). Cite at the taxonomy-name level only — *incompleteness*, *outdatedness*, *ambiguity*, *missing usage examples*, *broken examples*, *fragmentation*. Body-level claims (sample sizes, percentages) must not attribute to Aghajani.

## How to use this checklist

Walk the patterns in order. For each, check the README against the *symptom* description; if the symptom is present, apply the *fix*. Record findings with the pattern name and the location (heading or line range) so the patch summary is auditable. A README passes the audit when every applicable pattern reads "no symptom."

## The anti-patterns

### 1. Feature dump

- **Symptom:** the README lists every capability the project has, in flat bullet form, without orientation. The reader cannot tell what to do first.
- **Taxonomy:** Aghajani's *incompleteness* (of orientation, despite completeness of features) and *ambiguity* [@aghajani-2019](bibliography.md#^aghajani-2019).
- **Fix:** add a one-paragraph lede answering *what is this and who is it for* before any feature list ([@schneeman-2013](bibliography.md#^schneeman-2013); [@write-the-docs-2024](bibliography.md#^write-the-docs-2024)). Then audit the feature list — keep only the features the typical reader is choosing between; move the long list to a `FEATURES.md` or to the doc site.

### 2. Install-only / no orient

- **Symptom:** the README jumps from title to install command without explaining what the project is. The reader who installed the package cannot tell what they just installed.
- **Taxonomy:** Aghajani's *incompleteness* [@aghajani-2019](bibliography.md#^aghajani-2019).
- **Fix:** add a short description immediately under the title, before the install command ([@standard-readme-2024](bibliography.md#^standard-readme-2024); [@schneeman-2013](bibliography.md#^schneeman-2013)).

### 3. Marketing prose

- **Symptom:** the lede is selling rather than orienting — superlatives, claims of speed or quality without comparison or evidence. "Modern, fast, simple" without anything to verify against.
- **Taxonomy:** Aghajani's *ambiguity* [@aghajani-2019](bibliography.md#^aghajani-2019).
- **Fix:** replace adjectives with verifiable facts. The README's job is to "let them evaluate what your creation does as objectively as possible … not to maximize your downloads" [@schneeman-2013](bibliography.md#^schneeman-2013). FastAPI's "based on standard Python type hints" is a fact; "modern, fast" alone is not [@fastapi-readme-2025](bibliography.md#^fastapi-readme-2025).

### 4. Missing audience cue

- **Symptom:** the README does not name who it is for. The reader has to infer from the install command and the example.
- **Taxonomy:** Aghajani's *incompleteness* and *ambiguity* [@aghajani-2019](bibliography.md#^aghajani-2019).
- **Fix:** name the audience in the first paragraph. The FastAPI form ("for building APIs with Python") is the model ([@fastapi-readme-2025](bibliography.md#^fastapi-readme-2025); [@schneeman-2013](bibliography.md#^schneeman-2013)).

### 5. Broken order

- **Symptom:** license or contribution notes ahead of the install / usage block; a TOC longer than the README that follows it; the maintenance metadata buries the reader's first decision points (what / why).
- **Taxonomy:** Aghajani's *ambiguity* (the structure misleads about salience) [@aghajani-2019](bibliography.md#^aghajani-2019).
- **Fix:** apply cognitive funnelling per `section-order.md` — order by reader decision points, not by completeness [@schneeman-2013](bibliography.md#^schneeman-2013).

### 6. Fragmentation

- **Symptom:** information the reader needs is split across the README, the doc site, the wiki, and the issue tracker without clear pointers. The reader has to triangulate.
- **Taxonomy:** Aghajani's *fragmentation* [@aghajani-2019](bibliography.md#^aghajani-2019).
- **Fix:** the README owns *what + how-to-get-started + where-deeper-docs-live*; everything else is one link away, not in the README ([@github-readmes-2024](bibliography.md#^github-readmes-2024); [@prana-2019](bibliography.md#^prana-2019)).

### 7. Outdated examples

- **Symptom:** code snippets in the README refer to APIs that no longer exist, configuration syntax that has changed, or commands that have been renamed.
- **Taxonomy:** Aghajani's *outdatedness* [@aghajani-2019](bibliography.md#^aghajani-2019).
- **Fix:** lint README code snippets in the same way as project code [@standard-readme-2024](bibliography.md#^standard-readme-2024); alternatively, keep examples minimal enough that drift is rare and re-test at every major version. Re-read the README on any change that invalidates a load-bearing claim (`SKILL.md` rule 8).

### 8. Broken examples

- **Symptom:** code snippets in the README do not run as written — wrong import, missing dependency, syntax error.
- **Taxonomy:** Aghajani's *broken examples* [@aghajani-2019](bibliography.md#^aghajani-2019).
- **Fix:** run every README code snippet during the audit; replace any that fail. The same lint discipline as outdated examples applies.

### 9. README is the doc site

- **Symptom:** the README has grown beyond its orientation contract — full API reference, multi-page tutorial, exhaustive configuration documentation inlined.
- **Taxonomy:** Aghajani's *incompleteness* (of the doc site, by absorption into README) plus structural drift [@aghajani-2019](bibliography.md#^aghajani-2019).
- **Fix:** A README must contain only what a developer needs to *get started* using or contributing to the project; longer documentation belongs in a wiki, doc site, or `docs/` subtree [@github-readmes-2024](bibliography.md#^github-readmes-2024). Move the inlined content into the deeper docs location; replace it in the README with a one-paragraph summary plus a link.

### 10. Decorative badges and badge gardens

- **Symptom:** the badge block carries more visual weight than the lede. Badges duplicate information, mark trivial facts, or exist for decoration.
- **Taxonomy:** Aghajani's *ambiguity* (signal-to-noise) [@aghajani-2019](bibliography.md#^aghajani-2019).
- **Fix:** apply the optional-element include rule (`SKILL.md` rule 6): each badge must answer a question the reader is about to ask [@schneeman-2013](bibliography.md#^schneeman-2013). Cut everything that fails the test.

### 11. Manual TOC drift

- **Symptom:** the manual table of contents links to sections that no longer exist or skips sections that have been added.
- **Taxonomy:** Aghajani's *outdatedness* [@aghajani-2019](bibliography.md#^aghajani-2019).
- **Fix:** either commit to maintaining the manual TOC at every README change or remove it and rely on GitHub's auto-outline ([@standard-readme-2024](bibliography.md#^standard-readme-2024); [@github-readmes-2024](bibliography.md#^github-readmes-2024)).

### 12. Image-as-information

- **Symptom:** load-bearing information is encoded only in a screenshot or GIF — install commands typed in a video, configuration shown only as a screenshot of a settings panel.
- **Taxonomy:** Aghajani's *fragmentation* and *missing usage examples* (text equivalent absent) [@aghajani-2019](bibliography.md#^aghajani-2019).
- **Fix:** visuals supplement, never substitute for, prose and code blocks [@schneeman-2013](bibliography.md#^schneeman-2013). Add the text equivalent for any load-bearing image.

### 13. Audience bleed

- **Symptom:** the document contains material its named reader cannot act on — developer process notes, implementation status, refactor plans, or "recent changes" narration sitting in a user-facing README or manual. The user has to skip past maintainer talk to find their next step.
- **Taxonomy:** Aghajani's *fragmentation* (audience-mixed content) and *ambiguity* (the structure misleads about who the document serves) [@aghajani-2019](bibliography.md#^aghajani-2019).
- **Fix:** classify each block by the reader who needs it to act, then route it to its owning artifact — change history to the commit log or `CHANGELOG.md`, in-progress and session notes to the branch DEVLOG or task tracker, design rationale to a design record or ADR, contributor material to `CONTRIBUTING.md` or developer docs — leaving at most a link behind. Change-history narration is usually deleted outright rather than moved: version control already records it better.

## Audit output

After the walk, produce a finding list:

```
[pattern]: [location]
  symptom: <one sentence>
  fix: <one sentence>
```

Cite the rule number from `SKILL.md` that drove each fix. The patch summary should record fixes applied and any pattern findings deferred (with reason) so the audit trail survives the revision.
