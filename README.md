# MuscuGuía Web
**Universidad Nacional de Colombia · Facultad de Minas · Programación Orientada a Objetos**  
Juan Manuel Guzmán · Maickel Sabas Giraldo · Santiago Herrera Álvarez

## Ejecutar en Windows (VS Code)
1. Extrae el ZIP y abre la carpeta MuscuGuiaWeb, no el ZIP.
2. Instala Python 3.11 o superior. Node.js 22 LTS solo es necesario para modificar/compilar React.
3. En la terminal PowerShell de VS Code, en la raíz del proyecto:
   ```powershell
   $env:MUSCUGUIA_ADMIN_PASSWORD = "MiClaveLocal2026!"
   python -m backend.server
   ```
4. Abre http://localhost:8080. El catálogo no pide cuenta. Para el panel: usuario **gestor**, contraseña que acabas de definir. El ZIP incluye una compilación de React lista para ejecutar, además del código fuente.
5. Para recompilar tras editar el frontend:
   ```powershell
   cd frontend
   npm ci
   npm run build
   cd ..
   ```
   Reinicia el servidor si modificaste Python.

En Linux/macOS: `MUSCUGUIA_ADMIN_PASSWORD='MiClaveLocal2026!' python3 -m backend.server`. Para desarrollo React: en otra terminal, `cd frontend && npm run dev`; Vite reenvía /api y /media a 8080.

La contraseña de ejemplo es únicamente local. En el primer inicio se guarda un hash PBKDF2 en SQLite; cambiar la variable después no cambia la credencial guardada. Para reiniciar una demostración, detén el servidor y mueve la carpeta data a una copia de respaldo (esto reinicia contenidos y credenciales). No subir data, secretos ni node_modules a Git. El servidor escucha solo localhost y usa HTTP local; para producción se requieren HTTPS, gestión de credenciales, limitación de intentos, revisión de archivos y autorización más robusta.

## Alcance MVP (Lean Inception, onda 1)
- **F1:** mapa esquemático interactivo y listado por zona; tres grupos de muestra (pecho, brazos, piernas); cinco músculos. Una ficha puede aparecer en varios grupos por su participación muscular.
- **F2:** postura, pasos ordenados, respiración, referencias, fecha de registro/revisión declarada y recursos propios opcionales con texto alternativo.
- **F3:** alertas con error, riesgo, corrección y fuente.
- **OPS:** gestor autenticado; crear, editar y eliminar fichas, seleccionar músculos, subir PNG/JPG y consultar registros. Los grupos y músculos son datos de referencia iniciales (no CRUD de grupos). La creación publica inmediatamente; revisión editorial externa es necesaria.
- Fuera del MVP: F4 filtros, F5 búsqueda, F6 perfiles/favoritos, F7 movilidad previa, F8 rutinas automáticas, IA, nutrición, red social, diagnóstico, cámara. Dificultad se muestra, no se filtra.

Hay cuatro fichas de ejemplo adaptadas de NHS, no evaluadas por un profesional ni validadas clínicamente. Fecha 2026-12-16 significa registro del ejemplo, no aprobación médica. No incluyen prescripciones de series, repeticiones o intensidad. Fuente: https://www.nhs.uk/live-well/exercise/strength-exercises/ . La interfaz lo advierte. Las metas del Lean (70% consulta 2+ músculos; promedio 4,2/5) son hipótesis de producto todavía no medidas.

## Arquitectura
Conservamos el frontend React/TypeScript anterior, ahora sin modo ficticio local. El C4 original proponía Spring Boot/Java, PostgreSQL, Spring Security y dos aplicaciones React separadas. Esta entrega usa Python 3.11+ (biblioteca estándar), SQLite, un servidor REST y un único frontend React con vistas pública y administrativa. Esta decisión permite verificar toda la aplicación y ejecutarla sin dependencias adicionales de Python. No se afirma que la implementación sea Spring Boot o PostgreSQL. El C4 **actualizado** es el modelo de esta entrega; ver docs/C4.md y docs/C4_actualizado.pdf.

## Pruebas
Desde la raíz:
```powershell
python -m unittest discover -v
cd frontend
npm ci
npm test
npm run build
```
El directorio docs incluye evidencias reales de la ejecución TDD (rojo, verde, refactor) y la ejecución de pruebas. Los cuatro casos TDD son del dominio; las otras pruebas son de integración y frontend, no se afirma que se escribieran todas antes del código.

## Código
- backend/domain.py: entidades, invariantes y fábrica.
- backend/repository.py: puertos de lectura/escritura y adaptador SQLite.
- backend/services.py: servicios, patrones, autenticación y multimedia.
- backend/server.py: HTTP, traducción de errores y composición de dependencias.
- backend/seed.py: catálogo de referencia.
- backend/tests/: pruebas unitarias e integración HTTP real.
- frontend/src/: presentación, mapa, fichas, formularios, API y pruebas.
- docs/: C4, trazabilidad, evidencia TDD y guía de sustentación.

Para aprenderlo y sustentarlo, leer docs/SUSTENTACION.md y ejecutar los recorridos descritos allí. No basta con memorizar los nombres de patrones.
