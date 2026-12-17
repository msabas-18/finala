"""Datos de demostración; revisión docente/profesional pendiente."""
from .domain import FabricaEjercicio
FUENTE="https://www.nhs.uk/live-well/exercise/strength-exercises/"
GRUPOS=[(1,"Pecho","Tronco anterior"),(2,"Brazos","Extremidades superiores"),(3,"Piernas","Extremidades inferiores")]
MUSCULOS=[(1,1,"Pectoral","Pectoral mayor"),(2,2,"Bíceps","Bíceps braquial"),(3,2,"Tríceps","Tríceps braquial"),(4,3,"Cuádriceps","Cuádriceps femoral"),(5,3,"Pantorrilla","Gastrocnemio")]
def iniciar(repo):
    with repo.conexion() as c:
        if c.execute("SELECT 1 FROM configuracion WHERE clave='seed'").fetchone(): return
        c.executemany("INSERT OR IGNORE INTO grupos VALUES(?,?,?)",GRUPOS)
        c.executemany("INSERT OR IGNORE INTO musculos VALUES(?,?,?,?)",MUSCULOS)
    datos=[
        (1,1,"Flexión contra pared","De pie frente a una pared estable, con las palmas apoyadas.",["Acercamiento controlado hacia la pared.","Regreso gradual a la posición inicial."],"Hacer el movimiento bruscamente","Pérdida de control","Mantener un movimiento tranquilo."),
        (2,2,"Flexión de codo","Brazos a los lados, en una posición cómoda.",["Flexión suave del codo.","Extensión controlada hacia la posición inicial."],"Balancear el tronco","Pérdida de estabilidad","Evitar el balanceo."),
        (3,4,"Levantarse de una silla","Sentado en una silla firme, con apoyo de los pies.",["Transición de sentado a de pie.","Retorno lento a la silla."],"Usar una silla inestable","Pérdida de equilibrio","Utilizar una superficie firme."),
        (3,5,"Elevación de talones","De pie, cerca de un apoyo estable.",["Elevación suave de los talones.","Descenso controlado."],"Perder el apoyo","Inestabilidad","Conservar el apoyo estable.")]
    for gid,mid,nombre,postura,pasos,error,riesgo,correccion in datos:
        d={"nombre":nombre,"grupoId":gid,"dificultad":"PRINCIPIANTE","participaciones":[{"musculoId":mid,"rol":"PRINCIPAL","observacion":""}],
           "guia":{"posturaInicial":postura,"fuente":FUENTE,"fechaRevision":"2026-12-16","pasos":[{"orden":i+1,"instruccion":p,"respiracion":"Respiración natural, sin contener el aire."} for i,p in enumerate(pasos)]},
           "alertas":[{"errorComun":error,"riesgo":riesgo,"correccion":correccion,"fuente":FUENTE}]}
        if mid==1: d["participaciones"].append({"musculoId":3,"rol":"SECUNDARIO","observacion":"Participación del brazo."})
        e=FabricaEjercicio.crear(d,repo.mapa());repo.guardar(e)
    with repo.conexion() as c: c.execute("INSERT INTO configuracion VALUES('seed','1')")
