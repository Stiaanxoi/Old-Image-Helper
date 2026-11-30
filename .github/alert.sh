#!/usr/bin/env bash
# Sends the owner a plain-English alert, or clears it once things work again.
# GitHub emails the repo owner when an "issue" is opened or commented on, so an
# issue is used as the alert. One open alert per problem; it closes itself when
# the next run succeeds.
#
#   alert.sh open  "<title>" "<body file>"
#   alert.sh close "<title>"
#
# Needs: GH_TOKEN (the job's GITHUB_TOKEN with issues: write) and GITHUB_REPOSITORY.
set -u
action="$1"; title="$2"

existing=$(gh issue list --repo "$GITHUB_REPOSITORY" --state open --search "\"$title\" in:title" \
  --json number,title --jq ".[] | select(.title == \"$title\") | .number" | head -n1)

if [ "$action" = "open" ]; then
  body_file="$3"
  if [ -n "$existing" ]; then
    gh issue comment "$existing" --repo "$GITHUB_REPOSITORY" \
      --body "Still not working at $(date -u +'%d %b %Y %H:%M') UTC. Please follow the steps above."
  else
    gh issue create --repo "$GITHUB_REPOSITORY" --title "$title" --body-file "$body_file"
  fi
elif [ "$action" = "close" ] && [ -n "$existing" ]; then
  gh issue close "$existing" --repo "$GITHUB_REPOSITORY" \
    --comment "Working again as of $(date -u +'%d %b %Y %H:%M') UTC. Nothing more to do. This alert has closed itself."
fi
exit 0
