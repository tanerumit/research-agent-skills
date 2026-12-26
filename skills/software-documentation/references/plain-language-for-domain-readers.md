# Plain language for domain readers

Load when user-facing documentation is read by domain experts — hydrologists, climate-risk analysts, engineers — who run scripts and edit settings but do not build software. Developer-facing reference such as maintainer guides and API contracts is out of scope: precise software terms are right there.

## Substitutions

Use these as defaults, not bans. Prefer the right-hand wording in prose unless a term is the clearest name for something the reader acts on; then define it once. A project glossary or preferred-terms table overrides this table.

| Avoid | Prefer |
|---|---|
| runner, launcher, entry point | the command, or the script's name |
| checkout, repo, working tree | the tool's folder |
| retained, persisted | saved, kept |
| artifact, product | file, result, output |
| publish, emit (results) | write, save |
| identity, fingerprint, digest, hash (as a concept) | the record of the inputs and settings used |
| provenance | run record (results); source (datasets) |
| recipe | name the thing: a set of choices, a configuration file |
| locator | path |
| sidecar | accompanying file |
| invocation | run, command |
| scaffold, bootstrap | create, set up |
| schema, closed schema | file format; the settings a file accepts |
| contract, interface | what a step needs and what it produces |
| producer, consumer | the step that makes it; the step that uses it |
| handoff | output passed to the next step |
| admission, gate | start-up check |
| reservation, allocation, claim | name the thing reserved, for example "experiment number" |
| stale | out of date |
| dry run | preview; write "preview (dry run)" on first use |
| deprecated | no longer used; replaced by … |
| idempotent | safe to run again |
| upstream, downstream (pipeline steps) | earlier step, later step |

Avoid upstream and downstream for pipeline order in particular: to hydrologists they mean river direction, and a page about catchments may use both senses.

## Rules that go with the table

- Replace jargon, not everyday words. Output, data, results and settings are established terms; do not paraphrase them into explanatory phrases. A plain rewrite is never longer than what it replaces.
- Keep labels, list lead-ins, table headers and headings to short noun phrases ("Table contents", not "What each table holds"). A task heading in a procedure may be imperative.
- Name a thing literally. A metaphor or a noun borrowed from another discipline (recipe, provenance) needs explaining before it helps.
- Keep commands, flags, setting keys, file names and quoted console messages verbatim; reword only the prose around them. A substitution never renames something the reader must type or search for.
- Use familiar domain terms without definition. Define each tool-specific term once, in the project glossary or on first use, and keep one word per concept.
- When coining or renaming a term, fit a pattern the glossary already has ("forcing set" beside "scenario set" and "indicator set").
- Lead with what the reader does and what they check afterwards. Put what the software refuses, and other edge-case rules, in reference pages linked from the task.
- Leave module, function and test file names out of user-facing pages. Keep the paths the reader opens or edits.

## Retiring a term

- Give the retired term one replacement per meaning and record each in the project's preferred-terms table. Replace by reading each use, not by search and replace: "retained products" becomes "saved products", while "retained RAM" is a technical measure and stays.
- Apply the change to every user-facing volume in the same change: guides, manuals, READMEs, headings (keep their ids), path placeholders, configuration comments, and file names that carry the term (with a redirect for the old page address). A reader who meets the old term in one volume reads it as a different thing.
- A sentence that resists rewording may be wrong, not just jargon-laden. Check it against the authority and report it; do not smooth over it.

## Check

Read the page as the intended reader: every remaining software term is either something they type, a defined glossary term, or replaceable from the table without losing precision.
