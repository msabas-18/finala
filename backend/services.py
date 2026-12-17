"""Servicios de aplicación: fachada, puertos y estrategias de multimedia."""
from abc import ABC,abstractmethod
from pathlib import Path
from dataclasses import asdict
import base64,binascii,secrets,hashlib,hmac,time,threading
from .domain import *
from .repository import ConsultaRepositorio,EscrituraRepositorio,dto

class CatalogoFacade:
    def __init__(self,repo:ConsultaRepositorio): self.repo=repo
    def grupos(self): return [asdict(g) for g in self.repo.grupos()]
    def todos(self): return [dto(e) for e in self.repo.ejercicios()]
    def por_grupo(self,id):
        grupo=next((g for g in self.repo.grupos() if g.id==id),None)
        if grupo is None: raise NoEncontrado("Grupo inexistente.")
        ids={m.id for m in grupo.musculos}
        return [dto(e) for e in self.repo.ejercicios() if any(p.musculoId in ids for p in e.participaciones)]

class ValidadorImagen(ABC):
    @abstractmethod
    def aceptar(self,datos): ...
class ValidadorPNG(ValidadorImagen):
    def aceptar(self,datos): return datos.startswith(b"\x89PNG\r\n\x1a\n") and len(datos)>32 and datos.endswith(b"IEND\xaeB\x60\x82")
class ValidadorJPEG(ValidadorImagen):
    def aceptar(self,datos): return datos.startswith(b"\xff\xd8\xff") and datos.endswith(b"\xff\xd9") and len(datos)>32

class Multimedia:
    def __init__(self,carpeta):
        self.carpeta=Path(carpeta); self.carpeta.mkdir(parents=True,exist_ok=True)
        self.validadores={"png":ValidadorPNG(),"jpg":ValidadorJPEG()}
    def guardar(self,extension,codificado):
        if extension not in self.validadores or not isinstance(codificado,str): raise ErrorDominio("Solo PNG o JPG.")
        try: datos=base64.b64decode(codificado,validate=True)
        except (ValueError,binascii.Error) as exc: raise ErrorDominio("Archivo inválido.") from exc
        if len(datos)>2_000_000 or not self.validadores[extension].aceptar(datos): raise ErrorDominio("Imagen inválida o mayor a 2 MB.")
        nombre=secrets.token_hex(16)+"."+extension
        (self.carpeta/nombre).write_bytes(datos)
        return "/media/"+nombre
    def existe(self,url):
        return url.startswith("/media/") and (self.carpeta/url[7:]).is_file()

class GestionContenido:
    def __init__(self,consulta:ConsultaRepositorio,escritura:EscrituraRepositorio,media:Multimedia):
        self.consulta,self.escritura,self.media=consulta,escritura,media
    def guardar(self,datos,id=0):
        grupos={g.id:[m.id for m in g.musculos] for g in self.consulta.grupos()}
        e=FabricaEjercicio.crear(datos,grupos,id)
        for p in e.obtener_guia().pasos:
            if p.recurso and not self.media.existe(p.recurso.ruta): raise ErrorDominio("El recurso indicado no existe.")
        return self.escritura.guardar(e)
    def eliminar(self,id): self.escritura.eliminar(id)

class SeguridadAdmin:
    def __init__(self,repo,usuario,clave):
        self.usuario=usuario; self.tokens={};self.lock=threading.Lock()
        with repo.conexion() as c:
            fila=c.execute("SELECT valor FROM configuracion WHERE clave='credencial'").fetchone()
            if not fila:
                salt=secrets.token_hex(16)
                digest=self.derivar(clave,salt)
                c.execute("INSERT INTO configuracion VALUES('credencial',?)",(salt+":"+digest,))
                fila=(salt+":"+digest,)
        self.salt,self.digest=fila[0].split(":")
    @staticmethod
    def derivar(clave,salt): return hashlib.pbkdf2_hmac("sha256",clave.encode(),bytes.fromhex(salt),200000).hex()
    def entrar(self,usuario,clave):
        if not isinstance(usuario,str) or not isinstance(clave,str) or len(clave)>256: raise NoAutorizado("Credenciales inválidas.")
        if not (hmac.compare_digest(usuario.encode(),self.usuario.encode()) and hmac.compare_digest(self.derivar(clave,self.salt),self.digest)): raise NoAutorizado("Credenciales inválidas.")
        with self.lock:
            ahora=time.monotonic(); self.tokens={k:v for k,v in self.tokens.items() if v>ahora}
            t=secrets.token_urlsafe(32);self.tokens[t]=ahora+3600
        return t
    def validar(self,token):
        with self.lock:
            if not token or self.tokens.get(token,0)<=time.monotonic(): raise NoAutorizado("Inicia sesión como gestor.")
    def salir(self,token):
        with self.lock: self.tokens.pop(token,None)

class ComandoContenido(ABC):
    @abstractmethod
    def ejecutar(self): ...
class GuardarFicha(ComandoContenido):
    def __init__(self,gestion,datos,id=0): self.gestion,self.datos,self.id=gestion,datos,id
    def ejecutar(self): return self.gestion.guardar(self.datos,self.id)
class EliminarFicha(ComandoContenido):
    def __init__(self,gestion,id): self.gestion,self.id=gestion,id
    def ejecutar(self): return self.gestion.eliminar(self.id)
