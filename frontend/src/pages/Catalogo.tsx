import {useEffect,useState} from 'react';
import type {Grupo,Ejercicio} from '../types';
import {api} from '../services/api';
import {Mapa} from '../components/Mapa';
import {Ficha} from '../components/Ficha';
export function Catalogo(){
 const [grupos,setGrupos]=useState<Grupo[]>([]),[grupo,setGrupo]=useState<Grupo|null>(null),[items,setItems]=useState<Ejercicio[]>([]),[elegido,setElegido]=useState<Ejercicio|null>(null),[error,setError]=useState(''),[cargando,setCargando]=useState(false);
 useEffect(()=>{api.grupos().then(setGrupos).catch(e=>setError(e.message));},[]);
 useEffect(()=>{if(!grupo)return;let vigente=true;setCargando(true);setItems([]);setElegido(null);setError('');api.ejercicios(grupo.id).then(x=>{if(vigente)setItems(x)}).catch(e=>{if(vigente)setError(e.message)}).finally(()=>{if(vigente)setCargando(false)});return()=>{vigente=false};},[grupo]);
 return <><h1>Explora el catálogo</h1><p>Selecciona una zona corporal para consultar las fichas educativas disponibles.</p>
 <section className="panel"><h2>Grupos musculares</h2><Mapa grupos={grupos} activo={grupo?.id} elegir={setGrupo}/></section>
 {error&&<p role="alert" className="error">{error}</p>}
 <section className="panel"><h2>{grupo?grupo.nombre:'Ejercicios'}</h2>{!grupo?<p>Selecciona un grupo para empezar.</p>:cargando?<p>Cargando…</p>:items.length?<div className="lista">{items.map(e=><button key={e.id} className="fila" onClick={()=>setElegido(e)}>{e.nombre}<span>Ver ficha →</span></button>)}</div>:<p>No hay fichas publicadas para este grupo.</p>}</section>
 {elegido&&<Ficha ejercicio={elegido}/>}</>;
}
