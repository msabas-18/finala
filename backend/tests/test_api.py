import base64,json,tempfile,threading,unittest
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from http.server import ThreadingHTTPServer
from backend.server import Aplicacion,handler
from backend.tests.test_domain import ficha

class ApiTest(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();p=Path(self.tmp.name)
        self.app=Aplicacion(p/"catalogo.db",p/"media","gestor","clave-prueba-123")
        self.server=ThreadingHTTPServer(("127.0.0.1",0),handler(self.app))
        self.thread=threading.Thread(target=self.server.serve_forever,daemon=True);self.thread.start()
        self.base=f"http://127.0.0.1:{self.server.server_port}"
        self.token=""
    def tearDown(self):
        self.server.shutdown();self.server.server_close();self.thread.join();self.tmp.cleanup()
    def req(self,ruta,method="GET",datos=None):
        h={"Content-Type":"application/json"}
        if self.token:h["Authorization"]="Bearer "+self.token
        req=Request(self.base+ruta,data=json.dumps(datos).encode() if datos is not None else None,headers=h,method=method)
        try: r=urlopen(req)
        except HTTPError as e:r=e
        with r: 
            data=r.read()
            return r.status,json.loads(data) if data and "json" in r.headers.get("Content-Type","") else data
    def login(self):
        status,d=self.req("/api/admin/login","POST",{"usuario":"gestor","contrasena":"clave-prueba-123"})
        self.assertEqual(status,200);self.token=d["token"]
    def test_publico_y_catalogo(self):
        status,g=self.req("/api/grupos");self.assertEqual(status,200);self.assertEqual(len(g),3)
        self.assertGreater(len(self.req("/api/grupos/3/ejercicios")[1]),0)
        self.assertEqual(self.req("/api/grupos/999/ejercicios")[0],404)
        self.assertEqual(self.req("/api/admin/ejercicios")[0],401)
    def test_crud_persistencia(self):
        self.login();d=ficha()
        status,s=self.req("/api/admin/ejercicios","POST",d);self.assertEqual(status,201);i=s["id"]
        self.assertTrue(any(e["id"]==i for e in self.req("/api/grupos/1/ejercicios")[1]))
        d["nombre"]="Actualizado"
        self.assertEqual(self.req(f"/api/admin/ejercicios/{i}","PUT",d)[0],200)
        self.assertEqual(next(e.nombre for e in self.app.repo.ejercicios() if e.id==i),"Actualizado")
        self.assertEqual(self.req(f"/api/admin/ejercicios/{i}","DELETE")[0],204)
        self.assertEqual(self.req(f"/api/admin/ejercicios/{i}","DELETE")[0],404)
    def test_validacion_y_sesion(self):
        self.assertEqual(self.req("/api/admin/login","POST",{"usuario":"gestor","contrasena":"errada"})[0],401)
        self.login();d=ficha();d["nombre"]=""
        self.assertEqual(self.req("/api/admin/ejercicios","POST",d)[0],400)
        self.assertEqual(self.req("/api/admin/logout","POST")[0],204)
        self.assertEqual(self.req("/api/admin/ejercicios")[0],401)
    def test_media(self):
        self.login()
        png="iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+XzS0AAAAASUVORK5CYII="
        status,d=self.req("/api/admin/media","POST",{"extension":"png","base64":png})
        self.assertEqual(status,201)
        self.assertEqual(self.req(d["url"])[1],base64.b64decode(png))
        f=ficha();f["guia"]["pasos"][0].update(recursoUrl=d["url"],textoAlternativo="Punto")
        self.assertEqual(self.req("/api/admin/ejercicios","POST",f)[0],201)
        self.assertEqual(self.req("/api/admin/media","POST",{"extension":"jpg","base64":png})[0],400)
        self.assertEqual(self.req("/media/../catalogo.db")[0],404)
