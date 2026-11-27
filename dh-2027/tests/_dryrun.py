"""Execute every cell of the notebook with a stub spaCy, on a subset of the real data."""
import json, sys, types, re, os, shutil, traceback

NB = sys.argv[1]; WORK = sys.argv[2]
os.makedirs(WORK, exist_ok=True); os.chdir(WORK)

# ---- stub spaCy: real sentence splitting, crude NER on capitalised sequences ----
class Tok:
    def __init__(s,t,i): s.text=t; s.lemma_=t.lower().rstrip('s') if len(t)>3 else t.lower()
    @property
    def is_space(s): return not s.text.strip()
    @property
    def is_punct(s): return bool(re.fullmatch(r'\W+', s.text))
    @property
    def is_alpha(s): return s.text.isalpha()
class Span:
    def __init__(s,toks,end,text=None,label=None,start=0):
        s._t=toks; s.end_char=end; s.text=text or ""; s.label_=label; s.start_char=start
    def __iter__(s): return iter(s._t)
class Doc:
    def __init__(s,text):
        s.text=text
        parts=[]; pos=0
        for m in re.finditer(r'[^.!?]+[.!?]?\s*', text):
            seg=m.group(0)
            if seg.strip(): parts.append((seg,m.end()))
        if not parts: parts=[(text,len(text))]
        s.sents=[Span([Tok(w,0) for w in seg.split()], end) for seg,end in parts]
        s.ents=[]
        for m in re.finditer(r'\b(?:[A-Z][a-z]{2,}(?:\s+[A-Z][a-z]{2,})?)\b', text):
            if m.start()==0: continue
            s.ents.append(Span([],0,text=m.group(0),label="GPE",start=m.start()))
    def __iter__(s): return iter([Tok(w,0) for w in s.text.split()])
class NLP:
    pipe_names=["tok2vec","tagger","attribute_ruler","lemmatizer","senter","ner"]
    disabled=[]
    def pipe(s,texts,batch_size=64,n_process=1):
        for t in texts: yield Doc(t)
    def enable_pipe(s,n): pass
spacy=types.ModuleType("spacy")
spacy.__version__="3.8.0-stub"
spacy.util=types.SimpleNamespace(get_installed_models=lambda: ["en_core_web_sm"])
spacy.load=lambda n,**k: NLP()
spacy.prefer_gpu=lambda: False
sys.modules["spacy"]=spacy
sys.modules["spacy.util"]=types.SimpleNamespace(get_installed_models=lambda:["en_core_web_sm"])


def strip_magics(src):
    """Remove IPython magics and shell escapes so the cell can be parsed/executed as Python."""
    out = []
    for line in src.split("\n"):
        t = line.lstrip()
        if t.startswith(("%", "!")):
            out.append(" " * (len(line) - len(t)) + "pass  # magic removed for dry run")
        else:
            out.append(line)
    return "\n".join(out)

nb=json.load(open(NB,encoding="utf-8"))
code=[(i,strip_magics(''.join(c['source']))) for i,c in enumerate(nb['cells']) if c['cell_type']=='code']
g={"__name__":"__main__"}
SUBSET=400
for n,(i,src) in enumerate(code):
    # shrink the corpus right after the US filter so the dry run is fast
    if "us = [r for r in rows if is_us(r)]" in src:
        src=src.replace("us = [r for r in rows if is_us(r)]",
                        f"us = [r for r in rows if is_us(r)][:{SUBSET}]")
    # auto-fill the human review step
    if 'ACCEPT = {"place"}' in src:
        pre=('import csv as _c\n'
             'rws=list(_c.DictReader(open(review,encoding="utf-8-sig",newline="")))\n'
             'for k,_r in enumerate(rws): _r["verdict"]="place" if k%3 else "person"\n'
             'with open(review,"w",encoding="utf-8-sig",newline="") as _f:\n'
             '    _w=_c.DictWriter(_f,fieldnames=list(rws[0].keys())); _w.writeheader(); _w.writerows(rws)\n')
        src=pre+src
    try:
        exec(compile(src,f"<cell {i}>","exec"),g)
        print(f"  cell {i:2d}  OK")
    except Exception as e:
        print(f"  cell {i:2d}  *** {type(e).__name__}: {e}")
        traceback.print_exc(limit=3)
        break
