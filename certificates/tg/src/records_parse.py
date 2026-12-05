import re, json, sys
SRC='../walk/_src/Task7009fae2c18e45438884b677.lean'
pat=re.compile(r'^noncomputable def (r\d+) := make3 \(prepC pageLitL\) encD (true|false) 0x([0-9a-f]+) (\d+) (\d+) (\d+) (\d+) (\d+) (\d+) \(by decide\)$')
recs=[]
for line in open(SRC):
    m=pat.match(line.strip())
    if m:
        recs.append(dict(name=m.group(1),m=m.group(2),code=m.group(3),n=int(m.group(4)),
                         a=int(m.group(5)),l=int(m.group(6)),h=int(m.group(7)),
                         u=int(m.group(8)),v=int(m.group(9))))
print("records:",len(recs))
print("first:",recs[0])
print("chain ok:", all(recs[i]['u']==recs[i+1]['l'] and recs[i]['v']==recs[i+1]['h'] for i in range(len(recs)-1)))
print("a step ok:", all(recs[i+1]['a']==recs[i]['a']+3145728*64 for i in range(len(recs)-1)))
print("n set:", set(r['n'] for r in recs), "m set:", set(r['m'] for r in recs))
print("codes:", sorted(set(r['code'] for r in recs))[:6])
json.dump(recs, open('out/records.json','w'), indent=0)
