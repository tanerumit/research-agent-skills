# Activation environment variables

Load when applying rule 11 or 12 of `SKILL.md`: setting an environment variable that a dependency reads at import time, or clearing a variable that a conda-forge package's activation exports.

## Rule 11 — import-time variables belong in `[activation.env]`

Some libraries latch a switch when their module is first imported — `gcsfs`'s `GCSFS_EXPERIMENTAL_ZB_HNS_SUPPORT`, thread counts read by `numexpr`/OpenMP, `TOKENIZERS_PARALLELISM`. An `os.environ.setdefault(...)` in application code is correct only while it stays above every import that reaches the library, including transitive ones.

Activation covers every process in the environment (workflow jobs, ad-hoc probes, pytest) and removes the ordering surface entirely. Read a `# noqa: E402` guarding such a line as the signal to move the value to `[activation.env]`. Keep the module-level `setdefault` afterwards as a fallback for runs outside pixi; under activation it costs nothing.

These variables are not part of `pixi.lock`, so adding one leaves a `--locked` install green.

## Rule 12 — clear with an empty activation value

Pixi applies `[activation.env]` after package activation scripts, so an empty value clears a variable a package exports: `pixi run` leaves it unset and `pixi shell-hook -s powershell` emits `${Env:NAME} = ""`, which removes it. On win-64, `%VAR%` references in these values expand under `pixi run` (cmd) but are emitted literally by the PowerShell shell-hook, so use literals.

Case: conda-forge `openssl` on Windows exports `SSL_CERT_DIR` as its empty `Library\ssl\certs`. Pixi always reads an inherited `SSL_CERT_DIR`, whatever `--tls-root-certs` says, so every pixi call from an activated shell, including an agent launched through `pixi run`, warns `ignoring SSL_CERT_DIR: no certificates found`; libcurl's Schannel backend also rejects it as CAPATH. Clearing it before activation does not help, because activation sets it again. Every win-64 manifest therefore carries:

```toml
[target.win-64.activation.env]
SSL_CERT_DIR = ""
```

`SSL_CERT_FILE` (`Library\ssl\cacert.pem`) remains the CA bundle, and the lock is unchanged. Verify with a nested call, `pixi run pixi run python -c "print(1)"`, which must print no warning.
