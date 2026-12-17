import type { Ejercicio, Grupo } from '../types';
export const grupos: Grupo[] = [
  {id:1,nombre:'Pecho',zonaCorporal:'Torso anterior'}, {id:2,nombre:'Espalda',zonaCorporal:'Torso posterior'},
  {id:3,nombre:'Piernas',zonaCorporal:'Tren inferior'}, {id:4,nombre:'Hombros',zonaCorporal:'Tren superior'},
  {id:5,nombre:'Brazos',zonaCorporal:'Tren superior'}, {id:6,nombre:'Abdomen',zonaCorporal:'Torso anterior'}
];
export function ordenarPasos(e: Ejercicio) { return [...e.guia.pasos].sort((a,b)=>a.orden-b.orden); }
export function porGrupo(items: Ejercicio[], id: number) { return items.filter(e=>e.grupoId===id); }
export function validar(e: Ejercicio): string | null {
  if (!e.nombre.trim()) return 'El nombre es obligatorio.';
  if (!Number.isInteger(e.grupoId) || e.grupoId <= 0) return 'Selecciona un grupo válido.';
  if (!e.guia.fuente.trim() || !e.guia.fechaRevision) return 'Indica la fuente y fecha de revisión.';
  if (!e.guia.posturaInicial.trim() || !e.guia.pasos.length || e.guia.pasos.some(p=>!p.instruccion.trim())) return 'Completa la guía y sus pasos.';
  if (e.alertas.some(a=>!a.errorComun.trim() || !a.riesgo.trim() || !a.correccion.trim() || !a.fuente.trim())) return 'Completa todos los datos de las alertas.';
  return null;
}
export const ejemplo: Ejercicio = { id:1, grupoId:1, nombre:'Ficha de demostración', dificultad:'PRINCIPIANTE', guia:{posturaInicial:'Contenido de ejemplo pendiente de revisión.',fuente:'Datos ficticios para demostrar la interfaz',fechaRevision:'2026-12-15',pasos:[{orden:1,instruccion:'Aquí aparecerá el texto revisado.',respiracion:'Pendiente de revisión.'}]},alertas:[{errorComun:'Ejemplo de alerta',riesgo:'Pendiente de revisión',correccion:'Pendiente de revisión',fuente:'Datos ficticios'}] };
