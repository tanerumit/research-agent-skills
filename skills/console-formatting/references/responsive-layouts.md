# Responsive layouts

Wrapping keeps one line inside the terminal; it does not make a dense table or
aligned row legible. Before implementing any multi-column surface, define its
minimum layout budget from **visible** cell widths:

```
indent + marker + essential columns + inter-column gaps
```

Exclude ANSI escape bytes from the calculation. Derive the transition from
content needs rather than treating 80 columns as a universal breakpoint.
Choose the least elaborate structure that preserves the information hierarchy:

| State | Use when | Treatment |
| --- | --- | --- |
| **Full** | every essential and secondary column fits | Keep the aligned row or table. |
| **Compact** | essentials fit after compression | Drop secondary descriptions, shorten non-semantic labels, and reduce gaps. |
| **Stacked** | essential columns no longer fit together | Render one subject followed by indented label/value rows. |

Degrade in that order. Preserve the subject identity, state or change marker,
verdict, and any fix instruction at every width; optional descriptions and
duplicated context yield first. Keep row order and semantic parents stable so a
narrow rendering remains the same report rather than a different information
model.

```
# full
  ✓ configuration  loaded from project config  12ms

# compact
  ✓ configuration  loaded  12ms

# stacked
  ✓ configuration
      state     loaded
      elapsed   12ms
```

`pad()` aligns visible cells but does not decide whether the columns still fit.
Make that decision before padding. Test a representative wide, typical, and
narrow terminal (for example 120, 80, and 50 columns), plus the widths directly
above and below any explicit breakpoint. For a one-shot Python CLI, evaluating
the width once per render is sufficient; persistent resize-reactive panels
belong to a TUI framework.

This full-to-stacked pattern adapts the responsive row-to-column technique in
[Han's Ink layout skill](bibliography.md#^han-ink-layout-styling) without
copying its framework-specific React implementation.
