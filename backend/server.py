"""API REST y entrega de la compilación React en el mismo origen."""
from http.server import BaseHTTPRequestHandler,ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit
import os,json,mimetypes,re,argparse,logging
from .repository import RepositorioSQLite
from .services import *
from .seed import iniciar

ROOT=Path(__file__).resolve().parents[1]

class Aplicacion:
    def __init__(self,ruta,media,usuario,clave,dist=None):
        self.repo=RepositorioSQLite(ruta); iniciar(self.repo)
        self.catalogo=CatalogoFacade(self.repo)
        self.media=Multimedia(media);self.gestion=GestionContenido(self.repo,self.repo,self.media)
        self.seguridad=SeguridadAdmin(self.repo,usuario,clave)
        self.dist=Path(dist or ROOT/"frontend"/"dist").resolve()

def handler(app):
    class Handler(BaseHTTPRequestHandler):
        def responder(self,status,datos=None,tipo="application/json"):
            raw=b"" if datos is None else (datos if isinstance(datos,bytes) else json.dumps(datos,ensure_ascii=False).encode())
            self.send_response(status);self.send_header("Content-Type",tipo);self.send_header("Content-Length",str(len(raw)))
            self.send_header("X-Content-Type-Options","nosniff")
            self.send_header("Cache-Control","no-store")
            self.end_headers()
            if raw: self.wfile.write(raw)
        def datos(self):
            try:
                n=int(self.headers.get("Content-Length","0"))
                if not 0<n<=3_000_000: raise ErrorDominio("Tamaño de solicitud inválido.")
                d=json.loads(self.rfile.read(n))
                if not isinstance(d,dict): raise ErrorDominio("Se requiere un objeto JSON.")
                return d
            except (ValueError,UnicodeError) as exc: raise ErrorDominio("JSON inválido.") from exc
        def token(self):
            h=self.headers.get("Authorization","")
            return h[7:] if h.startswith("Bearer ") else ""
        def manejar(self):
            try: self.ruta()
            except NoAutorizado as e: self.responder(401,{"error":str(e)})
            except NoEncontrado as e: self.responder(404,{"error":str(e)})
            except ErrorDominio as e: self.responder(400,{"error":str(e)})
            except (ErrorPersistencia,OSError) as e:
                logging.exception("Error de infraestructura");self.responder(503,{"error":"Servicio temporalmente no disponible."})
            except Exception:
                logging.exception("Error inesperado");self.responder(500,{"error":"Error interno."})
        def ruta(self):
            p=urlsplit(self.path).path; metodo=self.command
            if p=="/api/grupos" and metodo=="GET": return self.responder(200,app.catalogo.grupos())
            m=re.fullmatch(r"/api/grupos/(\d+)/ejercicios",p)
            if m and metodo=="GET": return self.responder(200,app.catalogo.por_grupo(int(m[1])))
            if p=="/api/admin/login" and metodo=="POST":
                d=self.datos();return self.responder(200,{"token":app.seguridad.entrar(d.get("usuario"),d.get("contrasena"))})
            if p.startswith("/api/admin/"):
                app.seguridad.validar(self.token())
                if p=="/api/admin/logout" and metodo=="POST":
                    app.seguridad.salir(self.token());return self.responder(204)
                if p=="/api/admin/ejercicios":
                    if metodo=="GET": return self.responder(200,app.catalogo.todos())
                    if metodo=="POST": return self.responder(201,{"id":GuardarFicha(app.gestion,self.datos()).ejecutar()})
                m=re.fullmatch(r"/api/admin/ejercicios/(\d+)",p)
                if m:
                    id=int(m[1])
                    if id<1: raise NoEncontrado("Ficha inexistente.")
                    if metodo=="PUT": return self.responder(200,{"id":GuardarFicha(app.gestion,self.datos(),id).ejecutar()})
                    if metodo=="DELETE": EliminarFicha(app.gestion,id).ejecutar();return self.responder(204)
                if p=="/api/admin/media" and metodo=="POST":
                    d=self.datos();return self.responder(201,{"url":app.media.guardar(d.get("extension"),d.get("base64"))})
            if p.startswith("/api/"): raise NoEncontrado("Ruta inexistente.")
            if metodo!="GET": raise NoEncontrado("Ruta inexistente.")
            if p.startswith("/media/"):
                if not re.fullmatch(r"/media/[a-f0-9]{32}\.(png|jpg)",p): raise NoEncontrado("Recurso inexistente.")
                f=app.media.carpeta/p[7:]
                if not f.is_file(): raise NoEncontrado("Recurso inexistente.")
                return self.responder(200,f.read_bytes(),mimetypes.guess_type(f)[0])
            f=(app.dist/("index.html" if p in ("/","/admin") else p.lstrip("/"))).resolve()
            if not f.is_relative_to(app.dist) or not f.is_file(): raise NoEncontrado("Interfaz no compilada o ruta inexistente. Ejecuta npm run build en frontend.")
            return self.responder(200,f.read_bytes(),mimetypes.guess_type(f)[0] or "application/octet-stream")
        do_GET=do_POST=do_PUT=do_DELETE=manejar
    return Handler

def main():
    parser=argparse.ArgumentParser(description="MuscuGuía Web")
    parser.add_argument("--port",type=int,default=8080)
    parser.add_argument("--data",type=Path,default=ROOT/"data")
    args=parser.parse_args();args.data.mkdir(parents=True,exist_ok=True)
    clave=os.getenv("MUSCUGUIA_ADMIN_PASSWORD")
    if not clave or len(clave)<8: parser.error("Define MUSCUGUIA_ADMIN_PASSWORD (mínimo 8 caracteres).")
    app=Aplicacion(args.data/"catalogo.db",args.data/"media",os.getenv("MUSCUGUIA_ADMIN_USER","gestor"),clave)
    print(f"MuscuGuía: http://localhost:{args.port}",flush=True)
    ThreadingHTTPServer(("127.0.0.1",args.port),handler(app)).serve_forever()
if __name__=="__main__": main()
