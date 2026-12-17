export interface Musculo { id:number; nombreComun:string; nombreAnatomico:string }
export interface Participacion { musculoId:number; rol:"PRINCIPAL"|"SECUNDARIO"; observacion:string }
export interface Grupo { id: number; nombre: string; zonaCorporal: string; musculos?: Musculo[] }
export interface Paso { orden: number; instruccion: string; respiracion: string; recursoUrl?: string; textoAlternativo?: string }
export interface Alerta { errorComun: string; riesgo: string; correccion: string; fuente: string }
export interface Ejercicio { id: number; grupoId: number; participaciones?: Participacion[]; nombre: string; dificultad: 'PRINCIPIANTE' | 'INTERMEDIO' | 'AVANZADO'; guia: { posturaInicial: string; fuente: string; fechaRevision: string; pasos: Paso[] }; alertas: Alerta[] }
