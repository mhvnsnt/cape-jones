#!/usr/bin/env python3
"""Cape Jones studio naming gate.

Fails: Layer N / Symbol N / copy / (N) duplicates / personal paths.
Requires: stock- prefix (versioned) for library assets,
CJ-EP##-SC###-<stage>-vNNN for episode scene assets.
Docs (README.md, *.md, *.json registries/templates) are exempt from
prefix rules and from prose mentions of banned tokens; personal paths
are banned in every file, and banned tokens are banned in every filename.
Usage: studio_naming_gate.py [path ...]   (default: scan studio root,
excluding tools/fixtures/fail and this file; explicit paths scan exactly
what is given, which is how the FAIL fixtures are proven.)
Exit 0 = PASS, 1 = FAIL.
"""
import os, re, sys
BANNED=[(re.compile(r"\bLayer\s*\d+\b",re.I),"Layer N generic name"),
        (re.compile(r"\bSymbol\s*\d+\b",re.I),"Symbol N generic name"),
        (re.compile(r"(?<![A-Za-z])copy(?![A-Za-z])",re.I),"'copy' duplicate"),
        (re.compile(r"\(\d+\)"),"(N) duplicate suffix"),
        (re.compile(r"(/home/[^/\s]+/|/Users/[^/\s]+/|[A-Za-z]:\\Users\\)"),"personal path")]
STOCK=re.compile(r"^stock-[a-z0-9]+(-[a-z0-9]+)*-v\d{3}(\..+)?$")
SCENE=re.compile(r"^CJ-EP\d{2}(-SC\d{3})?-(board|layout|key|clean|final|comp|render)(-pack)?-v\d{3}(\..+)?$")
DOC_OK=lambda n: n=="README.md" or n.endswith(".md") or n in ("library-index.json","layout-pack-template.json","projects.json","project.json")
TEXT={".md",".json",".txt",".py",".csv",".yaml",".yml"}
def check_file(path,root_hint):
    disp=os.path.relpath(path) if os.path.isabs(path) else path
    errs=[]; name=os.path.basename(path); rel=path.replace(os.sep,"/")
    for rx,why in BANNED:
        if rx.search(name): errs.append(f"{disp}: banned {why} in filename")
    if os.path.splitext(name)[1].lower() in TEXT and os.path.isfile(path):
        try: body=open(path,errors="ignore").read()
        except OSError: body=""
        # content: personal paths always banned; generic names banned outside docs explaining the law
        for rx,why in BANNED:
            if why=="personal path" and rx.search(body): errs.append(f"{disp}: banned {why} in content")
            elif why!="personal path" and not name.endswith((".md",".json")) and rx.search(body):
                errs.append(f"{disp}: banned {why} in content")
    if DOC_OK(name): return errs
    if "/library/" in "/"+rel or rel.startswith("library/"):
        if not STOCK.match(name): errs.append(f"{disp}: library asset must match stock-<thing>-...-vNNN")
    elif "/episodes/" in "/"+rel or rel.startswith("episodes/"):
        if not SCENE.match(name): errs.append(f"{disp}: scene asset must match CJ-EP##-SC###-<stage>-vNNN")
    elif "/fixtures/" in "/"+rel:
        if not (STOCK.match(name) or SCENE.match(name)): errs.append(f"{disp}: fixture must be stock-/CJ- prefixed and versioned")
    return errs
def collect(paths,default):
    files=[]
    for p in paths:
        if os.path.isdir(p):
            for dp,dns,fns in os.walk(p):
                if default:
                    dns[:]=[d for d in dns if os.path.join(dp,d).replace(os.sep,"/").find("tools/fixtures/fail")<0]
                for f in fns:
                    fp=os.path.join(dp,f)
                    if default and os.path.abspath(fp)==os.path.abspath(__file__): continue
                    files.append(fp)
        elif os.path.isfile(p): files.append(p)
        else: files.append(p)  # missing path is itself a failure below
    return files
def main(argv):
    default=not argv
    root=os.path.dirname(os.path.dirname(os.path.abspath(__file__))) if default else None
    paths=argv or [root]
    files=collect(paths,default); errs=[]
    for f in files:
        if not os.path.exists(f): errs.append(f"{f}: does not exist"); continue
        errs+=check_file(f,root)
    for e in errs: print("FAIL",e)
    print(f"{'FAIL' if errs else 'PASS'}: {len(files)} file(s) checked, {len(errs)} violation(s)")
    return 1 if errs else 0
if __name__=="__main__": sys.exit(main(sys.argv[1:]))
