#!/usr/bin/env bash
set -euo pipefail

target_date=$1

build_site() {
    python -m src.validate_content
    python -m src.build_site
}

git add -- content
if git diff --cached --quiet; then
    echo "No content changes to commit."
    build_site
    exit 0
fi

base=$(git rev-parse HEAD)
git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
git commit -m "content: update $target_date issue"

for attempt in 1 2 3; do
    git fetch --no-tags origin master
    upstream=$(git rev-parse FETCH_HEAD)
    if git merge-base --is-ancestor HEAD "$upstream"; then
        echo "The issue commit is already on master."
        git merge --ff-only "$upstream"
        build_site
        exit 0
    fi
    if [[ "$upstream" == "$base" ]]; then
        if (( attempt > 1 )); then
            echo "::error::Push failed and master has not advanced. See the Git push error above."
            exit 1
        fi
    else
        if ! git merge-base --is-ancestor "$base" "$upstream" || ! git diff --quiet "$base" "$upstream" -- content; then
            echo "::error::Master history or content changed during generation. The saved checkpoint is available for review."
            exit 1
        fi
        echo "Master advanced from $base to $upstream without content changes. Rebuilding with the new revision."
        git rebase --onto "$upstream" "$base"
        base=$upstream
    fi

    build_site
    if git push origin HEAD:master; then
        exit 0
    fi
done

echo "::error::Push failed after three attempts. The saved checkpoint is available for recovery."
exit 1
