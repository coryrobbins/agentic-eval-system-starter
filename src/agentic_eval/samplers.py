
import numpy as np
def sobol_or_halton(n: int, d: int, scramble: bool = True):
    try:
        from scipy.stats.qmc import Sobol
        import numpy as np
        m = int(np.ceil(np.log2(n)))
        X = Sobol(d, scramble=scramble).random_base2(m=m)
        return X[:n]
    except Exception:
        return halton(n,d,scramble)
def _primes(k):
    ps=[]; n=2
    while len(ps)<k:
        for p in ps:
            if n%p==0: break
        else: ps.append(n)
        n+=1
    return ps
def halton(n,d,scramble=True):
    bases=_primes(d)
    rng=np.random.default_rng(12345 if not scramble else None)
    X=np.zeros((n,d))
    for j,b in enumerate(bases):
        X[:,j]=_vdc(n,b,rng if scramble else None)
    return X
def _vdc(n,base,rng=None):
    import numpy as np
    seq=np.zeros(n)
    for i in range(n):
        x,den=0.0,1.0; idx=i+1
        while idx>0:
            idx,rem=divmod(idx,base); den*=base; x+=rem/den
        seq[i]=x
    if rng is not None: seq=(seq+rng.uniform(0,1))%1.0
    return seq
