"""Una sola verdad para el tiempo: que cuadro de la animacion se ve en cada instante de la pelicula. La usan el acabado y el sonido.
Con fundido, el plano entra 'hi' cuadros antes de su inicio y sale 'ho' despues; esos cuadros salen de frenar suavemente las puntas.
El resto del plano va uno a uno: lo que pasa en el cuadro c se ve exactamente en el cuadro c."""
def margenes(plan,pid):
    ids=[p['id'] for p in plan['planos']]; i=ids.index(pid); T=plan['trans']; return T.get(pid,0)//2,(T.get(ids[i+1],0)//2 if i+1<len(ids) else 0)
def _zona(h,n): return min(3*h,(n-1)//2-1)
def cuadro(j,n,hi,ho):
    """Cuadro de animacion (con decimales) que se ve en la posicion j del archivo del plano, j=0..n+hi+ho-1."""
    x=j-hi+1.0      # x=1..n es el plano sin fundidos
    if hi:
        m=_zona(hi,n); L=m+hi; p=2-L/m
        if x<1+m: v=(x-1+hi)/L; return 1+m*(p*v+(1-p)*v*v)
    if ho:
        m=_zona(ho,n); L=m+ho; p=2-L/m
        if x>n-m: v=(n+ho-x)/L; return n-m*(p*v+(1-p)*v*v)
    return x
def instante(plan,pid,c):
    """Segundo de la pelicula en que se ve el cuadro c del plano."""
    P=next(p for p in plan['planos'] if p['id']==pid); n=P['n']; hi,ho=margenes(plan,pid); N=n+hi+ho; a,b=0.0,N-1.0
    for _ in range(50):
        m=(a+b)/2
        if cuadro(m,n,hi,ho)<c: a=m
        else: b=m
    return (P['f0']-hi+b)/plan['fps']
