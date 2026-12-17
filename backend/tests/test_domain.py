import unittest
from backend.domain import FabricaEjercicio, ErrorDominio

GRUPOS={1:[1,2], 2:[3]}
def ficha():
    return {"nombre":"Movimiento de ejemplo","grupoId":1,"dificultad":"PRINCIPIANTE",
            "participaciones":[{"musculoId":1,"rol":"PRINCIPAL","observacion":""}],
            "guia":{"posturaInicial":"Posición inicial","fuente":"Referencia","fechaRevision":"2026-12-16",
                    "pasos":[{"orden":2,"instruccion":"Segundo","respiracion":"Natural"},{"orden":1,"instruccion":"Primero","respiracion":"Natural"}]},
            "alertas":[{"errorComun":"Ejemplo","riesgo":"Molestia","correccion":"Detenerse","fuente":"Referencia"}]}

class DominioTest(unittest.TestCase):
    def test_orden_de_pasos(self):
        e=FabricaEjercicio.crear(ficha(),GRUPOS)
        self.assertEqual([p.orden for p in e.obtener_guia().obtener_pasos_ordenados()],[1,2])
    def test_sin_guia(self):
        d=ficha(); d["guia"]["pasos"]=[]
        with self.assertRaises(ErrorDominio): FabricaEjercicio.crear(d,GRUPOS)
    def test_orden_duplicado(self):
        d=ficha(); d["guia"]["pasos"][0]["orden"]=1
        with self.assertRaises(ErrorDominio): FabricaEjercicio.crear(d,GRUPOS)
    def test_grupo_invalido(self):
        d=ficha(); d["grupoId"]=99
        with self.assertRaises(ErrorDominio): FabricaEjercicio.crear(d,GRUPOS)
