"""Bounded local extraction checks; not a Graylog DSL execution test."""
import csv, json, re, ipaddress, sys
from collections import Counter
from build_parser import ROOT, OUT, envelope, mapping, patterns, categories

counts=Counter();invalid=[];rows=0;extracted=Counter()
with open(sys.argv[1],encoding='utf-8-sig',newline='') as f:
    for i,row in enumerate(csv.DictReader(f),1):
        rows+=1
        m=re.fullmatch(envelope,row['message'])
        assert m, i
        cat,payload=m[2],m[3];counts[cat]+=1
        assert cat in categories
        header=re.match(r'(?s)^(.*?)(?:[|](?:description|message)=.*)?$',payload)[1]
        for raw,(target,kind) in mapping.items():
            x=re.search(patterns[raw],header)
            if not x:continue
            v=x[1];extracted[target]+=1
            try:
                if kind=='ip':ipaddress.ip_address(v)
                elif kind!='string':
                    assert re.fullmatch('[0-9]{1,18}',v)
                    assert int(v)<={'port':65535,'proto':255,'severity':7}.get(kind,10**18-1)
            except (AssertionError,ValueError):invalid.append({'row':i,'field':raw})
        # Every actual nonempty key before the terminal free text is covered.
        assert not {p.split('=',1)[0] for p in header.split('|') if '=' in p}-mapping.keys()
        for terminal in ('description','message'):
            marker='|'+terminal+'='
            if marker in payload:
                value=re.search(r'(?s)(?:^|\|)'+terminal+'=(.*)$',payload)[1]
                assert value==payload.split(marker,1)[1]

# Regression: embedded equals, pipes, newlines, empty addresses and port zero.
test='event=test|sip=|sport=0|description=a=b|sip=192.0.2.1\nsecond line'
h=re.match(r'(?s)^(.*?)(?:[|](?:description|message)=.*)?$',test)[1]
assert not re.search(patterns['sip'],h)
assert re.search(patterns['sport'],h)[1]=='0'
assert re.search(r'(?s)(?:^|\|)description=(.*)$',test)[1]=='a=b|sip=192.0.2.1\nsecond line'
report={'rows':rows,'categories':dict(counts),'invalid_values':invalid,'extracted_field_counts':dict(extracted),
        'local_extraction_checks_passed':True,'graylog_compiled':False,'server_import_tested':False,
        'limitation':'Python regex/extraction validation only; not Graylog pipeline execution or Java regex validation.'}
(OUT/'validation_summary.json').write_text(json.dumps(report,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False))
