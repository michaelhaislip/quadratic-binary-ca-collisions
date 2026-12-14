# Results and evidence

The paper LaTeX is authoritative. Stable IDs are release-scoped identifiers, not registered persistent identifiers.

## CA-MAIN — Theorem 1

Assumptions: Uniform synchronous one-step single-track binary CA on Z; finite displayed interval of length k>=2; Boolean ANF has exact degree2; P=least2-power>=k.

Statement: There exist distinct configurations of period dividing P^2 with identical global images; all rings of length divisible by P^2 are noninjective; full-shift map is noninjective; k<=P^2<4k^2.

Evidence: conventional proof. Dependencies: CA-DIRECTION, CA-AFFINE.

## CA-DIRECTION — Section 3

Assumptions: Highest quadratic index v; nonzero N(z)=sum_(j<v)q_jv z^j; multiplicity r<P in F2[z] before period reduction.

Statement: In F2[z]/((z+1)^P), the correlation operator has an inverse image of the all-ones word; this nonzero periodic direction makes the leading recurrence coefficient1.

Evidence: conventional proof. Dependencies: none beyond stated standard definitions.

## CA-AFFINE — Lemma 2

Assumptions: G(w)=Bw+b on F2^m; B may be singular; T power of2 strictly greater than m.

Statement: G^T has a fixed point, since images of C^(T-1) and C^T coincide for C=B+I. This is a classical consequence, not a claimed novel lemma.

Evidence: conventional proof. Dependencies: none beyond stated standard definitions.

## CA-REFINED — Proposition 3

Assumptions: All exact-degree, uniform one-dimensional single-track synchronous binary model assumptions of CA-MAIN; u,v extreme quadratic-support indices; s=v-u; r=multiplicity at z+1 of normalized leading polynomial before reduction; p=least2-power>r; T=least2-power>s; P=least2-power>=k.

Statement: Collision has period dividing pT. n=max(P,pT)>=k is an allowed collision ring, with n dividing P^2.

Evidence: conventional proof. Dependencies: CA-DIRECTION, CA-AFFINE.

## CA-CERTS — Section 6

Assumptions: Frozen49 targeted constructions and declared finite controls; independent verifier imports no constructor.

Statement: Direct images, multiplicities, affine small dimensions, strict-inequality control, linear rule150 control and deliberate invalid-certificate rejection agree with expected data.

Evidence: exact computation. Dependencies: CA-REFINED.

