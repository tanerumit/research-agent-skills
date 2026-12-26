# Section playbook

Load when outlining or drafting a specific section, or a review article. Covers the CARS introduction moves, the funnel/hourglass shape, per-section conventions, review-article conventions, and the effort budget.

## The introduction: CARS moves

The Create-a-Research-Space (CARS) model describes three rhetorical moves specific to research-article introductions [@swales-1990](bibliography.md#^swales-1990):

1. **Establish a territory** — assert the importance or centrality of the field and review exactly the prior work needed to make the gap visible. Keep this to motivation: the introduction should not contain a broad literature review beyond what the paper needs [@mensh-2017](bibliography.md#^mensh-2017).
2. **Establish a niche** — identify the gap, tension, or unresolved question prior work leaves open. This is the rhetorical reason the paper exists.
3. **Occupy the niche** — announce what the present paper does, preview its principal findings, and sometimes outline its structure.

A full-text structural account reaches the same shape without citing Swales: a set of progressively more specific paragraphs narrowing from a broad field gap, through a subfield gap, to the specific untested question, closed by a paragraph summarizing what the paper does [@mensh-2017](bibliography.md#^mensh-2017). The diagnostic for a failed introduction is that readers show little interest in the paper [@mensh-2017](bibliography.md#^mensh-2017).

Test a drafted introduction by covering its statement of the objective and inferring the objective from the territory and niche alone. When the inferred objective differs from the paper's, the first two moves lead somewhere else: rework them, not the objective [@silveira-2022](bibliography.md#^silveira-2022).

For a climate-water paper, the territory is the decision or system under stress (a basin's water supply, flood risk, an adaptation portfolio); the niche is the specific uncertainty prior studies leave unquantified; occupancy is the method and headline result.

## The funnel and the hourglass

Each IMRaD section applies the C-C-C rhythm to its own objective [@mensh-2017](bibliography.md#^mensh-2017). Two shapes describe the overall profile. The **funnel** narrows the introduction from broad context down to the specific gap; its mirror image widens the discussion from the specific findings back out to broader implications. End to end, the wide-narrow-wide profile is the **hourglass** [@kotz-2013](bibliography.md#^kotz-2013). The hourglass *naming* rests on a metadata-level source; the underlying shape is independently grounded in the full-text account below.

## Section conventions

- **Abstract.** Its structure is highly conserved and follows C-C-C: a broad-to-narrow context landing on the gap, a "here we" statement of approach and results, and a conclusion answering the posed question and often adding broader significance [@mensh-2017](bibliography.md#^mensh-2017). The most common abstract failure is to talk about results before the reader is ready to understand them — that is, skipping the context [@mensh-2017](bibliography.md#^mensh-2017).
- **Introduction.** Runs the CARS moves above; funnels from territory to niche to occupancy.
- **Methods.** Describe the controls and procedures on which the argument depends [@mensh-2017](bibliography.md#^mensh-2017). For each principal comparison, can a reader reconstruct what was compared, how cases or scenarios were selected, how the outcome was calculated, and how any reported uncertainty was obtained? For a reported range, identify what varies across its endpoints. Flag missing details that affect interpretation.
- **Results.** Deliver the argument as a sequence of logical statements, each supported by data and ideally by a figure whose title states the conclusion of the analysis [@mensh-2017](bibliography.md#^mensh-2017). Every results paragraph follows a setup–data–conclusion arc: open with the question the paragraph answers, present the pertinent data and logic, and close with a sentence that answers it. Each paragraph convinces the reader of the answer in its last sentence, and later paragraphs build on the conclusions of earlier ones — much as theorems build in the mathematical literature [@mensh-2017](bibliography.md#^mensh-2017). This makes a paper fact-checkable: a suspicious conclusion traces to the one paragraph responsible for it.
- **Discussion.** Explains how the results filled the gap, states the limitations of the interpretation, and describes the relevance to the field [@mensh-2017](bibliography.md#^mensh-2017). Its first paragraph summarizes the key findings (some readers skip much of the results); each subsequent paragraph takes up one strength or weakness and evaluates it against the literature, often closing on future directions [@mensh-2017](bibliography.md#^mensh-2017). This is the inverted funnel that structurally answers the gap the introduction opened.

## Review article

Apply when the manuscript is a review. What the evidence supports and where it conflicts arrives settled from `literature-review`; these conventions govern how the paper presents it.

- **Angle.** State what makes the review worth reading now: a new question, a shift in method, findings that disagree, or work nearing application. The angle is the review's contribution claim; without one the review reads as a catalogue [@nrb-2024](bibliography.md#^nrb-2024); [@snyder-2024](bibliography.md#^snyder-2024).
- **Body.** Organize by theme, method, or debate, never by publication date. Within each section compare and contrast representative studies: what worked, what did not, where conclusions conflict, and what holds the field back [@nrb-2024](bibliography.md#^nrb-2024).
- **Whose claim.** Word an established finding, a single study's claim, and the review authors' own hypothesis so a reader can tell them apart [@nrb-2024](bibliography.md#^nrb-2024).
- **Tables.** When several approaches, systems, or studies are compared on the same attributes, carry the comparison in a table and let the prose interpret it [@nrb-2024](bibliography.md#^nrb-2024).
- **Outlook.** Close on specific open questions or milestones, each traceable to a gap or conflict the body has shown. An agenda the body does not support is not a contribution of the paper [@snyder-2024](bibliography.md#^snyder-2024).
- **Title and abstract.** Name the subject and the angle, and drop words that fit any review, such as "advances", "recent", and "emerging". The abstract introduces the field and outlines the major themes, as a miniature of the review [@nrb-2024](bibliography.md#^nrb-2024).

## Figures and tables

Decide whether a figure or table carries a load-bearing step in the argument, and give each results figure a title that states the analysis's conclusion. The figure craft itself — encoding, palettes, layout — routes to `data-visualization`, `ggplot2`, or `python-plotting`; this skill decides only *whether* a display carries the argument and *how* prose references it.

## Effort budget

A cross-cutting process rule follows from the readership asymmetry: the title, abstract, and figures are viewed by far more people than the rest of the paper, and the methods section is read least of all [@mensh-2017](bibliography.md#^mensh-2017). Concentrate authorial effort on the title, abstract, figures, and the outline that fixes the argument's logic, rather than distributing it evenly across the manuscript.
