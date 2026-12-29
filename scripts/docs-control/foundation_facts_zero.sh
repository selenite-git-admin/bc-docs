#!/usr/bin/env bash
# foundation_facts_zero.sh (RL-61): build the platform schema from zero from a bc-db checkout's baseline and every
# forward migration, on a disposable container of the engine bc-db pins, then run `foundation_facts.py verify-heads`
# against it and the given bc-core checkout. No live database, no credential: the container is removed at exit.
#
# Usage: scripts/docs-control/foundation_facts_zero.sh <bc-db checkout> <bc-core checkout>
# Exit: that of verify-heads; 2 when the database cannot be built.
set -euo pipefail
ROOT=$(cd "$(dirname "${BASH_SOURCE[0]}")/../.." && pwd)
[[ $# == 2 && -d $1 && -d $2 ]] || { echo 'Usage: foundation_facts_zero.sh <bc-db checkout> <bc-core checkout>' >&2; exit 2; }
BCDB=$(cd "$1" && pwd)
BCCORE=$(cd "$2" && pwd)
PIN=$(node -e 'process.stdout.write(require(process.argv[1]).engine.pinned_reference)' "$BCDB/versions/contract.json") || exit 2
GITREF=$(git -C "$BCDB" rev-parse HEAD) || exit 2
NAME="bcdb-foundation-facts-$$"
DB=foundation_facts_zero
LOG=$(mktemp)
# The live schema is the migrations applied from zero, less those the live ledger records as never applied. They are
# named in config.json (not_applied_live); a name that is no file of the bc-db checkout is refused.
MIGRATIONS=$(mktemp -d)
cp "$BCDB"/migrations/*.sql "$MIGRATIONS/"
HELD=$(python3 -c 'import json,sys; print("\n".join(e["migration"] + (" may_be_absent" if e.get("may_be_absent") else "") for e in json.load(open(sys.argv[1])).get("not_applied_live", [])))' \
  "$ROOT/docs-control/foundation-facts/config.json") || exit 2
while read -r held flag; do
  [[ -z $held ]] && continue
  # An entry marked may_be_absent holds nothing while bc-db main does not carry the file.
  [[ -f $MIGRATIONS/$held || $flag != may_be_absent ]] || { echo "not in bc-db ${GITREF:0:8}, nothing to leave out: $held"; continue; }
  [[ -f $MIGRATIONS/$held ]] || { echo "not_applied_live names '$held', which is no migration of bc-db $GITREF" >&2; exit 2; }
  rm "$MIGRATIONS/$held"
  echo "left out (not applied live): $held"
done <<<"$HELD"
python3 "$ROOT/scripts/docs-control/foundation_facts.py" check-held --bc-db "$BCDB" || exit $?
# bc-db's own scratch guard (RL-67, RL-71): the container is checked and marked before the first write, and the
# governed runner is told that this cluster is a scratch one.
. "$BCDB/tools/tests/scratch-guard.sh"
cleanup() { rm -rf "$LOG" "$MIGRATIONS"; scratch_remove "$NAME"; }
trap cleanup EXIT

docker run -d --name "$NAME" -e POSTGRES_PASSWORD=disposable "$PIN" >/dev/null || exit 2
scratch_claim "$NAME" || exit 2
docker exec "$NAME" psql -U postgres -X -q -v ON_ERROR_STOP=1 -d postgres -c \
  "CREATE DATABASE $DB TEMPLATE template0 ENCODING 'UTF8' LC_COLLATE 'en_US.utf8' LC_CTYPE 'en_US.utf8' LOCALE_PROVIDER libc" || exit 2
scratch_mark_database "$NAME" "$DB" && scratch_assert_marked "$NAME" "$DB" || exit 2
if ! (cd "$BCDB" && node tools/runner/runner.js apply \
      --psql "docker exec -i $NAME psql -U postgres -X -v ON_ERROR_STOP=1 -d $DB" \
      --baseline baseline/candidate/0000_baseline.sql --migrations "$MIGRATIONS" --principal bootstrap \
      --git-ref "$GITREF" \
      --review-disposition-sha256 "sha256:$(printf 'foundation-facts-zero' | shasum -a 256 | cut -d' ' -f1)") >"$LOG" 2>&1; then
  tail -40 "$LOG" >&2
  echo "bc-db $GITREF does not apply from zero" >&2
  exit 2
fi
echo "platform schema built from zero at bc-db ${GITREF:0:8}"
python3 "$ROOT/scripts/docs-control/foundation_facts.py" verify-heads --bc-core "$BCCORE" \
  --psql "docker exec -i $NAME psql -U postgres -d $DB"
