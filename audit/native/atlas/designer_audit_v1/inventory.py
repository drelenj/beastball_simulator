"""Run at repository root. Flag syntax for manual review. This inventory is not a finding count."""
import ast,csv,sys,subprocess
from pathlib import Path
sha=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip()
files=set()
for folder in ('b1','core_src','native','native/emergence','native/rulebook'):
 for f in Path(folder).glob('*.py'):
  if f.name.startswith(('test','__')):continue
  files.add(f)
with open('Limit-inventory.csv','w',newline='',encoding='utf-8-sig') as fp:
 w=csv.writer(fp);w.writerow(['Module','Line','Scope','Review trigger','Expression','Source'])
 count=0;lines=0
 for f in sorted(files):
  body=f.read_text();t=ast.parse(body);lines+=len(body.splitlines())
  nodes=[]
  class Scan(ast.NodeVisitor):
   fn='module'
   def visit(self,n):
    old=self.fn;what=None
    if isinstance(n,(ast.FunctionDef,ast.ClassDef,ast.AsyncFunctionDef)):self.fn=n.name
    if isinstance(n,ast.Compare):what='comparison'
    elif isinstance(n,ast.Call) and ast.unparse(n.func).split('.')[-1] in ('min','max','clip','clamp','_clamp','round','next','sorted','nsmallest','nlargest'):what='bound or selection'
    elif isinstance(n,ast.Subscript) and isinstance(n.slice,ast.Slice):what='slice'
    elif isinstance(n,ast.Break):what='early break'
    elif isinstance(n,(ast.Assign,ast.AnnAssign)) and self.fn=='module' and any(isinstance(a,ast.Constant) and type(a.value) in (int,float) for a in ast.walk(n)):what='numeric setting'
    elif isinstance(n,(ast.If,ast.IfExp)) and not any(isinstance(a,ast.Compare) for a in ast.walk(n.test)):what='flag or predicate';n1=n.test
    if what:
     expr=ast.unparse(n1 if what=='flag or predicate' else n).replace('\n',' ')[:400]
     nodes.append((n.lineno,self.fn,what,("'"+expr if expr[:1] in ('=','+','-','@') else expr)))
    self.generic_visit(n);self.fn=old
  Scan().visit(t)
  for ln,fn,what,expr in sorted(nodes):
   w.writerow([str(f),ln,fn,what,expr,f'https://github.com/drelenj/beastball_simulator/blob/{sha}/{f}#L{ln}']);count+=1
print(len(files),lines,count,sha)
