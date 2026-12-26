# Reviewing existing artifacts

Use this guide when a session needs a browser page to compare existing figures or other image exports. Use a direct artifact link for a simple inspection that does not need comparison controls. Figure creation and scientific interpretation stay with the relevant plotting or domain guidance.

## Select the sources

Identify the decision the comparison should support and the affected artifact group. Preserve baseline exports before revising them. Record which inputs, code revision and rendering settings produced each version; label unknown provenance. When reviewing appearance, hold inputs and computation constant where possible, and disclose differences that could explain a visual change.

Use the host's rendering entry points. Keep project commands and scientific conventions in their project references. When a shared plotting helper changes, include the affected figure families in the review. Visual inspection and numerical validation answer different questions; follow the host's checks and any explicit review or deferred-check agreement.

## Prepare the page

Copy [the comparison starter](../assets/artifact-comparison.html) into the host's designated session or task scratch location, confirming that the destination is ignored when required. Keep reusable controls in the skill-owned starter; populated pages and images are session artifacts. Follow the host's retention and preview-server lifecycle rules.

Replace the illustrative records, page title, header context and provenance text with the actual review sources. Preserve the toolbar and card layout unless the review needs a different interaction. Use paths relative to the page where practical, and serve only the directory needed for the review. A source-folder link must resolve in the viewing environment; local filesystem links may be blocked from an HTTP page.

Keep each image as a file beside the page and load it by relative path, also when the page is published to a host that takes several files. Embed images as data URIs only when the destination accepts a single HTML document, and total the encoded size against that destination's limit before building: base64 adds a third to every image, so a handful of full-resolution exports can exceed it.

Serialize records as JSON rather than interpolating filenames or captions into JavaScript. Escape `<` as `\u003c` in embedded JSON so a value containing `</script>` cannot terminate the script element. Replace the starter's complete `const items` array with records such as:

```javascript
const items = [{
  "id": "monthly-summary",
  "label": "Monthly summary",
  "existing_path": "baseline/monthly-summary.png",
  "after_path": "revised/monthly-summary.png",
  "before": "baseline/monthly-summary.png",
  "after": "revised/monthly-summary.png",
  "before_folder": "baseline/",
  "after_folder": "revised/",
  "before_bytes": 412345,
  "after_bytes": 398765,
  "version": "revision-1",
  "dpi": 600,
  "after_label": "Revised",
  "before_caption": "Baseline export.",
  "after_caption": "Revised export.",
  "before_edges": [0.12, 0.95],
  "after_edges": [0.14, 0.95]
}];
```

The paths above are illustrative; supply real files and measured metadata before delivery.

- `before` and `after` load the images. `existing_path` and `after_path` identify their source filenames. An explicit `id`, or otherwise `existing_path`, identifies the remembered selection.
- `*_folder` supplies each source-folder link; `*_bytes` supplies the file-size metadata. Where no folder resolves for the viewer, as on a hosted page, point `*_folder` at the image file itself: the link then reads Open image and opens it in a new tab.
- `version` changes the revised image's cache key after a new render. `after_label` names that version.
- Captions are optional; a shown caption needs its edge pair. Each pair gives the plotting area's left and right positions as fractions of image width, aligning the caption to the axes. A caption without one spans the full width, and the page opens Plot information with a warning naming the missing key. When captions are already embedded in the exports, leave the caption fields empty instead.
- Set `before_width_mm` and `after_width_mm` for known publication widths, or `before_dpi` and `after_dpi` for raster exports. The viewer resolves each side using its intended width first, then side-specific DPI, then the legacy shared `dpi`. Supply positive numbers. Missing or invalid calibration on either side limits the pair to Fit figure and displays a warning. For example, 900 px at 300 DPI and 1800 px at 600 DPI should have equal displayed widths under Consistent scale.

## Interpret the views

The starter offers **Side by side** and **New figure** views. Side by side supports linked zoom and pan. **Consistent** scale uses the same display pixels per source inch across records, so text and mark sizes can be compared when DPI is correct. Large canvases may require panning. **Fit figure** provides an overview; judge typography at consistent scale as well. New figure fits the revised canvas into the wider view. Neither mode establishes actual millimetres on an uncalibrated screen.

Options includes **Link to this view**. Copy its address to share the stable figure ID, comparison mode, scale preference, captions and boundaries. Opening the link starts at reset zoom and pan; it takes precedence over local history. Use the same hosted URL or portable relative link for recipients with access to the assets. Verify the link after populating the viewer.

Options expose captions and canvas boundaries. Selection and view settings persist in browser-local storage scoped to the page, while navigation remains usable without storage. Outside focused controls, Left/Right navigate, W switches views, +/− zoom, and 0 resets. The pair stacks on narrow screens. Describe the controls actually offered by the populated page; the current starter does not expose wipe.

## Inspect and deliver

Apply the [browser review checklist](review-checklist.md), including an unequal-canvas pair when present. Check source links, image loading, version labels, navigation, scaling, zoom/pan and reset. Inspect the actual exported figures at their intended publication size as well as through the viewer. Report source inspection, HTTP availability and browser rendering as separate evidence; state any untested interactions.

Deliver a link to the working page, opening instructions if needed, source/version provenance, the changes to inspect and unresolved review decisions. Preserve agreed approval boundaries without adding a new commit or publication gate. Record accepted durable style rules in their existing owner; keep transient comparison observations with the task or conversation.
