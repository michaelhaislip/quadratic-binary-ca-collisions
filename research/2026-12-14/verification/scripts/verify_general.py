"""Independent exact controls: direct collision replay and exhaustive tiny affine-map lemma."""
import hashlib,itertools,json,sys,time
from pathlib import Path
here=Path(__file__).resolve().parent;start=time.process_time()
def require(ok,msg):
    if not ok:raise RuntimeError(msg)
def mul(rows,w):return sum(((row&w).bit_count()&1)<<i for i,row in enumerate(rows))
def fixed_points(rows,b,steps):
    good=[]
    for x in range(1<<len(rows)):
        y=x
        for _ in range(steps):y=mul(rows,y)^b
        if y==x:good.append(x)
    return good
affine_controls=0
for s in range(1,4):
    R=1<<s.bit_length()
    for mask in range(1<<(s*s)):
        rows=[(mask>>(i*s))&((1<<s)-1) for i in range(s)]
        for b in range(1<<s):
            require(fixed_points(rows,b,R),f'Affine lemma failure s{s} mask{mask} b{b}')
            affine_controls+=1
# Strictness control: a four-dimensional unipotent affine map has no G^4 fixed point.
strict_rows=[(1<<i)|((1<<(i+1)) if i<3 else 0) for i in range(4)]
require(not fixed_points(strict_rows,8,4),'R=s false extension unexpectedly passes')
require(fixed_points(strict_rows,8,8),'R>s positive affine control')
def multiplicity(poly):
    # Independently translate N(z) to N(1+w), using Lucas parity of binomial coefficients.
    exponents=[i for i in range(poly.bit_length()) if poly&(1<<i)]
    for j in range(poly.bit_length()):
        if sum((i&j)==j for i in exponents)%2:return j
    raise RuntimeError('Zero neighbor polynomial')
def eval_at(word,index,case):
    n=len(word);value=case.get('constant',0)
    linear=case['linear']
    while linear:
        bit=linear&-linear;value^=int(word[(index+bit.bit_length()-1)%n]);linear^=bit
    for i,j in case['edges']:value^=int(word[(index+i)%n])*int(word[(index+j)%n])
    return value
path=Path(sys.argv[1]) if len(sys.argv)>1 else here/'GENERAL_CERTIFICATES.jsonl'
records=0;max_k=0;max_common=0;direct_sites=0;small_direction_failure=False
with path.open(encoding='utf8') as f:
    for line in f:
        case=json.loads(line);k=case['k'];x=case['x'];y=case['y'];edges=[tuple(e) for e in case['edges']]
        require(k>=2 and edges and len(edges)==len(set(edges)) and all(0<=i<j<k for i,j in edges),'Degree/domain')
        require(0<=case['linear']<(1<<k) and case.get('constant',0) in (0,1),'Affine coefficient domain')
        u=min(i for i,j in edges);v=max(j for i,j in edges);s=v-u
        poly=sum(1<<(i-u) for i,j in edges if j==v);r=multiplicity(poly)
        p=1<<r.bit_length();R=1<<s.bit_length();P=1<<(k-1).bit_length();n=max(P,p*R)
        require((u,v,s,poly,r,p,R,P,n)==tuple(case[t] for t in ['u','v','s','neighbor_polynomial','multiplicity','p','R','P','collision_ring']),'Metadata mismatch')
        require(len(x)==len(y)==n and set(x+y)<={'0','1'} and x!=y,'Invalid collision words')
        require(k<=n<=P*P and n&(n-1)==0 and case['common_ring']==P*P and P*P%n==0,'Common/padded ring bound')
        direction=[int(a)^int(b) for a,b in zip(x,y)]
        require(any(direction) and all(direction[t]==direction[t%p] for t in range(n)),'Direction erased or phase mismatch')
        require(all(sum(direction[(t+i)%n] for i,j in edges if j==v)%2==1 for t in range(p)),'Leading coefficient')
        for t in range(n):require(eval_at(x,t,case)==eval_at(y,t,case),f'Collision failure {case["name"]} site{t}')
        # Independently walk the COMMON P^2 ring, evaluating its repeated words without allocating it.
        for t in range(P*P):require(eval_at(x,t,case)==eval_at(y,t,case),f'Common-ring failure {case["name"]}')
        direct_sites+=n+P*P
        if 'original_min_offset' in case:
            shift=case['original_min_offset']
            # Original negative/gapped offsets translate the output index; verify this directly.
            original_q=[(i+shift,j+shift) for i,j in edges]
            original_l=[i+shift for i in range(k) if case['linear']&(1<<i)]
            for t in range(n):
                def original(word):return case.get('constant',0)^ (sum(int(word[(t+i)%n]) for i in original_l)%2) ^ (sum(int(word[(t+i)%n])*int(word[(t+j)%n]) for i,j in original_q)%2)
                require(original(x)==original(y)==eval_at(x,t+shift,case),'Offset normalization')
        if r==8:
            # N=1+z^8 is zero as an operator on period8, so an unchanged eight-period direction cannot work.
            require(poly==257 and all(sum(((a>>((i+j)%8))&1) for j in [0,8])%2==0 for a in range(256) for i in range(8)),'Fixed-eight insufficiency control')
            small_direction_failure=True
        records+=1;max_k=max(max_k,k);max_common=max(max_common,P*P)
require(records==49 and small_direction_failure,'Expected small-control coverage')
# Degree-one counterexamples protect the exact-degree hypothesis; no search for worst-case CA.
for n in [1,2,4,8]:
    images=[]
    for w in range(1<<n):
        images.append(sum((((w>>i)&1)^((w>>((i+1)%n))&1)^((w>>((i+2)%n))&1))<<i for i in range(n)))
    require(len(set(images))==1<<n,'Rule150 should be bijective on powers of two')
result={'status':'PASS','collision_cases':records,'max_displayed_k':max_k,'max_common_ring_replayed':max_common,
 'direct_output_site_comparisons':direct_sites,'tiny_affine_maps_checked':affine_controls,
 'strict_R_greater_than_dimension_negative_control':True,'fixed_eight_direction_failure_at_r8':True,
 'rule150_linear_negative_control':True,'certificate_sha256':hashlib.sha256(path.read_bytes()).hexdigest(),
 'cpu_seconds':time.process_time()-start,'scope':'Small exact corroboration of the proof, not enumeration of all rules.'}
(here/'GENERAL_VERIFICATION.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
print(json.dumps(result))
