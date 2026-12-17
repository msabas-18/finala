# Guía de sustentación y trazabilidad

## Requisitos académicos
| Requisito | Evidencia real |
|---|---|
| Encapsulamiento | Ejercicio guarda _guia y _alertas; getters; dataclasses frozen y tuplas evitan modificación directa. La fábrica valida antes de persistir. |
| Abstracción | ConsultaRepositorio, EscrituraRepositorio, ValidadorImagen, ComandoContenido son ABC con métodos abstractos. |
| Herencia | RepositorioSQLite implementa dos contratos ABC; ValidadorPNG/JPEG heredan ValidadorImagen; GuardarFicha/EliminarFicha heredan ComandoContenido. |
| Polimorfismo | Multimedia llama aceptar() sin conocer el algoritmo, según formato; el servicio ejecuta comandos mediante ejecutar(); fachada depende del puerto. |
| Factory (adicional) | FabricaEjercicio.crear reconstruye un agregado y verifica reglas. Es Simple Factory, no Factory Method GoF. |
| Adapter (estructural) | RepositorioSQLite adapta objetos de dominio a sqlite3 y JSON mediante dto() y la fábrica. |
| Facade (estructural) | CatalogoFacade simplifica las consultas públicas y del panel, oculta las operaciones de grupos/participaciones al controlador. |
| Strategy (comportamiento) | ValidadorPNG/ValidadorJPEG intercambiables mediante un diccionario en Multimedia. |
| Command (comportamiento) | GuardarFicha/EliminarFicha encapsulan operaciones y parámetros; Handler invoca ejecutar(). |
| SRP | Dominio valida conceptos; repositorio persiste; servicios orquestan; Handler traduce HTTP. |
| OCP | Añadir estrategia de formato mediante implementación y registro, sin modificar las estrategias existentes. |
| LSP | Las estrategias cumplen aceptar(bytes)->bool; los comandos ejecutan la acción sin romper el contrato; ambos repositorios comparten los contratos abstractos (SQLite implementado). |
| ISP | Puertos separados de consulta y escritura: la fachada no requiere métodos de mutación. |
| DIP | La fachada y gestión dependen de interfaces de almacenamiento; Aplicacion inyecta el adaptador concreto. Seguridad todavía depende de una conexión SQLite (mejora documentada). |
| Excepciones | ErrorDominio->400, NoAutorizado->401, NoEncontrado->404, ErrorPersistencia/OSError->503; imprevistos->500. Mensajes y validaciones en React. |
| TDD | docs/tdd-rojo.txt, tdd-verde.txt, tdd-refactor.txt: cuatro casos escritos antes del código funcional; red por NotImplementedError, green y refactor de validar_orden. |

## Trazabilidad con Lean y C4
| Feature | UI | API | Dominio y prueba |
|---|---|---|---|
| F1 | Catalogo / Mapa | GET /api/grupos y /api/grupos/{id}/ejercicios | GrupoMuscular, Musculo, ParticipacionMuscular; test_publico_y_catalogo |
| F2 | Ficha | GET por grupo | GuiaTecnica, PasoGuia, RecursoMultimedia; test_orden_de_pasos, test_sin_guia, test_media |
| F3 | Ficha | GET por grupo | AlertaPostural; test_crud_persistencia, pruebas de validar en React |
| OPS | Admin | POST login/logout, CRUD ejercicios, POST media | SeguridadAdmin, Gestión, comandos, Multimedia; test_validacion_y_sesion, test_crud_persistencia, test_media |

## Recorrido para demostrar
1. Abrir catálogo sin iniciar sesión. Elegir Piernas en el mapa. Abrir una ficha y comentar sus pasos ordenados, fuente y alerta.
2. Abrir Administración. Probar credenciales incorrectas y luego correctas.
3. Crear una ficha de prueba con nombre, grupo, músculo principal, dificultad, fuente, fecha, postura, paso y respiración. Añadir alerta; opcionalmente subir imagen propia PNG/JPG y descripción.
4. Guardar, salir al catálogo y encontrarla. Volver al panel, modificar nombre y confirmar el cambio público.
5. Eliminar la ficha de prueba (no las iniciales). Explicar por qué persiste en SQLite hasta borrarse.
6. Ejecutar las pruebas y mostrar logs TDD. Explicar cuáles son unitarias y cuáles HTTP.

## Preguntas para que TODOS practiquen
- ¿Por qué F4–F8 no están en esta entrega? (Onda 1 decidió F1–F3; OPS sostiene ese contenido.)
- ¿Cómo viaja una consulta? (React -> GET -> Handler -> CatalogoFacade -> repositorio -> agregado -> DTO -> React.)
- ¿Dónde se valida que una guía no esté vacía? (FabricaEjercicio; React valida para UX, el servidor es autoridad.)
- ¿Qué diferencia hay entre Adapter y Facade? (Adapter traduce un contrato a SQLite; Facade simplifica el acceso al catálogo.)
- ¿Dónde se ve polimorfismo? (Multimedia usa aceptar sin saber el formato; comandos ejecutan operaciones distintas.)
- ¿Cómo se protege administración? (Hash con sal, token aleatorio temporal, el servidor comprueba autorización en cada ruta).
- ¿Qué cambia al reiniciar? (Datos persisten; sesiones en memoria desaparecen.)
- ¿Qué hay que hacer para producción? (HTTPS, protección ante fuerza bruta, validación de imagen completa, revisión editorial y despliegue real).
- ¿Por qué el C4 antiguo no coincide? (Se actualizó tecnología y separación de SPA para poder probar el código; no se presenta como Spring Boot).
- ¿Qué diferencia existe entre evidencia TDD y simplemente tener tests? (TDD se demuestra con ejecución roja, implementación verde y refactor sin romper las pruebas.)

Reparto sugerido para exposición (no historial de contribución): Maickel: React y recorrido; Juan: dominio, patrones y SOLID; Santiago: persistencia, API, seguridad y TDD. Todos deben ejecutar el sistema y explicar las cuatro capas.

## Limitaciones
- Tres grupos y cuatro fichas iniciales; mapa esquemático, no modelo anatómico clínico ni demostración audiovisual de todos los pasos.
- Guías de ejemplo requieren revisión de contenido antes de uso real. El sistema deja constancia de fuente y fecha, no certifica revisión clínica.
- PNG/JPG se validan por firma y tamaño; no hay análisis integral ni antivirus. Archivos no referenciados no se borran automáticamente.
- SQLite es local, las fichas son agregados JSON; no hay normalización completa de pasos y alertas.
- No hay despliegue público ni repositorio remoto creado. El ZIP constituye la entrega.

## Verificación de interfaz
React pasó compilación TypeScript/Vite y cinco pruebas unitarias. Se comprobó por HTTP la entrega del index, JavaScript compilado y /admin. No se completó una prueba visual/E2E de navegador: el ejecutable Chromium disponible no inició. El equipo debe comprobar manualmente el recorrido en su navegador.
