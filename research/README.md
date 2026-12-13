# Research probes

A probe is one question asked of the data, run once, with everything needed to answer
"where did this number come from" inside its own folder. The claim table says what the
paper asserts. A probe says how a number was produced, what would have falsified it, and
which delivered file carries it.

This directory exists because the queue of probe work used to live in conversations. A
number could exist without a folder that regenerates it, and a reader could not tell a
delivered probe from a scratch run. The rules below are the shape that stops that.

## What every probe folder contains

| file | what it is |
| --- | --- |
| `spec.md` | the question, the eligible population, the statistic, the decision rule, what would falsify it, and the values the run produced |
| `config.json` | the probe name, whether the spec was pre-registered or reconstructed, the run date, seeds and every parameter, the output paths, and a sha256 for every delivered file |
| `run.py` | the entry point that regenerates the outputs. It may be a wrapper around a delivered script; it must be the command a reader runs |
| `verify.py` | checks the outputs against `spec.md` and against the pinned hashes. Exits non-zero on any drift |
| `README.md` | what was delivered, where it came from, what it cannot claim |
| `outputs/` or `delivered/` | the files the declared values are read from. `delivered/` holds an archive exactly as it arrived and is never edited |

Nothing else is required, and nothing in the list is optional.

## The order, which is the point

A spec is written before its numbers exist. The question, the population, the statistic
and the decision rule are the parts a later reader needs to have been fixed in advance,
so they are written first and they are the parts `verify.py` cannot check for you.

`config.json` carries `spec_status`, and it has exactly two allowed values:

- `pre-registered`: `spec_written` is on or before `run_date`. This is what a new probe
  gets from `make probe-new`.
- `reconstructed-after-run`: the spec was written from what the run actually did, and
  `spec_note` says so and says what the run cannot claim. This is honest for a delivered
  run that arrived without a spec, and it is not a substitute for a pre-registration.

The declared values are recorded in `spec.md` after the run, because they cannot exist
before it. A probe that has run but declares no values fails `make check`: the repository
will not accept a number whose folder does not state it.

## Declared values

One table in `spec.md`, under the heading `## Declared values`:

| value | declared | file |
| --- | --- | --- |
| `effect_direction_matched.mean` | 0.200 | `delivered/results.json` |

`value` is a dotted path into the JSON file, with `[n]` for a list index. `declared` is the
number as the probe reports it and is compared at the number of decimal places it is
written with: `0.200` passes on 0.2004 and fails on 0.201. `file` is relative to the probe
folder and must appear in `config.json`'s `outputs`.

## What the folder does not carry

Some delivered files are withheld from the repository on purpose. A per-subject score file is
the usual case: it carries subject ids with per-subject decisions, and publishing those rows is
a different decision from publishing the aggregate. A withheld file is listed in `config.json`
under `withheld`, with its sha256 and the reason, and `verify.py` fails if it turns up in the
tree. A delivered file that had to be corrected is listed under `delivered_edits` with its
original sha256 and the reason, so the correction is on record rather than invisible.

The archive is still the artefact. A probe whose scores are withheld has to say, in its README,
where those rows live and how to get them back: usually a `run.py` that takes the archive path,
checks the extracted file against the recorded hash, and carries on.

## What the repository refuses

`make check` fails on any of these:

- a probe folder with no row in `research/REGISTRY.md`, and a registry row with no folder
- a probe folder missing any of the six files above
- a probe that has outputs but declares no values, or declares a value that its output does
  not reproduce
- a declared value read from a file that is not in `config.json`'s `outputs`
- a delivered file whose sha256 does not match the one pinned in `config.json`, or a file
  under `delivered/` that is not pinned at all
- a claim id in the registry that is not a row of `claims/claim_table.csv`
- an archive sha256 that is neither 64 hex digits nor `none`

A probe with a spec and no outputs is not a failure. It is a probe that has not run yet,
and `make check` prints it as a skip.

## Commands

```sh
make probe-new NAME=<name>       # scaffold research/<name>/ from research/_template/
make probe-verify NAME=<name>    # verify one probe
make check                       # verify every probe that has outputs, and the registry
```

`make check` also runs from `.github/workflows/checks.yml` on every push and pull request,
so the checks run because the repository was pushed to, not because someone remembered.
