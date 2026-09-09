# Method Spec Format

A method spec documents a scientific or computational method in enough detail that a second team could reproduce it, critique it, or replace it without talking to the original author.

Use `<PLACEHOLDER>` wherever a required value is unknown. Do not guess.

## File placement

- **A documented repo grammar wins.** If the repo defines its own folder layout (e.g. a `dev/README.md` table naming which folder holds what), place the doc in the matching folder — do not create a working-docs folder alongside it.
- Draft path where the repo defines no convention: its temporary working-docs
  area, such as `dev/drafts/`, as `<dir>/<slug>.md`. Before acceptance, choose
  the durable policy and destination: maintained-current method contracts go
  to the repo's reference area; milestone snapshots go to its milestone area;
  a consequential choice gets a companion decision record. Update live links
  during promotion so nothing durable cites the draft path.
- In a research job workspace, prefer `jobs/<project>/materials/method-specs/YYYY-MM-DD-<slug>.md`.

Slug: 2–5 dash-separated words naming the method (e.g., `bias-correction-qdm`, `copula-joint-return-periods`).

## File naming and status lifecycle

Every method spec opens with a metadata block:

```
Status: draft | proposed | accepted | superseded-by <path> | deprecated
Date: YYYY-MM-DD
Authors: <names or handles>
Supersedes: <path or "none">
Revisions:
  - YYYY-MM-DD: <one-line change summary>
```

Append to `Revisions` on any material change. Do not rewrite history silently.

## Structure

Use these exact headings:

```
Method Spec — <method name>

### Context and motivation
### Scope
### Assumptions
### Inputs and provenance
### Method
### Parameters and defaults
### Validation regime
### Uncertainty treatment
### Alternatives considered
### Limitations and open questions
### References
```

## Section guidance

**Context and motivation**
Why this method is needed now. The gap in the current approach, the decision or deliverable it unblocks, and the stakeholder or project driving it.

**Scope**
What problem the method solves — and what it does not. Name neighbouring methods it interacts with but does not replace.

**Assumptions**
Enumerate explicitly. Distinguish:
- *Stationarity / structural* assumptions (e.g., "return-period distribution is stationary over the 1981–2020 baseline")
- *Data* assumptions (e.g., "daily precipitation is homogenised across the station network")
- *Operational* assumptions (e.g., "downstream model consumes annual maxima only")

Each assumption is a candidate failure mode. Call out which ones most affect results.

**Inputs and provenance**
For each input dataset or signal:
- source (DOI, URL, internal dataset ID)
- temporal and spatial coverage
- units and conventions
- preprocessing applied before this method runs
- licence or access constraints

**Method**
The procedure itself. Prefer numbered steps with equations where relevant. Keep notation consistent with a reference text and cite it. If the method is iterative or conditional, include pseudocode or a decision diagram. Avoid code unless it removes ambiguity — link to the implementation instead.

**Parameters and defaults**
Table of parameters: name, symbol, default value, admissible range, source/justification. Flag parameters that are tuned versus fixed.

**Validation regime**
How the method is tested before it is trusted. Include:
- baseline comparison (what it is compared against)
- metrics and acceptance thresholds
- holdout / cross-validation strategy if applicable
- diagnostic plots or tables expected
- what a passing run looks like and what a failing run looks like

A method spec without a validation regime is incomplete.

**Uncertainty treatment**
How uncertainty is propagated, reported, and bounded. Distinguish aleatoric from epistemic sources when it matters. Name what is *not* quantified and why.

**Alternatives considered**
At least one alternative. For each: what it is, why it was not chosen, what conditions would make it preferable. A method spec with zero alternatives is an announcement, not a design.

**Limitations and open questions**
What the method cannot do, what remains unresolved, and what would trigger revisiting this spec.

**References**
Full citations for underlying theory, datasets, prior specs superseded, and related ADRs. Link to any companion ADR.

## Constraints

- Length is whatever the method requires — typically 1–4 pages. Do not pad.
- No marketing language. If a claim cannot be tested, drop it or move it to *open questions*.
- Equations and parameters must be internally consistent; a reviewer should be able to re-derive the output from the spec alone.
