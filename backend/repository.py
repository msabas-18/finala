"""Puertos pequeños y adaptador SQLite; el formato persistido no sale del adaptador."""
from abc import ABC,abstractmethod
from dataclasses import asdict
from contextlib import contextmanager
import json,sqlite3
from .domain import *

def dto(e):
    g=e.obtener_guia()
    return {"id":e.id,"nombre":e.nombre,"grupoId":e.grupoId,"dificultad":e.dificultad.value,
            "participaciones":[asdict(p) for p in e.participaciones],
            "guia":{"posturaInicial":g.posturaInicial,"fuente":g.fuente,"fechaRevision":g.fechaRevision,
                    "pasos":[{"orden":p.orden,"instruccion":p.instruccion,"respiracion":p.respiracion,
                              **({"recursoUrl":p.recurso.obtener_url(),"textoAlternativo":p.recurso.textoAlternativo} if p.recurso else {})} for p in g.obtener_pasos_ordenados()]},
            "alertas":[asdict(a) for a in e.obtener_alertas()]}

class ConsultaRepositorio(ABC):
    @abstractmethod
    def grupos(self): ...
    @abstractmethod
    def ejercicios(self): ...

class EscrituraRepositorio(ABC):
    @abstractmethod
    def guardar(self,e): ...
    @abstractmethod
    def eliminar(self,id): ...

class RepositorioSQLite(ConsultaRepositorio,EscrituraRepositorio):
    def __init__(self,ruta):
        self.ruta=str(ruta)
        with self.conexion() as c:
            c.executescript("""CREATE TABLE IF NOT EXISTS grupos(id INTEGER PRIMARY KEY,nombre TEXT NOT NULL,zona TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS musculos(id INTEGER PRIMARY KEY,grupo INTEGER NOT NULL REFERENCES grupos(id),comun TEXT NOT NULL,anatomico TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS ejercicios(id INTEGER PRIMARY KEY AUTOINCREMENT,grupo INTEGER NOT NULL REFERENCES grupos(id),ficha TEXT NOT NULL);
            CREATE TABLE IF NOT EXISTS configuracion(clave TEXT PRIMARY KEY,valor TEXT NOT NULL);""")
    @contextmanager
    def conexion(self):
        c=sqlite3.connect(self.ruta,timeout=5)
        try:
            c.execute("PRAGMA foreign_keys=ON")
            with c: yield c
        except sqlite3.Error as exc: raise ErrorPersistencia("No se pudo acceder al catálogo.") from exc
        finally: c.close()
    def grupos(self):
        with self.conexion() as c:
            return [GrupoMuscular(i,n,z,tuple(Musculo(*m) for m in c.execute("SELECT id,comun,anatomico FROM musculos WHERE grupo=? ORDER BY id",(i,)))) for i,n,z in c.execute("SELECT id,nombre,zona FROM grupos ORDER BY id")]
    def mapa(self): return {g.id:[m.id for m in g.musculos] for g in self.grupos()}
    def ejercicios(self):
        grupos=self.mapa()
        with self.conexion() as c:
            return [FabricaEjercicio.crear(json.loads(f),grupos,i) for i,f in c.execute("SELECT id,ficha FROM ejercicios ORDER BY id")]
    def guardar(self,e):
        datos=json.dumps(dto(e),ensure_ascii=False)
        with self.conexion() as c:
            if e.id:
                if not c.execute("UPDATE ejercicios SET grupo=?,ficha=? WHERE id=?",(e.grupoId,datos,e.id)).rowcount: raise NoEncontrado("Ficha inexistente.")
                return e.id
            return c.execute("INSERT INTO ejercicios(grupo,ficha) VALUES(?,?)",(e.grupoId,datos)).lastrowid
    def eliminar(self,id):
        with self.conexion() as c:
            if not c.execute("DELETE FROM ejercicios WHERE id=?",(id,)).rowcount: raise NoEncontrado("Ficha inexistente.")
