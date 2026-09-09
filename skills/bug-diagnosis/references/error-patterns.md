# Error Patterns

Fast classification and language-specific gotchas for Python, R, and shell. A
matching pattern is a hypothesis to feed the Phase 1 loop, not a verdict —
confirm the cause by making the loop go red, then green.

## Classify the error first

| Error class | Signature | First check |
|---|---|---|
| Syntax / parse | Code will not parse | Brackets, quotes, indentation, stray characters |
| Import / module | `ModuleNotFoundError`, `library()` fails | Install state, path/`sys.path`, virtualenv or renv active |
| Type | `TypeError`, R "non-numeric argument" | Data types at the call boundary, implicit coercions |
| Attribute / name | `AttributeError`, `NameError`, R "object not found" | Object actually has the member; scope of the name |
| Key / index | `KeyError`, `IndexError`, R subscript out of bounds | Key exists; index within range; off-by-one |
| Null / missing | `NoneType`, R `NA`/`NULL` propagation | Variable is `None`/`NA`/`NULL` upstream |
| Numeric | Wrong value, `NaN`, overflow | Float equality, integer division, `NA` in aggregation |
| I/O / resource | `FileNotFoundError`, `PermissionError` | Path exists, working directory, permissions |
| Network | `ConnectionError`, timeout | URL, reachability, timeout and retry settings |

## Locating techniques

- **Binary search** — disable half the code path, see if the symptom persists, narrow.
- **Stack-trace walk** — start at the exception site (innermost frame), move outward to the first frame you own as the investigation boundary, then keep going: the root cause may sit in a dependency, in malformed upstream input, or in state established much earlier. The first owned frame is where to start looking, not necessarily the fault.
- **Boundary logging** — log values only where hypotheses diverge, tagged (`[DBG-a4f2]`).
- **Breakpoint** — one debugger breakpoint beats ten logs when the environment supports it.

## Python gotchas

- **Mutable default argument** — `def f(x, acc=[])` shares one list across calls. Default to `None` and build inside.
- **Late-binding closures in loops** — `[lambda: i for i in range(3)]` all return `2`. Bind with a default arg `lambda i=i: i`.
- **Mutating a list while iterating it** — skips elements. Iterate a copy (`for x in items[:]`) or build a new list.
- **`is` vs `==`** — `is` compares identity; use `==` for value equality of strings and ints (small-int/interning makes `is` *look* right until it fails).
- **Missing `super().__init__()`** — subclass drops base-class setup; attributes silently absent.
- **Float equality** — `0.1 + 0.2 == 0.3` is `False`. Use `math.isclose` / `numpy.isclose`.

## R gotchas

Well-established idioms; confirm any that are load-bearing against the actual data.

- **`1:n` when `n == 0`** — yields `c(1, 0)` and iterates backwards. Use `seq_len(n)` for counts and `seq_along(x)` over elements.
- **`if` is not vectorised** — `if (x > 0)` uses only the first element (error in R 4.2+ if length > 1). Use `ifelse()` or `dplyr::if_else()` for vectors.
- **`sapply` returns inconsistent shape** — list vs vector vs matrix depending on input. Use `vapply(x, f, FUN.VALUE)` for a guaranteed type, or `purrr::map_*`.
- **`NA` propagation in comparisons and sums** — `x == NA` is `NA`, not `FALSE`; use `is.na(x)`. `sum(x)` returns `NA` if any element is `NA` unless `na.rm = TRUE`.
- **Silent recycling** — arithmetic on mismatched-length vectors recycles the shorter one (warns only on non-multiple lengths). Check lengths before combining.
- **Partial matching of `$`** — `df$sco` can resolve to `df$score`. Use `[[ ]]` with the exact name in programmatic code.
- **Float equality** — compare with `isTRUE(all.equal(a, b))`, not `==`.

## Bash / Zsh gotchas

- **Assignment spacing** — `name = "x"` runs a command; write `name="x"`.
- **Unquoted variables** — an unset or empty `$dir` makes `some_cmd $dir/*` operate on the wrong path (classically the CWD). Quote every expansion (`"$dir"`) and enable `set -u` to catch unset variables. Quoting and a non-empty check do **not** make recursive deletion safe: a value like `/` or `.` still expands. Validate a resolved path against an intended workspace and get explicit approval before any `rm -rf`.
- **Pipe subshell scope** — `cat f | while read l; do count=$((count+1)); done` leaves `count` unchanged. Redirect instead: `while read l; do ...; done < f`.
- **Errors continue by default** — a failed `cd` followed by `rm` acts on the wrong directory. Guard explicitly with `cd … || exit 1`. `set -e` and `set -o pipefail` help but are suppressed inside conditionals, unpiped-pipefail pipelines, and command substitutions — treat them as backstops, not a blanket safety guarantee.
- **String vs numeric test** — `[ "$a" = "b" ]` for strings, `[ "$n" -eq 1 ]` for numbers; `[[ ]]` for Bash-only `==` and pattern matching.
- **Array access** — `$arr[1]` prints `<first>[1]`; use `${arr[1]}`, `${arr[@]}`, `${#arr[@]}`.

## PowerShell gotchas

Primary shell on Windows; error handling differs sharply from POSIX.

- **Non-terminating errors don't stop the script** — most cmdlet errors are non-terminating and skip `catch`. Make them terminating with `-ErrorAction Stop` (or `$ErrorActionPreference = 'Stop'`) so `try/catch` fires. `-ErrorAction SilentlyContinue` hides the message but the cmdlet can still fail — inspect `$Error[0]`.
- **`$?` vs `$LASTEXITCODE`** — for a native `.exe`, `$?` reflects only whether PowerShell launched it; check `$LASTEXITCODE` for the process's real exit code.
- **Comparison operators** — use `-eq`/`-ne`/`-lt`/`-gt`, not `==`/`<`/`>` (the angle brackets are redirection). 
- **`-eq` against an array filters** — `$arr -eq 5` returns the matching elements, not `$true`. For a null check put the literal first: `if ($null -eq $x)`, never `if ($x -eq $null)`.
- **Pipeline carries objects, not text** — `Select-String` yields `MatchInfo` objects; index/format them rather than string-parsing.
- **`Write-Host` bypasses the pipeline** — its text can't be captured or piped. Use `Write-Output` (or bare expressions) for values, `Write-Host` only for decoration.
- **Redirect syntax** — `2>$null` (not `2>/dev/null`); merge streams with `*>&1`.

## Debugging commands

```bash
# Python
python -m pdb script.py                 # step through
pytest -x -vv tests/test_target.py      # stop at first failure, verbose
python -m cProfile -s cumtime script.py # profile a slowdown

# Git bisect — find the commit that introduced a regression
git bisect start && git bisect bad && git bisect good <known-good>
git bisect run <test-command>           # automate against a red-capable loop

# Shell
bash -x script.sh                       # trace each command
bash -n script.sh                       # syntax check, no execution
```

```r
# R
traceback()                 # call stack after an error
options(error = recover)    # drop into a frame browser on error
debug(fn); browser()        # step through a function / set a breakpoint
Rprof("out"); ...; Rprof(NULL); summaryRprof("out")  # profile
```

```powershell
# PowerShell
$Error[0] | Format-List * -Force   # full detail of the last error
Get-Error                          # rich error record (PS 7+)
Set-PSBreakpoint -Script s.ps1 -Line 42
try { cmd -ErrorAction Stop } catch { $_.Exception }  # catch a cmdlet failure
Measure-Command { ... }            # time a block
```
