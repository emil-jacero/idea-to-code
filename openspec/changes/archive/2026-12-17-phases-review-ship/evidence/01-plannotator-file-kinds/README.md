# How Plannotator sorts the files of a chapter

Read on 2026-12-16 from the binary of plannotator 0.29.30 (the bundled JavaScript of the review page), with `grep -a -o`. Nothing was run in Plannotator.

## Outcome

A file of a guided review gets one of four kinds, tested in this order: `generated`, `test`, `docs`, `code`.

- `test`: the base name matches a test pattern (`test_*.py`, `*_test.<ext>`, `*.test.<ext>`, `*.spec.<ext>`, `conftest.py`, `*.snap` and more), or ANY folder of the path is one of `__tests__`, `__snapshots__`, `__fixtures__`, `__mocks__`, `test`, `tests`, `spec`, `e2e`, `fixtures`, `testdata`, `testfixtures`.
- `docs`: the base name ends in `.md`, `.mdx`, `.markdown`, `.rst` or `.adoc`, or is a README, CHANGELOG, LICENSE and the like, or ANY folder of the path is `docs`, `doc` or `documentation`.
- `code`: everything else, config included.

The rule reads every folder of the path and the base name, never the first folder alone. So a path prefix such as `S2/` or `fix-1/` changes no kind. A prefix that is itself one of the folder names above (`docs/`, `test/`, `tests/`, `spec/`, `fixtures/`) would turn every file under it into that kind, so a part of the build must not take such a name as its prefix: `docs-pass/` is safe, `docs/` is not.

In this repo every `SKILL.md` is of the kind `docs`, and every file under `maintainer/fixtures/` is of the kind `test`.

## The extract

```text
const evt=new Set(["__tests__","__snapshots__","__fixtures__","__mocks__","test","tests","spec","e2e","fixtures","testdata","testfixtures"]),tvt=/^[a-z][A-Za-z0-9]*Test$/,nvt=/^.+\.(Unit)?Tests$/,Ane="(?:[cm]?[jt]sx?|rb|py|go|rs|java|kts?|swift|cs|fs|ex|exs|php|scala|dart|groovy|clj[cs]?|lua|erl|hs|ml|jl|r|c|cc|cpp|h|hpp|m|mm|vue|svelte)",rvt=new RegExp(`^[^.].*\\.(?:test|spec|cy|e2e|test-d)\\.${Ane}$|^.+_test\\.${Ane}$|^[^.].*\\.stories\\.[^/]+$|^test_.+\\.py$|^(?:conftest|tests)\\.py$|^.+\\.snap$`,"i");function ivt(e){const t=e.split("/"),n=t.pop()??"";return rvt.test(n)?!0:t.some((r,i)=>evt.has(r.toLowerCase())||nvt.test(r)||i>0&&t[i-1]==="src"&&tvt.test(r))}const ovt=new Set(["docs","doc","documentation"]),svt=/\.(?:md|mdx|markdown|rst|adoc)$/i,avt=/^(?:readme|changelog|changes|history|license|licence|copying|notice|contributing|authors|code_of_conduct|security|support)(?:\.[^/]*)?$|^(?:license|licence)-[^/]+$/i;function lvt(e){const t=e.split("/"),n=t.pop()??"";return svt.test(n)||avt.test(n)?!0:t.some(r=>ovt.has(r.toLowerCase()))}function dj(e,t){return(t?t.has(e):J0t(e))?"generated":ivt(e)?"test":lvt(e)?"docs":"code"}function kO(e,t,n){const r=new Map;for(const i of e){const o=dj(t(i),n),s=r.get(o);s?s.push(i):r.set(o,[i])}return Q0t.filter(i=>r.has(i)).map(i=>({kind:i,items:r.get(i)}))}function cvt(e,t){return`${e}:${t}`}function VU(e,t,n){return e.map(r=>r.type==="file"?{...r,fileIndex:n[r.fileIndex]}:{...r,path:cvt(t,r.path),children:r.children&&VU(r.children,t,n)})}function d2e(e,t,n){const r=e.map((s,l)=>({file:s,index:l})),i=n?r.filter(({file:s})=>n.h

```

The labels of the kinds, from the same binary:

```text
code:"Everything that is not a test, documentation or a generated file, config included",test:"Test files (such as *.test.ts, *_test.go, test_*.py) and files in test folders (tests, __tests__, spec, e2e, fixtures)",docs:"Documentation: Markdown and other prose, READMEs, changelogs, licences, and files in docs folders",generated:"Generated files: lockfiles, minified and source-map files, and files marked linguist-generated in .gitattributes"};function c5t(e,t){const n=t.trim();if(!n)return e;const r=new RegExp(`(${n.replace(/[.*+?^${}()|[\]\\]/g,"\\$

```

## The order of the kinds inside a chapter

From the same binary, the list that orders the groups of a chapter:

```text
const Q0t=["code","docs","test","generated"]
```

So a chapter shows its code first, then its docs, then its tests. A skill text is Markdown, so it stands under docs, after the code and before the tests.
