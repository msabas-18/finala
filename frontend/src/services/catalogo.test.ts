import { describe, it, expect } from 'vitest';
import { ejemplo, ordenarPasos, porGrupo, validar } from './catalogo';
describe('Catálogo',()=>{
 it('selecciona únicamente el grupo solicitado',()=>{expect(porGrupo([ejemplo],1)).toEqual([ejemplo]);expect(porGrupo([ejemplo],2)).toEqual([])});
 it('ordena pasos sin modificar el objeto original',()=>{const e={...ejemplo,guia:{...ejemplo.guia,pasos:[{orden:2,instruccion:'B',respiracion:''},{orden:1,instruccion:'A',respiracion:''}]}};expect(ordenarPasos(e).map(p=>p.orden)).toEqual([1,2]);expect(e.guia.pasos[0].orden).toBe(2)});
 it('rechaza nombres vacíos',()=>expect(validar({...ejemplo,nombre:' '})).not.toBeNull());
 it('exige fuente para cada ficha',()=>expect(validar({...ejemplo,guia:{...ejemplo.guia,fuente:''}})).not.toBeNull());
 it('acepta una ficha completa de demostración',()=>expect(validar(ejemplo)).toBeNull());
});
