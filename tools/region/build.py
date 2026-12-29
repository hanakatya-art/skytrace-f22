from pathlib import Path
def go(k):
 p=Path(__file__).resolve().parent/(k+'.py')
 if p.exists():
  print('Generating',k,flush=True)
  exec(compile(p.read_text(),str(p),'exec'),globals())
for p in ['common','airbase','metro','bridges','port','range','landmarks','groves']:go(p)
shadow_file()
pack()
