"""Static audit: syntax + undefined names across every notebook, magics stripped."""
import ast, builtins, glob, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import paths as P

PATH_NAMES = {n for n in dir(P) if n.isupper()} | {"check", "Path"}
B = set(dir(builtins))

def strip_magics(src):
    out = []
    for line in src.split("\n"):
        t = line.lstrip()
        out.append(" " * (len(line) - len(t)) + "pass" if t.startswith(("%", "!")) else line)
    return "\n".join(out)

def audit(p):
    nb = json.load(open(p, encoding="utf-8"))
    defined, errs, und = set(), 0, []
    for i, c in enumerate(nb["cells"]):
        if c["cell_type"] != "code": continue
        src = strip_magics("".join(c["source"]))
        try: tree = ast.parse(src)
        except SyntaxError as e:
            errs += 1; print(f"  cell {i}: {e}"); continue
        used, asg = set(), set()
        class V(ast.NodeVisitor):
            def visit_Name(s, n): (used if isinstance(n.ctx, ast.Load) else asg).add(n.id)
            def visit_FunctionDef(s, n):
                asg.add(n.name)
                for a in list(n.args.args) + list(n.args.kwonlyargs) + list(n.args.posonlyargs):
                    asg.add(a.arg)
                if n.args.vararg: asg.add(n.args.vararg.arg)
                if n.args.kwarg:  asg.add(n.args.kwarg.arg)
                s.generic_visit(n)
            def visit_Lambda(s, n):
                for a in list(n.args.args) + list(n.args.kwonlyargs) + list(n.args.posonlyargs):
                    asg.add(a.arg)
                if n.args.vararg: asg.add(n.args.vararg.arg)
                if n.args.kwarg:  asg.add(n.args.kwarg.arg)
                s.generic_visit(n)
            def visit_Import(s, n):
                for a in n.names: asg.add((a.asname or a.name).split(".")[0])
            def visit_ImportFrom(s, n):
                for a in n.names: asg.add(a.asname or a.name)
        V().visit(tree)
        for n in ast.walk(tree):
            if isinstance(n, (ast.For, ast.comprehension)):
                for t in ast.walk(n.target):
                    if isinstance(t, ast.Name): asg.add(t.id)
            if isinstance(n, ast.withitem) and n.optional_vars is not None:
                for t in ast.walk(n.optional_vars):
                    if isinstance(t, ast.Name): asg.add(t.id)
            if isinstance(n, ast.ExceptHandler) and n.name: asg.add(n.name)
        u = sorted(x for x in used if x not in defined and x not in asg
                   and x not in B and x not in PATH_NAMES)
        if u: und.append((i, u))
        defined |= asg
    return errs, und

ok = True
for p in sorted(glob.glob(str(Path(__file__).resolve().parents[1] / "notebooks" / "*.ipynb"))):
    errs, und = audit(p)
    status = "clean" if not errs and not und else f"errors={errs} undefined={und}"
    if status != "clean": ok = False
    print(f"{Path(p).name:28s} {status}")
sys.exit(0 if ok else 1)
