import type {Grupo} from '../types';
export function Mapa({grupos,activo,elegir}:{grupos:Grupo[],activo?:number,elegir:(g:Grupo)=>void}){
 const zonas=[{id:1,x:50,y:32},{id:2,x:76,y:44},{id:3,x:54,y:70}];
 return <div className="mapa-wrap"><div className="mapa" aria-label="Mapa esquemático de grupos musculares">
 <svg viewBox="0 0 240 330" aria-hidden="true"><g fill="#dee8e0" stroke="#85a795" strokeWidth="2"><circle cx="120" cy="32" r="24"/><path d="M105 58 L135 58 L158 78 L168 133 L154 171 L147 210 L143 304 L120 304 L119 220 L115 304 L92 304 L88 206 L81 172 L70 133 L81 78Z"/><path d="M83 80 L64 82 L40 155 L48 202 L66 197 L61 155 L86 112M157 80 L176 82 L200 155 L192 202 L174 197 L179 155 L154 112"/></g><g fill="#96c4aa" stroke="#5c9c7d"><path d="M90 78 L115 83 L115 111 L82 111Z M150 78 L125 83 L125 111 L158 111Z"/><path d="M62 91 L75 95 L62 147 L48 143Z M178 91 L165 95 L178 147 L192 143Z"/><path d="M88 180 L114 180 L111 251 L94 251Z M126 180 L151 180 L144 251 L127 251Z"/></g></svg>
 {zonas.map(z=>{const g=grupos.find(g=>g.id===z.id);return g&&<button className={'punto '+(activo===g.id?'activo':'')} key={z.id} style={{left:z.x+'%',top:z.y+'%'}} onClick={()=>elegir(g)} aria-pressed={activo===g.id}>{g.nombre}</button>})}</div>
 <div className="grupos">{grupos.map(g=><button className={'grupo '+(g.id===activo?'activo':'')} key={g.id} onClick={()=>elegir(g)} aria-pressed={g.id===activo}>{g.nombre}<small>{g.musculos?.map(m=>m.nombreComun).join(' · ')||g.zonaCorporal}</small></button>)}</div></div>
}
