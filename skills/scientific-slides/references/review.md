# Review

Load when reviewing a slide plan or a built deck. A plan gets the first and third passes. A file gets all three, on the rendered output: the format skill (`pptx` or `quarto`) owns how to render and capture it.

## Pass 1: the argument

Read the titles in order, or view the whole deck as thumbnails.

- The titles give the argument, and each slide has one job.
- The opening, the section changes, and the conclusion are identifiable.
- No section is out of proportion to its time budget.
- Figures and results fill the part of the talk that the plan gave them.

## Pass 2: the rendered slides

Inspect each slide at full size.

- Nothing is clipped, overlapping, or off the slide.
- Titles, axis labels, legends, annotations, and citations are readable at presentation scale, not only at editing zoom.
- Images keep their aspect ratio and have enough resolution.
- Each slide has one clear focal point and an obvious reading order.
- Colour carries one meaning throughout the deck, and no distinction depends on colour alone.
- Recheck a slide and its neighbours after any fix: reflowed text creates new defects.
- After changing the canvas, theme, or fonts, check the longest headline and densest figure first for reflow, clipping, and readable labels. Check the visual reading path and use the format's accessibility controls to verify object reading order where supported.

Projection changes what works on a laptop:

- Contrast drops on a projector and in video compression. Check text against background in the rendered output.
- A dark theme can fail in a bright room.
- Fonts must exist on the presenting machine or be embedded.
- A PDF made for delivery loses builds and media; confirm that it still carries the essential content.

## Pass 3: the science

- Each title and annotation claims no more than its figure supports.
- Numbers agree with the source results.
- Units, denominators, periods, scenarios, and uncertainty are present.
- Citations and image provenance are correct and sit beside what they support.
- No adaptation changed what a figure says.
- Limitations and preliminary status are not visually played down.
- Negative, null, and uncertain findings are not hidden by colour or annotation.

## Severity

| Severity | Examples | Action |
|---|---|---|
| Blocking | A wrong result, a missing attribution, unreadable evidence, clipped content, broken media | Fix before anything else |
| Major | Unclear hierarchy, low contrast, a colour that changes meaning, a slide that cannot be read at presentation scale | Fix before delivery |
| Minor | Small alignment or spacing issues that do not obstruct meaning | Fix if time allows |

Report findings by slide number with the evidence and the fix. Name what could not be checked: the venue's screen and lighting, the presenting machine, and accessibility beyond these checks.
