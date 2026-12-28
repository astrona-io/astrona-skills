#!/usr/bin/env bash
# Verify a scaffolded course repo hangs together.
#
#   scripts/check_course_tree.sh <course-root>
#
# Checks:
#   1. astrona.yaml parses as YAML.
#   2. every `path:` in astrona.yaml exists on disk.
#   3. every module dir named in the blueprint has a course.md.
#   4. every course.md / quiz.md on disk is referenced by astrona.yaml.
#   5. every relative Markdown link in a section README resolves.
#   6. code fences are balanced in every course.md and quiz.md.
#
# Prints `ok` / `FAIL` / `warn` lines. Exit 0 when no FAIL, 1 otherwise, 2 on bad args.
set -uo pipefail

[ $# -eq 1 ] || { echo "usage: check_course_tree.sh <course-root>" >&2; exit 2; }
ROOT="$(cd "$1" 2>/dev/null && pwd)" || { echo "ERROR: not a directory: $1" >&2; exit 2; }

fails=0
ok()   { printf 'ok    %s\n' "$1"; }
fail() { printf 'FAIL  %s\n' "$1"; fails=$((fails + 1)); }
note() { printf 'warn  %s\n' "$1"; }

MANIFEST="$ROOT/astrona.yaml"
[ -f "$MANIFEST" ] || MANIFEST="$ROOT/astrona.yml"
if [ ! -f "$MANIFEST" ]; then
  fail "no astrona.yaml at $ROOT — run scripts/sync_manifest.py"
  exit 1
fi

if command -v python3 >/dev/null 2>&1; then
  if python3 -c "import yaml,sys; yaml.safe_load(open(sys.argv[1]))" "$MANIFEST" 2>/dev/null; then
    ok "astrona.yaml parses"
  else
    fail "astrona.yaml does not parse as YAML"
  fi
else
  note "python3 missing — skipped YAML parse check"
fi

# 2. manifest paths exist
missing=0
while IFS= read -r p; do
  [ -n "$p" ] || continue
  [ -e "$ROOT/$p" ] || { fail "astrona.yaml references missing path: $p"; missing=$((missing + 1)); }
done < <(grep -E '^[[:space:]]*path:' "$MANIFEST" | sed -E 's/^[[:space:]]*path:[[:space:]]*//; s/^"//; s/"$//')
[ "$missing" -eq 0 ] && ok "every astrona.yaml path exists"

# 3 + 4. course files on disk vs manifest
orphans=0
while IFS= read -r f; do
  rel="${f#"$ROOT"/}"
  grep -qF "$rel" "$MANIFEST" || { note "not referenced in astrona.yaml: $rel"; orphans=$((orphans + 1)); }
done < <(find "$ROOT/sections" -name 'course*.md' -o -name 'quiz.md' -o -name 'final-domain-quiz.md' 2>/dev/null | sort)
[ "$orphans" -eq 0 ] && ok "every course/quiz file is referenced"

while IFS= read -r d; do
  [ -f "$d/course.md" ] || fail "module dir without course.md: ${d#"$ROOT"/}"
done < <(find "$ROOT/sections" -mindepth 2 -maxdepth 2 -type d -name 'module-*' 2>/dev/null | sort)

# 5. relative links in section READMEs
badlinks=0
while IFS= read -r readme; do
  dir="$(dirname "$readme")"
  while IFS= read -r target; do
    case "$target" in http*|mailto:*|"#"*) continue ;; esac
    clean="${target%%#*}"
    [ -n "$clean" ] || continue
    [ -e "$dir/$clean" ] || { fail "broken link in ${readme#"$ROOT"/}: $clean"; badlinks=$((badlinks + 1)); }
  done < <(grep -oE '\]\(([^)]+)\)' "$readme" | sed -E 's/^\]\(//; s/\)$//')
done < <(find "$ROOT/sections" -maxdepth 2 -name 'README.md' 2>/dev/null | sort)
[ "$badlinks" -eq 0 ] && ok "section README links resolve"

# 6. fence balance
unbalanced=0
while IFS= read -r f; do
  n="$(grep -c '^\s*```' "$f")"
  [ $((n % 2)) -eq 0 ] || { fail "unbalanced code fences: ${f#"$ROOT"/}"; unbalanced=$((unbalanced + 1)); }
done < <(find "$ROOT/sections" -name '*.md' 2>/dev/null | sort)
[ "$unbalanced" -eq 0 ] && ok "code fences balanced"

if [ "$fails" -eq 0 ]; then
  echo "PASS  $ROOT"
  exit 0
fi
echo "FAILED  $fails problem(s)"
exit 1
