import json,sys,time,urllib.request,urllib.parse
sp=sys.argv[1];W=json.load(open(sp+'/words.json'))
C={}
def ent(w):
  if w in C: return C[w]
  p=f"https://kaikki.org/dictionary/Spanish/meaning/{urllib.parse.quote(w[0])}/{urllib.parse.quote(w[:2])}/{urllib.parse.quote(w)}.jsonl"
  try: r=urllib.request.urlopen(urllib.request.Request(p,headers={'User-Agent':'Mozilla/5.0'}),timeout=20).read().decode()
  except Exception: r=''
  time.sleep(.1)
  out=[]
  for l in r.splitlines():
    e=json.loads(l)
    if e.get('pos') in ('character','letter','name','symbol','romanization'): continue
    for s in e.get('senses',[]):
      g=' '.join(s.get('glosses',[]))
      if not g or 'letter' in g: continue
      out.append((g,[f['word'] for f in s.get('form_of',[])]))
  C[w]=out;return out
def pick(w,sub):
  ss=ent(w)
  if not ss: raise SystemExit('no entry '+w)
  if sub is None: return ss[0]
  m=[s for s in ss if sub in s[0]]
  if not m: raise SystemExit(f'no sense {sub!r} for {w}: {[s[0][:40] for s in ss]}')
  return m[0]
OV={'sujetado':('past participle','secure'),'escalera':('ladder',None),'escaleras':('plural','ladder'),'cascos':('plural of casco','helmet'),
'haya':('present sub',None),'trata':('present indicati',None),'caídas':('plural of caída','fall (act'),
'tarda':('tardar','take some amount'),'diga':('present sub',None),'patrón':('boss',None),'prender':('turn on',None),'equipo':('equipment',None),
'alrededor':('around',None),'bata':('smock',None),'libre':('unconstrained',None),'caretas':('plural of careta','face mask'),
'entre':('present su',None),'sienta':('sentir',None),'desde':('from (a location)',None),'protectoras':('feminine plural of protector',None),
'solo':('only; solely',None),'oídos':(None,'inner ear'),'alta':('feminine singular of alto','high'),'trabajadores':(None,'worker'),'mantega':None,'deben':(None,'must'),'debe':(None,'must'),'hay':(None,'there'),'lleve':(None,'carry'),'trata':('present indicati','about'),'llevar':('wear',None),'superior':('upper',None),'pesticidas':(None,'pesticide'),'dispositivos':(None,'device'),'tapones':(None,'plug')}
LIT={'brazalete':'cuff (ODPHP parallel English)'}
G={}
for w in W:
  if w in LIT: G[w]=LIT[w];continue
  if w=='mantega':
    g,fo=pick('mantenga',None);G[w]='[sic] for mantenga: '+g+'; mantener: '+pick('mantener',None)[0];continue
  a,b=OV.get(w,(None,None))
  g,fo=pick(w,a)
  if fo and ' ' not in fo[0] and ent(fo[0]): g=g+'; '+fo[0]+': '+pick(fo[0],b)[0]
  G[w]=g[:140]
json.dump(G,open(sp+'/gl2.json','w'),ensure_ascii=False,indent=0)
for k in ['sujetado','cascos','prender','patrón','caídas','oídos','escaleras','alta','entre','mantega','trabajadores']: print(k,'=',G[k])
