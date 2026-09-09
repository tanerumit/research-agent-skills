# inst/extcode/python/

Standalone Python scripts shipped inside the R package via `inst/`. These are
*not* part of the installable Python package. Accessible at runtime via:

```r
system.file("extcode", "python", "<script>.py", package = "<pkg>")
```
