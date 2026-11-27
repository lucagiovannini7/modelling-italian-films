"""Execute every cell of the Italian notebook with a stub spaCy, on real data."""
import json, sys, types, re, os, traceback
NB, WORK = sys.argv[1], sys.argv[2]
os.makedirs(WORK, exist_ok=True); os.chdir(WORK)

class Tok:
    def __init__(s, text, i):
        s.text=text; s.i=i
        low=text.lower()
        s.lemma_ = (low[:-1] if low.endswith(("e","i")) and len(low)>4 else low)
    @property
    def is_space(s): return not s.text.strip()
    @property
    def is_punct(s): return bool(re.fullmatch(r"\W+", s.text))
    @property
    def is_alpha(s): return s.text.isalpha()
class Span:
    def __init__(s, doc, a, b): s._d, s.start, s.end = doc, a, b
    @property
    def text(s): return " ".join(t.text for t in s._d._toks[s.start:s.end])
    def __iter__(s): return iter(s._d._toks[s.start:s.end])
class Doc:
    def __init__(s, text):
        s.text=text
        s._toks=[Tok(w,i) for i,w in enumerate(re.findall(r"\w+|[^\w\s]", text))]
        s.sents=[]
        start=0
        for i,t in enumerate(s._toks):
            if t.text in ".!?":
                s.sents.append(Span(s,start,i+1)); start=i+1
        if start < len(s._toks): s.sents.append(Span(s,start,len(s._toks)))
        if not s.sents: s.sents=[Span(s,0,len(s._toks))]
    def __iter__(s): return iter(s._toks)
    def __len__(s): return len(s._toks)
    def __getitem__(s,k):
        if isinstance(k,slice): return Span(s,k.start,k.stop)
        return s._toks[k]
class PhraseMatcher:
    def __init__(s, vocab, attr=None): s.pats=[]
    def add(s, key, docs): s.pats.extend(" ".join(t.text.lower() for t in d) for d in docs)
    def __call__(s, doc):
        toks=[t.text.lower() for t in doc._toks]; out=[]
        for p in s.pats:
            pt=p.split()
            for i in range(len(toks)-len(pt)+1):
                if toks[i:i+len(pt)]==pt: out.append((0,i,i+len(pt)))
        return out
def filter_spans(spans):
    best=[]; taken=set()
    for sp in sorted(spans, key=lambda x:(-(x.end-x.start), x.start)):
        r=set(range(sp.start,sp.end))
        if not (r & taken): best.append(sp); taken|=r
    return sorted(best, key=lambda x:x.start)
class NLP:
    pipe_names=["tok2vec","morphologizer","lemmatizer","senter"]; disabled=[]; vocab=None
    def pipe(s, texts, batch_size=64): 
        for t in texts: yield Doc(t)
    def enable_pipe(s,n): pass
spacy=types.ModuleType("spacy")
spacy.__version__="3.8.0-stub"
spacy.util=types.SimpleNamespace(get_installed_models=lambda:["it_core_news_sm"])
spacy.load=lambda n,**k: NLP()
m=types.ModuleType("spacy.matcher"); m.PhraseMatcher=PhraseMatcher
u=types.ModuleType("spacy.util"); u.filter_spans=filter_spans; u.get_installed_models=lambda:["it_core_news_sm"]
sys.modules["spacy"]=spacy; sys.modules["spacy.matcher"]=m; sys.modules["spacy.util"]=u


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
code=[(i,strip_magics("".join(c["source"]))) for i,c in enumerate(nb["cells"]) if c["cell_type"]=="code"]
g={"__name__":"__main__"}
for i,src in code:
    if src.lstrip().startswith("import importlib"):
        print(f"  cell {i:2d}  SKIPPED (installer)"); g["MODEL"]="it_core_news_sm"; continue
    if "rows = list(csv.DictReader(src.open" in src:
        src=src.replace("rows = list(csv.DictReader(src.open(encoding=\"utf-8-sig\", newline=\"\")))",
                        "rows = list(csv.DictReader(src.open(encoding=\"utf-8-sig\", newline=\"\")))[:300]")
    try:
        exec(compile(src,f"<cell {i}>","exec"),g); print(f"  cell {i:2d}  OK")
    except Exception as e:
        print(f"  cell {i:2d}  *** {type(e).__name__}: {e}"); traceback.print_exc(limit=4); break
