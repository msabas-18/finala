import type { Ejercicio, Grupo } from '../types';
import { validar } from './catalogo';
const base = import.meta.env.VITE_API_URL || '/api';
let token = '';
async function req<T>(ruta:string, opciones:RequestInit={}):Promise<T> {
 const r=await fetch(base+ruta,{...opciones,headers:{'Content-Type':'application/json',...(token?{Authorization:`Bearer ${token}`} : {}),...opciones.headers}});
 if (!r.ok) {const d=await r.json().catch(()=>({}));throw new Error(d.error||`No se completó la solicitud (${r.status}).`);}
 return r.status===204 ? undefined as T : await r.json() as T;
}
export const api={
 grupos:()=>req<Grupo[]>('/grupos'),
 ejercicios:(id:number)=>req<Ejercicio[]>(`/grupos/${id}/ejercicios`),
 todos:()=>req<Ejercicio[]>('/admin/ejercicios'),
 entrar:async(usuario:string,contrasena:string)=>{const r=await req<{token:string}>('/admin/login',{method:'POST',body:JSON.stringify({usuario,contrasena})});token=r.token;},
 salir:async()=>{try{if(token)await req('/admin/logout',{method:'POST'});}finally{token='';}},
 guardar:async(e:Ejercicio)=>{const error=validar(e);if(error)throw new Error(error);await req(e.id?`/admin/ejercicios/${e.id}`:'/admin/ejercicios',{method:e.id?'PUT':'POST',body:JSON.stringify(e)});},
 eliminar:async(id:number)=>{await req(`/admin/ejercicios/${id}`,{method:'DELETE'});},
 subir:async(file:File)=>{if(file.size>2_000_000)throw new Error('Máximo 2 MB.');const extension=file.type==='image/png'?'png':file.type==='image/jpeg'?'jpg':'';if(!extension)throw new Error('Solo PNG o JPG.');const buffer=new Uint8Array(await file.arrayBuffer());let bin='';for(const b of buffer)bin+=String.fromCharCode(b);return req<{url:string}>('/admin/media',{method:'POST',body:JSON.stringify({extension,base64:btoa(bin)})});}
};
