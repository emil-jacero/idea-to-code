#!/bin/sh
# Run each test file of the suite on its own and print: seconds, tests run, result, file.
cd "$1" || exit 2
for f in maintainer/test_*.py; do
  m=$(echo "${f%.py}" | tr / .)
  s=$(date +%s.%N)
  out=$(python3 -m unittest "$m" 2>&1 | tail -3)
  e=$(date +%s.%N)
  n=$(printf '%s\n' "$out" | sed -n 's/^Ran \([0-9]*\) test.*/\1/p')
  r=$(printf '%s\n' "$out" | grep -E '^(OK|FAILED)' | head -1)
  printf '%.1f\t%s\t%s\t%s\n' "$(echo "$e - $s" | bc)" "$n" "$r" "$f"
done
