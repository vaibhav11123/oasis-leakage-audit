#!/bin/sh
# Push one verified commit, and refuse if the commit being pushed is not the one that passed.
#
#   scripts/push_verified.sh <commit> [branch] [remote-url]
#
# The rule this enforces, after a push once went green on a tree it did not carry: the commit that
# make check ran on is the commit that goes up, and the remote is read back afterwards to prove it.
# It refuses when
#   - the working tree is dirty (the tree checked is not the tree committed),
#   - <commit> is not HEAD,
#   - make check fails on that commit,
#   - the remote ref after the push is not <commit>.
set -eu

COMMIT=${1:?usage: push_verified.sh <commit> [branch] [remote-url]}
BRANCH=${2:-main}
REMOTE=${3:-origin}

cd "$(dirname "$0")/.."
HEAD_SHA=$(git rev-parse HEAD)
if [ "$HEAD_SHA" != "$(git rev-parse "$COMMIT")" ]; then
    echo "REFUSED: $COMMIT is not HEAD ($HEAD_SHA); checking one commit and pushing another is the failure this guards" >&2
    exit 2
fi
if [ -n "$(git status --porcelain)" ]; then
    echo "REFUSED: the working tree is dirty, so the tree make check reads is not the tree $COMMIT holds" >&2
    git status --short >&2
    exit 2
fi

echo "checking $HEAD_SHA before pushing it"
if ! make check >/tmp/push-verified-check.log 2>&1; then
    echo "REFUSED: make check failed on $HEAD_SHA; see /tmp/push-verified-check.log" >&2
    tail -5 /tmp/push-verified-check.log >&2
    exit 3
fi
printf '%s\n' "$HEAD_SHA" > .git/verified-commit
echo "verified $HEAD_SHA"

git push "$REMOTE" "$HEAD_SHA:refs/heads/$BRANCH" >&2

GOT=$(git ls-remote "$REMOTE" "refs/heads/$BRANCH" | awk '{print $1}')
if [ "$GOT" != "$HEAD_SHA" ]; then
    echo "FAILED: $BRANCH on the remote is $GOT, not the verified $HEAD_SHA" >&2
    exit 4
fi
echo "pushed and read back: $BRANCH = $HEAD_SHA"
