from pathlib import Path
import json,re,hashlib
ROOT=Path(__file__).resolve().parents[1]
config=json.loads((ROOT/'project.json').read_text(encoding='utf-8'))
p=ROOT/config['release'];d=json.loads(p.read_text(encoding='utf-8'))
assert d['rev']==config['revision']
entities=d['entities'];assert len({e['id'] for e in entities})==len(entities)
rules=[e for e in entities if e['type']['name']=='pipeline_rule'];pipes=[e for e in entities if e['type']['name']=='pipeline']
assert len(pipes)==1 and len(rules)==config['rules']
titles={e['data']['title']['@value'] for e in rules}
assert len(titles)==len(rules)
assert set(re.findall(r'\brule\s+"([^"]+)"',pipes[0]['data']['source']['@value']))<=titles
assert all(e['type']['name'] in ('pipeline_rule','pipeline') for e in entities)
assert not pipes[0]['data'].get('connected_streams')
manifest=json.loads((ROOT/'src/rule_manifest.json').read_text(encoding='utf-8'))
assert {r['title']:r['source'] for r in manifest}=={e['data']['title']['@value']:e['data']['source']['@value'] for e in rules}
assert (ROOT/'src/pipeline.txt').read_text(encoding='utf-8')==pipes[0]['data']['source']['@value']
for r in manifest:
 assert (ROOT/'src/rules'/(r['title'].replace(' ','_')+'.txt')).read_text(encoding='utf-8')==r['source']
report={'solution':config['solution'],'revision':d['rev'],'rules':len(rules),'pipelines':len(pipes),'structural_checks':'passed','sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'server_runtime_tested':False}
(ROOT/'validation/current_structure.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
print(json.dumps(report))
