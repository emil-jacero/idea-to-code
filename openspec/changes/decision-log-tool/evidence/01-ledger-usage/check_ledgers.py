import sys, re, yaml, collections, json, os
PHASE={'explore','propose','build','verify'}
SCOPE={'product','architecture','program-design','flow'}
KIND={'question','choice'}
STATUS={'open','settled','dropped','replaced'}
BY={'owner','delegated','agent','rule'}
LEADS={'adr','glossary','guide','idea','none'}
MARK={True,False,'open'}
QUOTE_KEYS={'idea','claim','source','read_at','question','reason','predicted_outcome','text','thoughts','evidence'}
ENTRY_REQ=['id','phase','scope','kind','status','opened_by','replaces','asked','question','options','recommended','reason','predicted_outcome','answer','thoughts','evidence','leads_to','observed']
for path in sys.argv[1:]:
    raw=open(path,encoding='utf-8').read()
    lines=raw.split('\n')
    out={'path':path}
    try:
        d=yaml.safe_load(raw); out['parses']=True
    except Exception as e:
        out['parses']=False; out['yaml_error']=type(e).__name__+': '+str(e).split('\n')[0][:120]; d=None
    if isinstance(d,dict):
        cl=d.get('claims') or []; en=d.get('entries') or []
        out['claims']=len(cl); out['entries']=len(en)
        out['top_keys_missing']=[k for k in ['idea','idea_history','claims','entries'] if k not in d]
        out['claim_problems']=[]
        for i,c in enumerate(cl):
            if not isinstance(c,dict): out['claim_problems'].append(f'claim{i} not map'); continue
            miss=[k for k in ['claim','mark','source','read_at'] if k not in c]
            if miss: out['claim_problems'].append(f'claim{i} missing {miss}')
            if c.get('mark') not in MARK: out['claim_problems'].append(f'claim{i} bad mark {c.get("mark")!r}')
        ids=[e.get('id') for e in en if isinstance(e,dict)]
        out['dup_ids']=[k for k,v in collections.Counter(ids).items() if v>1]
        probs=collections.Counter(); examples=collections.defaultdict(list)
        def P(tag,eid):
            probs[tag]+=1
            if len(examples[tag])<3: examples[tag].append(str(eid))
        for e in en:
            if not isinstance(e,dict): P('entry not map','?'); continue
            eid=e.get('id')
            for k in ENTRY_REQ:
                if k not in e: P(f'missing field {k}',eid)
            for k,enum in [('phase',PHASE),('scope',SCOPE),('kind',KIND),('status',STATUS),('leads_to',LEADS)]:
                if k in e and e[k] not in enum: P(f'invalid {k}={e[k]!r}',eid)
            a=e.get('answer')
            if isinstance(a,dict):
                if a.get('by') not in BY|{None}: P(f'invalid answer.by={a.get("by")!r}',eid)
            if e.get('kind')=='question' and 'predicted_answer' not in e: P('question missing predicted_answer',eid)
            if e.get('kind')=='choice' and e.get('predicted_answer') is not None: P('choice has predicted_answer',eid)
            if e.get('kind')=='question' and e.get('predicted_answer') is None and 'predicted_answer' in e and e.get('status')!='open': P('question predicted_answer null (not open)',eid)
            if e.get('predicted_outcome') is None and 'predicted_outcome' in e and e.get('status')!='open': P('predicted_outcome null',eid)
            if e.get('status')=='settled' and (not isinstance(a,dict) or a.get('choice') is None): P('settled with answer.choice null',eid)
            if e.get('status')=='settled' and isinstance(a,dict) and a.get('at') is None: P('settled with answer.at null',eid)
            if isinstance(a,dict) and a.get('by')=='rule' and not a.get('rule'): P('by rule without rule file',eid)
            if e.get('status')=='open' and a and isinstance(a,dict) and a.get('choice') is not None: P('open entry with answer',eid)
            if isinstance(a,dict) and a.get('choice') is not None and a.get('choice')!='other' and isinstance(e.get('options'),dict) and a.get('choice') not in e['options']: P('answer.choice not in options',eid)
            if e.get('recommended') is not None and isinstance(e.get('options'),dict) and e['recommended'] not in e['options']: P('recommended not in options',eid)
            for ref in ['opened_by','replaces']:
                v=e.get(ref)
                if v is not None and v not in ids: P(f'{ref} dangling',eid)
            if e.get('status')=='replaced' and not any(isinstance(x,dict) and x.get('replaces')==eid for x in en): P('replaced without successor',eid)
            if isinstance(e.get('options'),dict) and any(isinstance(v,str) and v.strip() in ('','null') for v in e['options'].values()): P('empty option text',eid)
        out['problems']={k:[v,examples[k]] for k,v in probs.items()}
        # raw text-quoting check
        unq=collections.Counter(); unq_ex=[]
        in_opts=None
        for n,l in enumerate(lines,1):
            s=l.rstrip()
            m=re.match(r'^(\s*)(?:- )?([A-Za-z_]+):\s*(.*)$',s)
            if not m: 
                continue
            ind,key,val=len(m.group(1)),m.group(2),m.group(3)
            if key=='options': in_opts=ind; continue
            if in_opts is not None and ind<=in_opts: in_opts=None
            isopt = in_opts is not None and ind>in_opts
            if (key in QUOTE_KEYS) or isopt:
                if val=='' or val.startswith('"') or val in ('null','[]','|','>') or val.startswith('#') or val.startswith("'") and False: continue
                if val.startswith('`') or ': ' in val or ' #' in val or True:
                    unq[key if not isopt else 'option']+=1
                    if len(unq_ex)<4: unq_ex.append(f'{n}:{key}')
        out['unquoted_text']=dict(unq); out['unquoted_examples']=unq_ex
        out['status_counts']=dict(collections.Counter(e.get('status') for e in en if isinstance(e,dict)))
        out['kind_counts']=dict(collections.Counter(e.get('kind') for e in en if isinstance(e,dict)))
        out['by_counts']=dict(collections.Counter((e.get('answer') or {}).get('by') for e in en if isinstance(e,dict) and isinstance(e.get('answer'),dict)))
        out['phase_counts']=dict(collections.Counter(e.get('phase') for e in en if isinstance(e,dict)))
    out['lines']=len(lines)
    print(json.dumps(out,default=str,ensure_ascii=False))
