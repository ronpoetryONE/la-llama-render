"""Orden. La misma materia, ya tocada por la luz, encuentra su lugar en la espiral del girasol."""
from materia import *
AJUSTES=dict(muestras=20)
ORDENA=22   # cuadro en que se mueve la primera piedra
SONIDOS=[(ORDENA,'v2_marmol_roce',.10,'largo')]
def construir(s,n): construir_materia(s,n,154,ORDENA+154)
