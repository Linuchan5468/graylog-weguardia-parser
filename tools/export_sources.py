from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[1]
c=json.loads((ROOT/'project.json').read_text(encoding='utf-8'));d=json.loads((ROOT/c['release']).read_text(encoding='utf-8'))
rows=[];(ROOT/'src/rules').mkdir(parents=True,exist_ok=True)
for e in d['entities']:
 if e['type']['name']=='pipeline_rule':
  t=e['data']['title']['@value'];s=e['data']['source']['@value'];rows.append({'title':t,'source':s});(ROOT/'src/rules'/(t.replace(' ','_')+'.txt')).write_text(s,encoding='utf-8')
 elif e['type']['name']=='pipeline':(ROOT/'src/pipeline.txt').write_text(e['data']['source']['@value'],encoding='utf-8')
(ROOT/'src/rule_manifest.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
print('Exported',len(rows),'rules')
