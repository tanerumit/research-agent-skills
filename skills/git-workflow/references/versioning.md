# Versioning policy

Load when `.git-workflow.yml` contains `versioning:`, or when planning a version bump, release milestone, first stable release, breaking change, tag, publish, or adapter validation.

## Boundary

`git-workflow` owns release eligibility, scheme-aware classification, approval gates, and coordination across declared adapters. An artifact adapter owns its authoritative version carrier, history format, apply operation, validation, and optional release command. A Git commit is not automatically a release.

Repositories without `versioning:` retain the ordinary workflow with no version checks or carrier writes.

## Configuration

```yaml
versioning:
  cadence: manual # manual | milestone | qualifying-change
  adapters:
    - id: git-workflow
      type: brain-skill
      scheme: semver
      root: skills/git-workflow
      carrier: SKILL.md#frontmatter.version
      history: HISTORY.md
      apply: skill-design:brain-skill
      validate: skill-maintenance:brain-skill
      release: null
```

- `cadence` states what may open a release plan. `manual` requires an explicit request; `milestone` also responds to a declared milestone; `qualifying-change` also responds to a completed public-contract change.
- Each adapter `id` is unique. `root`, `carrier`, and optional `history` are repository-relative and may not escape their declared scope.
- `scheme` is required and is exactly `semver` or `r-package`.
- Available types in this release are `brain-skill`, `brain-role`, and generic `command`. Unavailable types fail validation.
- `carrier` is the one authoritative version source. Its `#` fragment names the adapter-specific field selector.
- `apply`, `validate`, and optional `release` are either adapter aliases or argv lists. Keep publish/release separate from carrier application.
- Unknown keys, invalid enums, duplicate IDs, unsafe paths, and missing required fields are errors.

Validate the configuration before planning:

```powershell
python skills/git-workflow/scripts/versioning_policy.py check-config .git-workflow.yml
```

The helper is read-only. It validates and plans; it never edits carriers, runs release commands, creates tags, publishes, commits, or pushes.

## SemVer classification

`semver` release carriers are `X.Y.Z`. A carrier may declare an ecosystem-normalized `v` prefix, as brain skills and roles do. The shared core does not accept prerelease or build syntax; ecosystem-specific prereleases remain adapter-owned. Unprefixed Python release carriers are both SemVer and PEP 440 compatible.

| Contract change | Stable target | Pre-`1.0.0` target |
|---|---|---|
| Compatible fix | patch | patch |
| Compatible feature | minor | minor |
| Incompatible change | major | minor, labelled `breaking-pre-1.0` |

The first `1.0.0` release uses the explicit `stability` classification. It and every later major require owner approval. Never infer stability from age, score, test coverage, or a milestone name.

## R-package states

`r-package` follows the tidyverse development-version convention:

- Initialize a new, unreleased package at `0.0.0.9000`.
- Represent a release as exactly `X.Y.Z`.
- After a release, enter development at `X.Y.Z.9000`.
- Keep `.9000` unchanged across ordinary commits.
- Increment `.9000` to `.9001` and above only when an important development feature must be detectable by another package.
- Calculate the next patch, minor, or major release from the three-component base and drop the development component. Never interpret `.9000` as a SemVer prerelease.

`DESCRIPTION#Version` is authoritative for an R package. Declare `NEWS.md` as history when present. Adapter behavior should match `usethis::use_version()` / `use_dev_version()` semantics without requiring those functions as the executor.

## Release workflow

1. Resolve `.git-workflow.yml`; stop on any schema error.
2. Confirm the cadence signal. An ordinary commit under `manual` opens no plan.
3. Name affected adapter IDs and read each authoritative carrier.
4. Validate the adapter's declared scheme, then classify `fix`, `feature`, `breaking`, or explicit `stability`.
5. Build a read-only plan and confirm its paths are limited to each adapter's carrier and optional history:

   ```powershell
   python skills/git-workflow/scripts/versioning_policy.py plan .git-workflow.yml git-workflow v0.22.0 feature --explicit
   ```

   For an R package, inspect development transitions independently:

   ```powershell
   python skills/git-workflow/scripts/versioning_policy.py development 1.4.2
   python skills/git-workflow/scripts/versioning_policy.py development 1.4.2.9000 --important
   ```

6. Run every adapter's validation before applying a version.
7. Apply through the declared adapter and validate the resulting carrier, history, and derived surfaces.
8. Obtain explicit owner approval for `stability`, stable major bumps, Git tags, publish/release commands, and pushes. These are independent gates.
9. Commit the verified carrier/history change under the ordinary commit rules.

When several adapters change, classify and validate each independently. Do not force one repository-wide version unless the repository declares one adapter whose carrier governs the whole repository.

## Reading existing history

No historical versions were ever reconstructed. When this policy was adopted on 2026-07-24, every existing brain skill and role, and every pre-migration history row, was set to `v0.1.0` as a **snapshot, not a reconstruction** — a floor marking where versioning started, not a claim that the artifact was at `v0.1.0` on the date its row records. Read a run of artifacts that all begin at `v0.1.0` on that date as the bootstrap, and the first bump after it as the first real version change.

## Failure and rollback

- Invalid or mismatched carriers block the release; they do not trigger a guessed or reconstructed version.
- Before commit, revert only the task-owned carrier/history edits from the reviewable diff and leave the release uncommitted.
- After a committed or published release, correct forward with a new release. Do not rewrite shared tags or published versions automatically.
- Removing `versioning:` disables release policy and restores ordinary Git-workflow behavior without changing existing carriers.

## Adapter verification

An adapter passes when it declares one available scheme, can read one authoritative carrier, rejects missing, malformed, and cross-scheme values, applies a requested version idempotently, keeps optional history consistent, exposes a no-write validation path, and keeps publishing separate.

Run the policy fixtures:

```powershell
python -m pytest skills/git-workflow/tests -q
```

That is the policy subset only. Validating a change to the skill means both test trees — see `testing.md` for the full invocation.

The fixtures cover configuration resolution, both schemes, R release/development transitions, stable `.9000` ordinary development, patch/minor/pre-1.0-breaking classification, major gates, declared-path scope, cross-scheme and missing/mismatched carriers, ordinary no-release commits, and absent-`versioning:` compatibility.
