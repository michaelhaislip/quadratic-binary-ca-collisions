"""Exact finite linear algebra constructor; polynomial-bound proposal controls, not a rule census."""
import itertools,json,random,time
from pathlib import Path
here=Path(__file__).resolve().parent
def require(ok,msg):
    if not ok:raise RuntimeError(msg)
def pow2_atleast(n):return 1<<(n-1).bit_length()
def val_one(poly):
    r=0
    while poly.bit_count()%2==0:
        require(poly!=0,'Multiplicity of zero polynomial is not finite')
        # Exact division by z+1, using high-to-low polynomial long division.
        rem=poly;quot=0
        while rem.bit_length()>1:
            t=rem.bit_length()-2;quot^=1<<t;rem^=3<<t
        require(rem==0,'Polynomial division remainder');poly=quot;r+=1
    return r
def solve(rows,rhs,dim):
    basis={}
    for i,row in enumerate(rows):
        value=(rhs>>i)&1
        while row:
            p=row.bit_length()-1
            if p not in basis:basis[p]=(row,value);break
            mask,b=basis[p];row^=mask;value^=b
        if not row and value:return None
    out=0
    for p in sorted(basis):
        row,value=basis[p]
        if value^((row&out).bit_count()%2):out|=1<<p
    require(all(((row&out).bit_count()%2)==((rhs>>i)&1) for i,row in enumerate(rows)),'Solver failed')
    return out
def apply(rows,w):return sum(((r&w).bit_count()%2)<<i for i,r in enumerate(rows))
def compose(a,b):
    out=[]
    for row in a:
        z=0
        while row:
            bit=row&-row;z^=b[bit.bit_length()-1];row^=bit
        out.append(z)
    return out
def matrix_power(rows,n):
    out=[1<<i for i in range(len(rows))]
    while n:
        if n&1:out=compose(out,rows)
        rows=compose(rows,rows);n>>=1
    return out
def affine_fixed(rows,b,R):
    dim=len(rows);c=[row^(1<<i) for i,row in enumerate(rows)]
    cr=matrix_power(c,R);target=b
    for _ in range(R-1):target=apply(c,target)
    x=solve(cr,target,dim)
    require(x is not None,'Affine fixed-iterate lemma counterexample')
    y=x
    for _ in range(R):y=apply(rows,y)^b
    require(y==x,'Affine iterate does not fix selected point')
    return x
def construct(case):
    k=case['k'];edges=[tuple(e) for e in case['edges']];linear=case['linear'];c=case.get('constant',0)
    require(edges and all(0<=i<j<k for i,j in edges),'Exact quadratic edge domain')
    u=min(i for i,j in edges);v=max(j for i,j in edges);s=v-u
    neighbors=[i for i,j in edges if j==v];poly=sum(1<<(i-u) for i in neighbors)
    r=val_one(poly);p=pow2_atleast(r+1);R=pow2_atleast(s+1);P=pow2_atleast(k)
    rows=[]
    for t in range(p):
        row=0
        for i in neighbors:row^=1<<((t+i)%p)
        rows.append(row)
    direction=solve(rows,(1<<p)-1,p)
    require(direction is not None and direction!=0,'No nonzero prescribed direction')
    adj=[[] for _ in range(k)]
    for i,j in edges:adj[i].append(j);adj[j].append(i)
    forcing=[];coefficients=[]
    for t in range(p):
        a=[(direction>>((t-u+j)%p))&1 for j in range(k)]
        forcing.append(sum(a[j] for j in range(k) if linear&(1<<j))%2 ^ sum(a[i]*a[j] for i,j in edges)%2)
        require(sum(a[j] for j in adj[v])%2==1,'Last derivative coefficient')
        coefficients.append(sum((sum(a[j] for j in adj[i])%2)<<(i-u) for i in range(u,v)))
    def step(state,t):
        nextbit=forcing[t%p]^((coefficients[t%p]&state).bit_count()%2)
        return (state>>1)|(nextbit<<(s-1))
    def mono(state):
        for t in range(p):state=step(state,t)
        return state
    b=mono(0);cols=[mono(1<<j)^b for j in range(s)]
    matrix=[sum(((cols[j]>>i)&1)<<j for j in range(s)) for i in range(s)]
    initial=affine_fixed(matrix,b,R)
    state=initial;bits=[]
    for t in range(p*R):bits.append(state&1);state=step(state,t)
    require(state==initial,'Recurrence seam does not close')
    n=max(P,p*R);require(n>=k and P*P%n==0,'Allowed/common ring divisibility')
    x=[bits[i%len(bits)] for i in range(n)];a=[(direction>>(i%p))&1 for i in range(n)]
    y=[b^d for b,d in zip(x,a)]
    require(any(a),'Direction killed by repetition')
    return dict(case,u=u,v=v,s=s,neighbor_polynomial=poly,multiplicity=r,p=p,R=R,P=P,
                collision_ring=n,common_ring=P*P,x=''.join(map(str,x)),y=''.join(map(str,y)))
def cases():
    # Maximal multiplicities, including values beyond the old fixed-eight direction.
    for r in [0,1,2,3,4,6,7,8,9,15,16,17,31,32]:
        s=r+1;edges=[(i,s) for i in range(r+1) if i&r==i]
        yield {'name':f'multiplicity_{r}','k':s+1,'edges':edges,'linear':1,'constant':r%2}
    # Linear-only variables outside both ends of a very short quadratic interval.
    for k,u in [(9,3),(17,5),(65,31),(257,129)]:
        yield {'name':f'linear_tails_k{k}','k':k,'edges':[(u,u+1)],'linear':1|(1<<(k-1)),'constant':1}
    yield {'name':'surjective_quadratic_control','k':3,'edges':[(1,2)],'linear':1}
    yield {'name':'claude_pure_quadratic_hand_control','k':3,'edges':[(0,2),(1,2)],'linear':0}
    yield {'name':'max_multiplicity_with_both_linear_tails','k':6,'edges':[(1,4),(3,4)],'linear':1|(1<<5)}
    yield {'name':'translated_gapped_offsets','k':20,'edges':[(8,16),(16,19)],'linear':1|(1<<19),
           'original_min_offset':-11,'original_offsets':[-11,-3,5,8]}
    rng=random.Random(20261126)
    for i in range(24):
        k=2+i%23;edges=[e for e in itertools.combinations(range(k),2) if rng.randrange(5)==0]
        if not edges:edges=[(0,k-1)]
        yield {'name':f'random_{i}','k':k,'edges':edges,'linear':rng.getrandbits(k),'constant':rng.randrange(2)}
    for k in [33,40,65]:
        yield {'name':f'sparse_wide_{k}','k':k,'edges':[(0,k-1),(k//2,k-1)],'linear':1|(1<<(k-1))}
if __name__=='__main__':
    start=time.process_time();records=[]
    for case in cases():records.append(construct(case))
    with (here/'GENERAL_CERTIFICATES.jsonl').open('w',encoding='utf8') as f:
        for r in records:f.write(json.dumps(r)+'\n')
    result={'records':len(records),'max_k':max(r['k'] for r in records),
            'max_constructed_ring':max(r['collision_ring'] for r in records),'cpu_seconds':time.process_time()-start}
    (here/'GENERATION_RESULT.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf8')
    print(json.dumps(result))
