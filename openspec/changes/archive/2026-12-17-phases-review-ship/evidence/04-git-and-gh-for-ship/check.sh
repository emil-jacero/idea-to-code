#!/bin/sh
# A runnable check for the plan of the Ship change: what git says about a merge with the
# default branch, and what is left to review after an approved commit. It builds three throwaway
# repos in a temp folder and prints what git answers. Run: sh check.sh
set -u
T=$(mktemp -d)
trap 'rm -r "$T"' EXIT
g() { git -c user.name=t -c user.email=nobody -c init.defaultBranch=main "$@"; }

new_repo() {
  mkdir "$T/$1" && cd "$T/$1" && g init -q
  printf 'one\ntwo\nthree\n' > a.txt; printf 'x\n' > b.txt
  g add . && g commit -q -m base
  g checkout -q -b work
  printf 'one\nTWO work\nthree\n' > a.txt; g commit -q -am 'work changes a'
}

echo '== 1. A branch that is only behind: main changed another file'
new_repo behind
g checkout -q main; printf 'y\n' > b.txt; g commit -q -am 'main changes b'; g checkout -q work
A=$(g rev-parse HEAD)
g merge-tree --write-tree --name-only HEAD main; echo "exit=$?"
echo "behind by: $(g rev-list --count HEAD..main)"

echo '== 2. A conflict: main changed the same line'
new_repo conflict
g checkout -q main; printf 'one\nTWO main\nthree\n' > a.txt; g commit -q -am 'main changes a'; g checkout -q work
A=$(g rev-parse HEAD)
g merge-tree --write-tree --name-only HEAD main; echo "exit=$?"
TREE=$(g merge-tree --write-tree HEAD main | head -1)
echo '-- the file in the tree of the automatic merge:'
g show "$TREE:a.txt"

echo '== 3. The approved commit A, then a merge of main with a resolution made by hand'
g merge -q main >/dev/null 2>&1; printf 'one\nTWO both\nthree\n' > a.txt; g commit -q -am 'merge main into work'
H=$(g rev-parse HEAD)
M=$(g merge-base HEAD main)
T2=$(g merge-tree --write-tree "$A" "$M" | head -1)
echo "-- git diff <tree of the automatic merge of A and main> HEAD:"
g diff "$T2" "$H"
echo "-- for comparison, git diff A..HEAD names: $(g diff --name-only "$A" "$H" | tr '\n' ' ')"

echo '== 4. The approved commit A, then a clean merge of main and nothing else'
cd "$T/behind"
A=$(g rev-parse HEAD)
g merge -q main -m 'merge main into work' >/dev/null 2>&1
H=$(g rev-parse HEAD); M=$(g merge-base HEAD main)
T2=$(g merge-tree --write-tree "$A" "$M" | head -1)
echo "-- git diff <tree of the automatic merge of A and main> HEAD: [$(g diff --stat "$T2" "$H")]"
echo "-- for comparison, git diff A..HEAD names: $(g diff --name-only "$A" "$H" | tr '\n' ' ')"

echo '== 5. No merge since the approval: the commit that the head already holds'
new_repo plain
A=$(g rev-parse HEAD)
printf 'z\n' > c.txt; g add c.txt; g commit -q -m 'a fix after the approval'
H=$(g rev-parse HEAD); M=$(g merge-base HEAD main)
T2=$(g merge-tree --write-tree "$A" "$M" | head -1)
echo "tree of the automatic merge equals the tree of A: $([ "$T2" = "$(g rev-parse "$A^{tree}")" ] && echo yes || echo no)"
echo "-- git diff <that tree> HEAD names: $(g diff --name-only "$T2" "$H" | tr '\n' ' ')"

echo '== 6. The per-commit view with --remerge-diff, first parents only (repo of case 3)'
cd "$T/conflict"
g log --first-parent --remerge-diff -p --format='commit %s' "$A"..HEAD 2>&1 | head -30
