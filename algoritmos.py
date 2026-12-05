"""Estructuras e índices en memoria del catálogo. Python 3.10 o posterior."""
from bisect import bisect_left, bisect_right
from dataclasses import dataclass
import unicodedata


def clave(texto):
    texto = unicodedata.normalize('NFKD', texto.casefold().replace('&', ' and '))
    texto = ''.join(c for c in texto if not unicodedata.combining(c) and c not in "'’‘")
    return ' '.join(''.join(c if c.isalnum() else ' ' for c in texto).split())


def quicksort(elementos, llave):
    """Quicksort iterativo. Ordena una copia y procesa primero la partición menor."""
    datos = list(elementos)
    pendientes = [(0, len(datos) - 1)]
    while pendientes:
        izq, der = pendientes.pop()
        while izq < der:
            i, j = izq, der
            pivote = llave(datos[(izq + der) // 2])
            while i <= j:
                while llave(datos[i]) < pivote:
                    i += 1
                while llave(datos[j]) > pivote:
                    j -= 1
                if i <= j:
                    datos[i], datos[j] = datos[j], datos[i]
                    i += 1
                    j -= 1
            if j - izq < der - i:
                if i < der:
                    pendientes.append((i, der))
                der = j
            else:
                if izq < j:
                    pendientes.append((izq, j))
                izq = i
    return datos


@dataclass
class Eslabon:
    pista: int
    siguiente: 'Eslabon | None' = None


class ListaEnlazada:
    def __init__(self, pistas=()):
        self.cabeza = self.cola = None
        for pista in pistas:
            self.agregar(pista)

    def agregar(self, pista):
        nuevo = Eslabon(pista)
        if self.cola is None:
            self.cabeza = nuevo
        else:
            self.cola.siguiente = nuevo
        self.cola = nuevo

    def __iter__(self):
        nodo = self.cabeza
        while nodo is not None:
            yield nodo.pista
            nodo = nodo.siguiente


@dataclass
class NodoArtista:
    nombre: str
    pistas: list
    izquierdo: 'NodoArtista | None' = None
    derecho: 'NodoArtista | None' = None


def construir_arbol(pares, inicio, fin):
    """Intervalo semiabierto. Elegir la mediana mantiene altura logarítmica."""
    if inicio >= fin:
        return None
    medio = (inicio + fin) // 2
    nombre, pistas = pares[medio]
    return NodoArtista(nombre, pistas, construir_arbol(pares, inicio, medio),
                      construir_arbol(pares, medio + 1, fin))


def buscar_artista(nodo, nombre):
    visitas = 0
    while nodo is not None:
        visitas += 1
        if nombre == nodo.nombre:
            return nodo.pistas, visitas
        nodo = nodo.izquierdo if nombre < nodo.nombre else nodo.derecho
    return [], visitas


def recorrer_artistas(nodo):
    if nodo is not None:
        yield from recorrer_artistas(nodo.izquierdo)
        yield nodo.pistas[0]['artista']
        yield from recorrer_artistas(nodo.derecho)


class Indice:
    def __init__(self, pistas):
        self.pistas = list(pistas)
        self.por_id = {p['id']: p for p in self.pistas}
        self.ordenadas = quicksort(self.pistas, lambda p: (p['k_titulo'], p['id']))
        self.claves = [p['k_titulo'] for p in self.ordenadas]
        por_artista = {}
        for p in self.ordenadas:
            por_artista.setdefault(p['k_artista'], []).append(p)
        artistas = quicksort(por_artista.items(), lambda par: par[0])
        self.raiz = construir_arbol(artistas, 0, len(artistas))

    def exacta(self, titulo):
        q = clave(titulo)
        return self.ordenadas[bisect_left(self.claves, q):bisect_right(self.claves, q)]

    def candidatas(self, prefijo, artista):
        """Compara tamaños antes de copiar. Las claves solo contienen letras, cifras y espacios."""
        inicio, fin = 0, len(self.claves)
        if prefijo:
            inicio = bisect_left(self.claves, prefijo)
            fin = bisect_right(self.claves, prefijo + chr(0x10ffff))
        visitas = 0
        if artista:
            grupo, visitas = buscar_artista(self.raiz, artista)
            if len(grupo) <= fin - inicio:
                return grupo, visitas
        return self.ordenadas[inicio:fin], visitas

    def avanzada(self, prefijo='', artista='', semanas=0, puesto=0):
        prefijo, artista = clave(prefijo), clave(artista)
        grupo, visitas = self.candidatas(prefijo, artista)
        halladas = []
        for p in grupo:
            if artista and p['k_artista'] != artista:
                continue
            if not p['k_titulo'].startswith(prefijo):
                continue
            if semanas and (p['racha'] is None or p['racha'] < semanas):
                continue
            if puesto and (p['posicion'] is None or p['posicion'] > puesto):
                continue
            halladas.append(p)
        return halladas, len(grupo), visitas
