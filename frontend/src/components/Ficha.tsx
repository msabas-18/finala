import type {Ejercicio} from '../types';
import {ordenarPasos} from '../services/catalogo';
export function Ficha({ejercicio:e}:{ejercicio:Ejercicio}) {
 return <article className="panel ficha"><h3>{e.nombre}</h3><p className="muted">{e.dificultad.toLowerCase()} · Fecha de registro: {e.guia.fechaRevision}</p>
 <h4>Postura inicial</h4><p>{e.guia.posturaInicial}</p><h4>Guía paso a paso</h4>
 <ol>{ordenarPasos(e).map((p,i)=><li key={i}>{p.instruccion}<p className="muted">Respiración: {p.respiracion}</p>{p.recursoUrl&&<img className="recurso" src={p.recursoUrl} alt={p.textoAlternativo||"Ilustración de la ficha"}/>}</li>)}</ol>
 <h4>Alertas posturales</h4>{e.alertas.length?e.alertas.map((a,i)=><section className="alerta" key={i}><strong>{a.errorComun}</strong><p>{a.riesgo}</p><p>{a.correccion}</p><small>{a.fuente}</small></section>):<p className="muted">Sin alertas publicadas.</p>}
 <p className="muted">Fuente: {e.guia.fuente}</p></article>;
}
