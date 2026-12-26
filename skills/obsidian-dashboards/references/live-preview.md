# Live preview through the Obsidian CLI

Use a running Obsidian desktop app to check Dataview output and dashboard CSS. For an edit outside the open vault’s checkout, preview the note and stylesheet in memory. This leaves the vault file on disk untouched. A preview still reads the open vault’s CSS classes, `dv.view(...)` files, and manifests. Confirm any changed view or manifest after it reaches the vault.

## Locate the pane

Find the pinned dashboard pane by its exact vault-relative path using `app.workspace.getLeavesOfType("markdown")` and each leaf’s `view.file?.path`. Require the intended reading-mode leaf. If several panes match, use the specific leaf you identified for the preview. Keep that leaf and file path for every operation so a focus change cannot send work to another note.

## Capture, preview, and restore

Start from a reading pane showing the saved file. Before the first change, capture its original text with `await app.vault.read(leaf.view.file)`, the exact stylesheet element and its original `textContent`, and the filter channels the preview will touch. Capture whether each filter key existed as well as its value. Capture whether the filter object itself existed if the preview might create it. For a width test, record the target element’s inline `width` and CSS priority before overriding it.

1. Render temporary note text with `leaf.view.previewMode.set(text, true)` using the located leaf. When testing a temporary stylesheet, change only the recorded style element. Save the original values in one preview-scoped record if separate CLI calls need them.
2. To test a container breakpoint, set the width on the element carrying `container-type`, usually `.markdown-preview-view`. Check both `scrollWidth` and `clientWidth`. For shared filters, check the controls and table counts in two panes. Keep track of the temporary filter value after each interaction.
3. Restore in a cleanup step that runs on success, error, or interruption. Restore the stylesheet text and the width with its original priority, or remove the inline width if it was absent. Restore each changed filter key, delete a key that was absent, and dispatch its normal filter event with the restored value so subscribers update. Remove the filter object if the preview created it and it is empty. Restore the original note text in the same reading leaf once its file and view still match. Clear the preview-scoped record after cleanup.
4. If the user interacts with a previewed pane, stop driving it. Before restoring a value, compare the current value with the last value the preview wrote. Preserve intervening user changes and report any preview state you could not safely restore. Confirm the restored pane and filters when cleanup completes.

Put multi-line preview code in a scratch file and invoke `obsidian vault=<name> eval "code=eval(require('fs').readFileSync('<absolute path>','utf8'))"`. Capture with `obsidian vault=<name> dev:screenshot "path=<absolute path>"`. On Windows use PowerShell for screenshots.

When the changes are in the open vault, verify the real note in reading mode and report which interactions you exercised. If you could only preview the note text or CSS, report that limit.
