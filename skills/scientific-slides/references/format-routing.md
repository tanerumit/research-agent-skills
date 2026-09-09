# Format routing

Load this reference when choosing how the deck will be authored, reviewed, and
delivered. Choose the format from constraints, not habit.

## Decision table

| Need | Preferred route | Load/use |
| --- | --- | --- |
| Editable institutional or collaborator-owned deck | PowerPoint `.pptx` | `pptx` |
| Reproducible research deck with code, citations, and web/PDF output | Quarto/RevealJS | `quarto` |
| Direct HTML slide authoring | RevealJS | `revealjs` |
| Mathematics-heavy, text-versioned PDF deck | LaTeX Beamer | this package's Beamer assets plus local TeX tooling |
| Visual asset for a slide | image-generation capability, then format skill | generate only the asset; inspect before use |
| Analytical chart | data-visualization capability or `dataviz-designer` | preserve data provenance and reproducibility |

PDF is normally the delivery fallback, not the authoring source. Retain the
editable or reproducible source alongside the export.

## PowerPoint

Choose PowerPoint when collaborators must edit slides, a venue requires
`.pptx`, or an institutional template is binding.

- Use `pptx` for file creation, editing, rendering, and validation mechanics.
- Establish theme, masters, dimensions, and fonts before filling the deck.
- Keep text as text and charts as editable or reproducible objects when
  downstream editing matters.
- Use generated images as visual assets, not as screenshots of entire slides.
- Export a PDF fallback and verify both artifacts.

## Quarto and RevealJS

Choose this route for source-controlled decks, executable results, citations,
and repeatable HTML/PDF output.

- Use `quarto` for repository policy and feature-level syntax; add
  `revealjs` when authoring HTML slides directly.
- Freeze or cache expensive computations according to the project workflow.
- Keep slide breaks, speaker notes, builds, and citations explicit in source.
- Test the target output, not only the live browser preview.
- Provide a PDF when the venue cannot guarantee browser, font, or network
  behavior.

## Beamer

Choose Beamer when mathematics, LaTeX-native content, or text-based version
control outweighs collaborative editability.

Starting assets:

- `assets/beamer-template-conference.tex`
- `assets/beamer-template-seminar.tex`
- `assets/beamer-template-defense.tex`

Treat templates as starting points. Replace placeholder identity, bibliography,
colour, and institutional details; remove unused packages; compile with the
project's chosen engine; and inspect the rendered PDF.

## Mixed workflows

Mixed routes are valid when responsibility is explicit:

- Generate an analytical figure in code, then place it into PowerPoint.
- Build a schematic or illustration separately, then include it in Quarto.
- Author in Beamer or Quarto and provide a PDF for delivery.
- Import collaborator-provided assets while preserving their provenance.

Avoid round-tripping the whole deck between formats. Conversion commonly loses
fonts, equations, builds, accessibility structure, and layout fidelity.

## Format handoff contract

Before production, record:

```markdown
Authoring source:
Primary format skill:
Required template/theme:
Target aspect ratio:
Delivery artifact:
Fallback artifact:
Font and media constraints:
Render/validation command or tool:
```

The format route is complete only when the source is maintainable, the delivery
artifact opens correctly, and the fallback has been visually checked.
