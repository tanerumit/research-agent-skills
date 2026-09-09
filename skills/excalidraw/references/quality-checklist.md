# Quality Checklist

## Quality Checklist

### Depth & Evidence (Check First for Technical Diagrams)
1. **Research done**: Did you look up actual specs, formats, event names?
2. **Evidence artifacts**: Are there code snippets, JSON examples, or real data?
3. **Multi-zoom**: Does it have summary flow + section boundaries + detail?
4. **Concrete over abstract**: Real content shown, not just labeled boxes?
5. **Educational value**: Could someone learn something concrete from this?

### Conceptual
6. **Isomorphism**: Does each visual structure mirror its concept's behavior?
7. **Argument**: Does the diagram SHOW something text alone couldn't?
8. **Variety**: Does each major concept use a different visual pattern?
9. **No uniform containers**: Avoided card grids and equal boxes?

### Container Discipline
10. **Minimal containers**: Could any boxed element work as free-floating text instead?
11. **Lines as structure**: Are tree/timeline patterns using lines + text rather than boxes?
12. **Typography hierarchy**: Are font size and color creating visual hierarchy (reducing need for boxes)?

### Structural
13. **Connections**: Every relationship has an arrow or line
14. **Flow**: Clear visual path for the eye to follow
15. **Hierarchy**: Important elements are larger/more isolated
16. **Subsystem containment**: Lane, subsystem, or phase boxes fully enclose all
    child shapes and labels with visible padding.
17. **Row shape alignment**: Ellipses, diamonds, and rectangles in the same row
    have comparable heights unless a deliberate emphasis is documented.
18. **Arrow endpoints attached**: Every arrow endpoint touches the source or
    target shape boundary. Recheck after moving or resizing shapes.
19. **Shared fan-out trunk**: Multiple arrows leaving one node in the same
    direction start from one connection point and diverge after a short trunk.

### Technical
20. **Text clean**: `text` contains only readable words
21. **No mid-word wrapping**: Manual line breaks occur between words. Widen the
    shape, lower font size, or add a line instead of splitting words.
22. **Font**: Excalifont by default (`fontFamily: 5`) unless another font is requested.
23. **Roughness**: `roughness: 1` by default (the Excalidraw hand-drawn look). Use `roughness: 0` only when the brief calls for crisp/engineering style; keep text elements at `roughness: 0` regardless.
24. **Opacity**: `opacity: 100` for all elements (no transparency)
25. **Container ratio**: <30% of text elements should be inside containers
26. **Decision return paths**: every decision diamond with a fail/reject branch shows that branch explicitly (dashed warning-red, labeled).
27. **Actor/artifact distinction**: if the diagram has both, they use different shape classes (not just different fills).

### Visual Validation (Render Required)
26. **Rendered to PNG**: Diagram has been rendered and visually inspected
27. **No text overflow**: All text fits within its container
28. **No overlapping elements**: Shapes and text don't overlap unintentionally
29. **Even spacing**: Similar elements have consistent spacing
30. **Arrows land correctly**: Arrows connect to intended elements without crossing others
