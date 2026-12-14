"""Independent extra coverage: both witness words have period dividing p*R."""
from pathlib import Path
import json
cases=0; padded=0
for line in (Path(__file__).resolve().parent/'GENERAL_CERTIFICATES.jsonl').read_text(encoding='utf-8').splitlines():
 c=json.loads(line);n=c['collision_ring'];q=c['p']*c['R']
 if not(n%q==0 and q>0):raise RuntimeError('Period does not divide ring')
 for key in ['x','y']:
  w=c[key]
  if len(w)!=n or any(w[i]!=w[(i+q)%n] for i in range(n)):raise RuntimeError('Refined period failed: '+c['name']+' '+key)
 cases+=1;padded+=q<n
print(json.dumps(dict(status='PASS',cases=cases,padded_cases=padded,scope='Direct witness-period check only; not a universal proof')))
