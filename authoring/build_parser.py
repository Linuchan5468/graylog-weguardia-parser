"""Generate a disconnected Graylog 7.1.9 parser using the project's canonical fields."""
import json, re, uuid, zipfile, csv
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / 'graylog'
OUT.mkdir(exist_ok=True)
rules = []
q = lambda v: json.dumps(v, ensure_ascii=False)
def add(name, stage, when, actions):
    title = 'weguardia_r1_' + name
    source = 'rule '+q(title)+'\nwhen\n  '+when+'\nthen\n'+''.join('  '+a+';\n' for a in actions)+'end\n'
    rules.append(dict(title=title, stage=stage, source=source))
def sf(k,v): return 'set_field('+q(k)+', '+v+')'
def rx(p,v): return 'regex('+q(p)+', '+v+')'
def ts(k): return 'to_string($message.'+k+')'
envelope = r'(?s)^(\S+) log\|([a-zA-Z0-9_]+)\|(.*)$'
match = rx(envelope,ts('message'))+'.matches == true'
add('entry',0,'has_field("message") AND NOT has_field("weguardia_parser_version") AND '+match,[
    'let e = regex('+q(envelope)+', '+ts('message')+', ["device", "category", "payload"])',
    sf('devname','e["device"]'),sf('vendor',q('Weguardia')),sf('app',q('weguardia')),
    sf('weguardia_category','e["category"]'),sf('_wg_payload','e["payload"]'),
    sf('weguardia_parser_version',q('1.0')),sf('weguardia_parse_status',q('unsupported'))])

# Parse the header separately from the free-text terminal description/mail body.
add('header',1,'has_field("_wg_payload")',[
    'let h = regex("(?s)^(.*?)(?:[|](?:description|message)=.*)?$", '+ts('_wg_payload')+', ["header"])',
    sf('_wg_header','h["header"]')])
mapping = {
 'sip':('srcip','ip'),'dip':('dstip','ip'),'sport':('srcport','port'),'dport':('dstport','port'),
 'protocol':('proto','proto'),'act':('action','string'),'event':('event','string'),
 'event_code':('eventcode','string'),'session_id':('sessionid','string'),'rule_num':('policyid','string'),
 'uid':('userid','string'),'user':('user','string'),'result':('result','string'),
 'loglev':('severity','severity'),'group':('weguardia_group','string'),'grouplev':('weguardia_grouplev','long'),
 'req_byte':('sentbyte','long'),'res_byte':('rcvdbyte','long'),
 'req_packet':('sentpkt','long'),'res_packet':('rcvdpkt','long'),'delta_time':('duration','long'),
 'create_time':('weguardia_create_time','long'),'end_time':('weguardia_end_time','long'),
 'timeout':('weguardia_timeout','long'),'module':('weguardia_module','string'),
 'device':('weguardia_device','string'),'subject':('subject','string'),
 'r_sip':('weguardia_reply_srcip','ip'),'r_dip':('weguardia_reply_dstip','ip'),
 'r_sport':('weguardia_reply_srcport','port'),'r_dport':('weguardia_reply_dstport','port')}
patterns = {}
base = 'has_field("_wg_header")'
for raw,(field,kind) in mapping.items():
    p = r'(?:^|\|)'+raw+r'=([^|]+)'
    patterns[raw]=p
    guard=base+' AND '+rx(p,ts('_wg_header'))+'.matches == true'
    add('extract_'+raw,2,guard,['let x = regex('+q(p)+', '+ts('_wg_header')+', ["value"])',sf('_wg_'+raw,'x["value"]')])
    value=ts('_wg_'+raw)
    has='has_field('+q('_wg_'+raw)+')'
    valid='true'
    if kind=='ip': valid='is_ip(value: '+value+', attemptConversion: true)'; conv='to_ip(ip: '+value+', defaultToNull: true)'
    elif kind in ('port','proto','long','severity'):
        valid=rx('^[0-9]{1,18}$',value)+'.matches == true'
        limit={'port':65535,'proto':255,'severity':7}.get(kind)
        if limit is not None: valid+=' AND to_long('+value+') <= '+str(limit)
        conv='to_long('+value+')'
    else: conv=value
    add('convert_'+raw,3,has+' AND ('+valid+')',[sf(field,conv)])
    if valid!='true': add('invalid_'+raw,3,has+' AND NOT ('+valid+')',[sf('_wg_invalid','true')])
