"""Modelo de dominio independiente de HTTP y SQLite."""
from dataclasses import dataclass
from datetime import date
from enum import Enum

class ErrorDominio(ValueError): pass
class NoEncontrado(ErrorDominio): pass
class NoAutorizado(ErrorDominio): pass
class ErrorPersistencia(RuntimeError): pass

def texto(valor, campo, maximo=2000):
    if not isinstance(valor,str) or not valor.strip() or len(valor)>maximo:
        raise ErrorDominio(f"{campo}: texto obligatorio (máximo {maximo} caracteres).")
    return valor.strip()

def entero(valor,campo):
    if type(valor) is not int or valor<1: raise ErrorDominio(f"{campo}: entero positivo requerido.")
    return valor

class NivelDificultad(str,Enum):
    PRINCIPIANTE="PRINCIPIANTE"
    INTERMEDIO="INTERMEDIO"
    AVANZADO="AVANZADO"

@dataclass(frozen=True)
class Musculo:
    id:int
    nombreComun:str
    nombreAnatomico:str
    def obtener_ejercicios(self, ejercicios):
        return tuple(e for e in ejercicios if any(p.musculoId==self.id for p in e.participaciones))

@dataclass(frozen=True)
class GrupoMuscular:
    id:int
    nombre:str
    zonaCorporal:str
    musculos:tuple[Musculo,...]

@dataclass(frozen=True)
class ParticipacionMuscular:
    musculoId:int
    rol:str
    observacion:str

@dataclass(frozen=True)
class RecursoMultimedia:
    ruta:str
    tipo:str
    textoAlternativo:str
    def obtener_url(self): return self.ruta

@dataclass(frozen=True)
class PasoGuia:
    orden:int
    instruccion:str
    respiracion:str
    recurso:RecursoMultimedia|None=None

@dataclass(frozen=True)
class GuiaTecnica:
    posturaInicial:str
    fuente:str
    fechaRevision:str
    pasos:tuple[PasoGuia,...]
    def obtener_pasos_ordenados(self): return tuple(sorted(self.pasos,key=lambda p:p.orden))

@dataclass(frozen=True)
class AlertaPostural:
    errorComun:str
    riesgo:str
    correccion:str
    fuente:str

@dataclass(frozen=True)
class Ejercicio:
    id:int
    nombre:str
    grupoId:int
    dificultad:NivelDificultad
    participaciones:tuple[ParticipacionMuscular,...]
    _guia:GuiaTecnica
    _alertas:tuple[AlertaPostural,...]
    def obtener_guia(self): return self._guia
    def obtener_alertas(self): return self._alertas

def validar_orden(pasos):
    if not pasos or sorted(p.orden for p in pasos)!=list(range(1,len(pasos)+1)):
        raise ErrorDominio("Los pasos deben tener órdenes únicos y consecutivos desde 1.")

class FabricaEjercicio:
    """Factory: crea un agregado completo y consistente desde un DTO."""
    @staticmethod
    def crear(datos, grupos, id=0):
        try:
            grupo=entero(datos["grupoId"],"Grupo")
            if grupo not in grupos: raise ErrorDominio("Grupo inexistente.")
            nombre=texto(datos["nombre"],"Nombre",120)
            dificultad=NivelDificultad(datos["dificultad"])
            g=datos["guia"]
            revision=date.fromisoformat(g["fechaRevision"]).isoformat()
            pasos=[]
            for p in g["pasos"]:
                recurso=None
                if p.get("recursoUrl"):
                    ruta=texto(p["recursoUrl"],"Recurso",300)
                    if not ruta.startswith("/media/") or "/" in ruta[7:] or ".." in ruta:
                        raise ErrorDominio("Selecciona un recurso alojado en MuscuGuía.")
                    recurso=RecursoMultimedia(ruta,ruta.rsplit(".",1)[-1],texto(p.get("textoAlternativo"),"Texto alternativo"))
                pasos.append(PasoGuia(entero(p["orden"],"Orden"),texto(p["instruccion"],"Instrucción"),texto(p["respiracion"],"Respiración"),recurso))
            validar_orden(pasos)
            guia=GuiaTecnica(texto(g["posturaInicial"],"Postura inicial"),texto(g["fuente"],"Fuente"),revision,tuple(pasos))
            participaciones=[]
            validos={m for ids in grupos.values() for m in ids}
            for p in datos.get("participaciones",[{"musculoId":grupos[grupo][0],"rol":"PRINCIPAL","observacion":""}]):
                mid=entero(p["musculoId"],"Músculo")
                if mid not in validos or p["rol"] not in ("PRINCIPAL","SECUNDARIO"): raise ErrorDominio("Participación inválida.")
                obs=p.get("observacion","")
                if not isinstance(obs,str) or len(obs)>1000: raise ErrorDominio("Observación inválida.")
                participaciones.append(ParticipacionMuscular(mid,p["rol"],obs))
            if len({p.musculoId for p in participaciones})!=len(participaciones) or not any(p.rol=="PRINCIPAL" and p.musculoId in grupos[grupo] for p in participaciones):
                raise ErrorDominio("Debe existir un músculo principal del grupo seleccionado, sin duplicados.")
            alertas=tuple(AlertaPostural(*(texto(a[k],k) for k in ("errorComun","riesgo","correccion","fuente"))) for a in datos.get("alertas",[]))
            return Ejercicio(id,nombre,grupo,dificultad,tuple(participaciones),guia,alertas)
        except ErrorDominio: raise
        except (KeyError,TypeError,ValueError,AttributeError) as exc:
            raise ErrorDominio("Ficha incompleta o con campos inválidos.") from exc
