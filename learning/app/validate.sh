#!/usr/bin/env bash
set -e
cd "$(dirname "$0")"
echo "== corpus JSON integrity =="
for f in $(find corpus -name '*.json' -not -path 'corpus/_build/*' | sort); do
  python3 - "$f" <<'PY'
import json,sys,collections,re,os
f=sys.argv[1]; d=json.load(open(f))
if 'phrases' in d:
    p=d['phrases']; meta=d.get('meta',{}); ids=[x['id'] for x in p]
    dup=[k for k,v in collections.Counter(ids).items() if v>1]
    assert not dup, f"{f}: duplicate phrase ids {dup}"
    bad=[x['id'] for x in p if not x.get('en') or not x.get('category') or not x.get('forms',{}).get('en')]
    assert not bad, f"{f}: phrases missing en/category/forms {bad}"
    if meta.get('domain'):
        t=meta.get('target')
        assert t in meta.get('languages',[]), f"{f}: track target {t} not in languages"
        bad=[x['id'] for x in p if not x.get('forms',{}).get(t) or not x.get('situation') or x.get('domain')!=meta['domain'] or x.get('level')!=meta.get('level') or not x.get('outcomes')]
        assert not bad, f"{f}: track phrases missing {t}/situation/domain/level/outcomes {bad}"
        assert meta.get('phraseCount')==len(p), f"{f}: phraseCount {meta.get('phraseCount')} != {len(p)}"
    print(f"  OK {f}: {len(p)} phrases"); sys.exit(0)
if 'atoms' not in d:
    print(f"  -- {f}: manifest ({len(d.get('decks',[]))} decks), skipping corpus checks"); sys.exit(0)
a=d['atoms']; ids=[x['id'] for x in a]
kind=d.get('meta',{}).get('kind','concept')
dup=[k for k,v in collections.Counter(ids).items() if v>1]
miss=sorted({r for x in a for r in x.get('requires',[]) if r not in ids})
assert not dup, f"{f}: duplicate ids {dup}"
assert not miss, f"{f}: missing requires {miss}"
assert all(x.get('shell') for x in a), f"{f}: atoms missing shell"
if kind=='language':
    langs=d.get('meta',{}).get('languages',[])
    bad=[x['id'] for x in a if not x.get('gloss') or not all(l in x.get('forms',{}) and x['forms'][l].get('word') for l in langs)]
    assert not bad, f"{f}: language atoms missing gloss/forms {bad}"
    print(f"  OK {f}: {len(a)} language entries x {len(langs)} languages")
else:
    nq=[x['id'] for x in a if not x.get('quiz')]
    assert not nq, f"{f}: atoms without quiz {nq}"
    bad=[x['id'] for x in a if not x.get('summary') or not x.get('depths')]
    assert not bad, f"{f}: atoms missing summary/depths {bad}"
    prose=lambda t: re.sub(r'\$\$[\s\S]*?\$\$','',t)
    long=sorted({x['id'] for x in a for q in x['quiz'] if len(prose(q.get('answer','')))>400})
    if os.path.basename(f) in ('biophysics.json',):
        assert not long, f"{f}: answers over 400 prose chars {long}"
    elif long:
        print(f"  WARN {f}: {len(long)} atoms with answers over 400 prose chars")
    print(f"  OK {f}: {len(a)} atoms, no dupes/missing/empty")
PY
done
echo "== manifest consistency =="
python3 - <<'PY'
import json,os
m=json.load(open('corpus/index.json'))
decks=m.get('decks',[])
ids=[d['id'] for d in decks]
assert len(ids)==len(set(ids)), f"manifest: duplicate deck ids {ids}"
for d in decks:
    assert d.get('id') and d.get('file') and d.get('pill'), f"manifest: deck missing id/file/pill: {d}"
    assert os.path.exists(d['file']), f"manifest: deck file not found: {d['file']}"
tracks=m.get('tracks',[])
tids=[t['id'] for t in tracks]
assert len(tids)==len(set(tids)), f"manifest: duplicate track ids {tids}"
for t in tracks:
    assert t.get('id') and t.get('file') and t.get('label') and t.get('target'), f"manifest: track missing id/file/label/target: {t}"
    assert os.path.exists(t['file']), f"manifest: track file not found: {t['file']}"
    assert json.load(open(t['file'])).get('meta',{}).get('target')==t['target'], f"manifest: track target mismatch: {t['id']}"
print(f"  OK corpus/index.json: {len(decks)} built-in decks, {len(tracks)} tracks, all files present")
PY
echo "== JS syntax =="
for f in js/*.js; do node --check "$f" && echo "  OK $f"; done
echo "== engine simulation =="
node -e '
const g=globalThis,fs=require("fs"),store={};
g.localStorage={getItem:k=>store[k]??null,setItem:(k,v)=>store[k]=String(v),removeItem:k=>delete store[k]};
const base="'"$PWD"'";
const corpus=fs.readFileSync(base+"/corpus/biophysics.json","utf8");
g.fetch=async()=>({json:async()=>JSON.parse(corpus)});
require(base+"/js/fsrs.js");require(base+"/js/engine.js");
(async()=>{const E=new g.Engine();await E.load("x");
let now=Date.now(),guard=0;
for(let d=0;d<60;d++){const t=now+d*86400000;const r=E.route(t);for(const it of r)E.grade(it.id,3,"recall",t);if(++guard>200)break;}
const s=E.summary(now+60*86400000);
if(s.introduced!==E.atoms.length){console.error("FAIL: not all introduced",s);process.exit(1);}
console.log("  OK engine: all",s.introduced,"introduced, xp",s.xp,"streak",s.streak);
})().catch(e=>{console.error("FAIL",e);process.exit(1);});
'
echo "== placement diagnostic (bkt-efk) =="
node test-diagnostic.mjs
echo "== placement flow headless smoke (bkt-efk) =="
node test-headless-flow.mjs | tail -2
echo "== test-yourself assessment + deterministic grader (bkt-v7y / bkt-3so) =="
node test-assess.mjs | tail -3
echo "== test-yourself flow headless smoke (bkt-v7y) =="
node test-assess-flow.mjs | tail -2
echo "== language learn flow: word drill + transposition typo + cloze (bkt-m9j) =="
node test-lang-flow.mjs | tail -3; test "${PIPESTATUS[0]}" -eq 0
echo "== Polingual word explorer smoke (bkt-nhy) =="
node test-explorer.mjs
echo "ALL VALIDATIONS PASSED"
