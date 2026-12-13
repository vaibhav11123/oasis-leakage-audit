# Releasing to main

Main receives only what passes `make check test`, and it arrives from a review branch.

A review branch is where unfinished or unverified work lives. Main is where verified work
lives. Nothing reaches main by a direct commit, and nothing reaches it because a run looked
finished: it reaches main because the command passed on the branch it came from.

## The rule

1. Every change is made on a branch named `review/<what it is>`.
2. `make check test` passes on that branch, in that worktree, at that commit.
3. The branch is merged to main only after that, and main is checked again after the merge.

`make check` covers the claim table, the provenance column, the run specs, the write-up
coverage, the repository checksums, the research probes and the registry. `make test` is the
metric self-test. Neither needs a data root, a GPU or network access, which is why the same
command can run locally and in `.github/workflows/checks.yml` on every push and pull request.

## The exact commands

```sh
# 1. work on a review branch
git checkout main
git pull --ff-only
git checkout -b review/<what-it-is>

# ... make the change, then run the gate before you commit ...
make check test

# 2. commit and push the review branch
git add -A
git commit -m "<what changed, and what now holds because of it>"
git push -u origin review/<what-it-is>

# 3. merge only a branch that passed, and re-run on main after the merge
git checkout main
git pull --ff-only
git merge --no-ff review/<what-it-is>
make check test
git push origin main
```

## When it fails

A failing check on a review branch is the gate working. Fix the branch; do not weaken the
check, and do not merge with the failure explained in the message.

If `make check test` fails on main, main is holding something unverified. Revert the merge
commit rather than fixing forward in a second unreviewed commit, and take the fix back
through a review branch:

```sh
git checkout main
git revert -m 1 <merge-commit>
make check test
git push origin main
```

The one case that is not a fix is a check whose rule is wrong. That is a change to the
check, made on a review branch like any other, with the reason recorded in the commit that
changes it. A rule loosened to let a number through is the failure this file exists to
prevent.

## What CI adds

`.github/workflows/checks.yml` runs `make check test` on every push and every pull request.
It does not replace the local run: it makes the run happen when nobody remembered to ask for
it, and it makes a red branch visible to whoever is about to merge it.

## Continuous integration: pending

The probe harness arrived with `.github/workflows/checks.yml`, which would run `make check
test` on every push. It is not on this branch. The push credential does not carry the
`workflow` scope GitHub requires to create a workflow file, and GitHub refuses the whole
push rather than the file:

    refusing to allow a Personal Access Token to create or update workflow
    `.github/workflows/checks.yml` without `workflow` scope

Nothing is lost by leaving it out. The same checks run on demand with `make check test`,
which is the command this repository has always used and which the release rule above
requires before a fast-forward. Restoring CI is one commit: add the file back once a token
carries the scope, or add it through the GitHub web interface, which does not go through the
token.
