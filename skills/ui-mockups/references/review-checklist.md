# Browser UI review checklist

Use the checks that match the review decision. Record what was actually opened and exercised; a source inspection alone does not verify rendered layout. For production UI, exercise actual host state/data contracts and failure recovery; prototype allowances for simulated or inactive controls do not satisfy that check.

## Content and scope

- The page's main job and intended audience are recognizable without a tour.
- Labels, sample content, and data are plausible and consistent across states.
- Simulated data and behavior are distinguishable from live product behavior.
- The mockup contains enough of the surrounding interface to judge the target decision, without expanding into unrelated screens.

For the field-review starter, give the coordinator this task in the handoff: “Which pending visit needs more evidence before approval, and what is missing?” Open `ui-prototype.html?state=all` for the complete queue, or `?state=pending` to start at the filtered list. Starting with all visits, success means identifying North reach — upstream gauge and the missing staff-gauge photograph. Record hesitation or wrong selections if a reviewer tries it. Use the same rows and starting state for each variant. For other prototypes, replace both the task and the success condition. [Moderated usability testing](https://www.gov.uk/service-manual/user-research/using-moderated-usability-testing)

## Browser behavior

- The entry file opens as instructed; relative assets and links resolve.
- Controls needed for the review respond coherently, including keyboard use.
- For a shareable review, open its starting link in a fresh session and again with a different remembered state. Both should open the same case and mode.
- Navigation has a clear return path where the flow requires one.
- Relevant loading, empty, error, and success states can be reached or viewed.
- Any deliberately inactive control is visibly identified as such.

## Artifact comparisons

- Versions and source artifacts are identifiable; missing assets produce a visible error rather than a stale or blank successful view.
- Check selection and comparison modes on the intended artifact pairs. Disclose fit-to-pane versus shared scale, crop and alignment; do not imply pixel or physical equivalence unless the source geometry supports it.
- Check paired navigation, zoom, or pan when provided; reset restores a known view. Verify wipe endpoints and keyboard operation when a wipe is offered.

## Layout and access

- Check the widest relevant layout and the smallest viewport in scope, which is a laptop window unless the request or host includes phones or tablets; add intermediate widths when the composition changes substantially.
- Text wraps without clipping; tables, forms, dialogs, and menus remain usable.
- Focus is visible, semantic labels identify controls, and content order makes sense by keyboard.
- For dialogs, check initial focus, keyboard dismissal, focus containment when modal, and return to a sensible control after closing.
- For forms, check that errors identify and are associated with the affected fields, and that users can correct and resubmit without losing valid input.
- For dynamic status changes, check the accessible announcement as well as the visible update; report when assistive-technology behavior remains untested.
- Check relevant zoom/reflow behavior so text and controls remain usable without clipping or loss of actions.
- Motion respects reduced-motion preference; meaning does not rely on motion alone.
- Inspect legibility in rendered colors; record measured contrast against the applicable accessibility target or the host check used before claiming a pass.

## Handoff

State the entry point, opening command if needed, tested browser and viewport sizes, implemented interactions, simulated behavior, and unresolved design questions. A screenshot may help reviewers, but keep the runnable artifact as the source of truth for an interactive mockup. For consequential or non-obvious checks, include fixture/sample inputs, the interaction sequence, and expected and observed results. Reuse host fixtures where available and identify simulated inputs; no separate evidence bundle is required. Distinguish technical inspection, heuristic review, and observed user testing. Report unresolved user assumptions rather than treating browser self-review as evidence that users understand the interface or complete their tasks effectively.
