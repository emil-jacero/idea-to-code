import json, collections
r=json.load(open("features.json"))
RUN={"run","check_output","Popen","check_call","run_check_tree","run_build","run_check","run_migrate","run_hook","run_script","run_tree_check","run_page","run_blocked","run_all","run_argv","run_line","spec_from_file_location","exec_module","import_module","load_module","tool","main","ask_inbox","pull","use_fake","run_lint","lint"}
CON={"safe_load","load","loads","parse","read_workflow","WorkflowReader","load_json","parse_svg","load_map","read_record","read_config","getroot","fromstring"}
WORD={"sentences","has_sentence","matching_sentences","paragraphs","has_paragraph","section_of","section","assertRule","assertParagraph","find_passage","passages","top_bullets","blocks"}
out=[]
for t in r:
    s=set(t["calls"])|set(t["helpers"])
    t["run"]=bool(s&RUN); t["con"]=bool(s&CON); t["word"]=bool(s&WORD)
    t["md"]=any((".md" in x) or "SKILL" in x for x in t["strs"])
    out.append(t)
json.dump(out,open("sig.json","w"))
c=collections.defaultdict(collections.Counter)
for t in out: c[t["file"]][("R" if t["run"] else "-")+("C" if t["con"] else "-")+("W" if t["word"] else "-")+("m" if t["md"] else "-")]+=1
for f,cc in sorted(c.items()): print(f, dict(cc))