for key,target in [('description','msg'),('message','weguardia_mail_body')]:
    p=r'(?s)(?:^|\|)'+key+'=(.*)$'
    add('text_'+key,2,'has_field("_wg_payload") AND '+rx(p,ts('_wg_payload'))+'.matches == true',[
        'let x = regex('+q(p)+', '+ts('_wg_payload')+', ["value"])',sf(target,'x["value"]')])
categories={'fw_v4':'firewall','vpn':'vpn','user':'admin_audit','network':'network','system':'system','mail':'notification'}
for cat,kind in categories.items():
    add('category_'+cat,4,'has_field("_wg_payload") AND '+ts('weguardia_category')+' == '+q(cat),[
        sf('logtype',q(kind)),sf('eventfamily',q(kind)),sf('weguardia_parse_status',q('parsed'))])
for num,label in [(6,'tcp'),(17,'udp'),(1,'icmp'),(58,'icmpv6')]:
    add('protocol_'+str(num),4,'has_field("_wg_protocol") AND '+ts('_wg_protocol')+' == '+q(str(num)),[sf('ipproto',q(label))])
add('partial',5,'has_field("_wg_invalid")',[sf('weguardia_parse_status',q('partial'))])
# Graylog stops a pipeline when no rule satisfies a stage. Keep cleanup reachable
# for unknown categories, empty headers, and records with no conversion failures.
for st in (2,3,4,5):
    add('continue_'+str(st),st,'has_field("_wg_payload")',[sf('weguardia_parser_version',q('1.0'))])
temps=['_wg_payload','_wg_header','_wg_invalid']+['_wg_'+k for k in mapping]
add('cleanup',6,'has_field("_wg_payload")',['remove_field('+q(k)+')' for k in temps])
pipeline='pipeline "Weguardia syslog parser r1"\n'
for st in sorted({r['stage'] for r in rules}):
    pipeline+='stage '+str(st)+' match either\n'+''.join('  rule '+q(r['title'])+';\n' for r in rules if r['stage']==st)
pipeline+='end\n'
(OUT/'pipeline.txt').write_text(pipeline,encoding='utf-8')
(OUT/'all_rules.txt').write_text('\n'.join(r['source'] for r in rules),encoding='utf-8')
(OUT/'rule_manifest.json').write_text(json.dumps(rules,ensure_ascii=False,indent=2),encoding='utf-8')
pid=uuid.uuid5(uuid.NAMESPACE_URL,'urn:weguardia:graylog:content-pack')
ref=lambda x:{'@type':'string','@value':x}
def entity(kind,title,data):
    return {'v':'1','type':{'name':kind,'version':'1'},'id':str(uuid.uuid5(pid,kind+title)),
            'data':data,'constraints':[{'type':'server-version','version':'>=7.1.9'}]}
entities=[entity('pipeline_rule',r['title'],{'title':ref(r['title']),'description':ref('Weguardia parser r1'),'source':ref(r['source'])}) for r in rules]
entities.append(entity('pipeline','Weguardia syslog parser r1',{'title':ref('Weguardia syslog parser r1'),'description':ref('Connect only to the dedicated Weguardia source stream.'),'source':ref(pipeline),'connected_streams':[]}))
pack={'v':'1','id':str(pid),'rev':1,'name':'Weguardia Syslog Parser for Graylog 7.1.9','summary':'Canonical fields compatible with the project AXGATE/OPNsense parsers.',
      'description':'Disconnected parser. Local checks only; server import, compilation and simulator not tested.',
      'vendor':'Local Weguardia log analysis','url':'','server_version':'7.1.9','parameters':[],'entities':entities}
(OUT/'weguardia-graylog-7.1.9-content-pack-r1.json').write_text(json.dumps(pack,ensure_ascii=False,indent=2),encoding='utf-8')
with (OUT/'field_dictionary.csv').open('w',encoding='utf-8-sig',newline='') as f:
    w=csv.writer(f);w.writerow(['source','field','recommended_mapping'])
    for raw,(field,kind) in mapping.items():w.writerow([raw,field,{'ip':'ip','string':'keyword'}.get(kind,'long')])
assert len({e['id'] for e in entities})==len(entities)
assert set(re.findall(r'rule "([^"]+)";',pipeline))=={r['title'] for r in rules}
print(f'Generated {len(rules)} rules, 1 disconnected pipeline')

if __name__=='__main__':
    with zipfile.ZipFile(OUT/'weguardia-graylog-7.1.9-content-pack-r1.zip','w',zipfile.ZIP_DEFLATED) as z:
        for p in OUT.iterdir():
            if p.suffix in ('.json','.txt','.csv','.md'):z.write(p,p.name)
