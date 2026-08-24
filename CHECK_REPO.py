from pathlib import Path
import ast, sys
root=Path(__file__).resolve().parent
bad=[]
for p in root.rglob('*.py'):
    try: ast.parse(p.read_text(errors='replace'))
    except Exception as e: bad.append((str(p.relative_to(root)),str(e)))
local=[]
needle='/'+'mnt'+'/'+'data'+'/'
for p in root.rglob('*'):
    if p.is_file() and p.name not in {'MANIFEST_SHA256.txt','CHECK_REPO_RESULT.txt'}:
        try:
            if needle in p.read_text(errors='strict'): local.append(str(p.relative_to(root)))
        except Exception: pass
print('python_syntax_failures',len(bad)); print('local_workspace_refs',len(local))
for x in bad: print('SYNTAX',*x)
for x in local: print('LOCALPATH',x)
sys.exit(1 if bad or local else 0)
