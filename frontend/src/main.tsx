import {useState} from 'react';
import {createRoot} from 'react-dom/client';
import {Catalogo} from './pages/Catalogo';
import {Admin} from './pages/Admin';

import './styles.css';
function App(){const [admin,setAdmin]=useState(location.pathname==='/admin');return <><header><div className="contenedor barra"><strong>MuscuGuía Web</strong><nav><button onClick={()=>{history.replaceState(null,"","/");setAdmin(false)}} aria-current={!admin?'page':undefined}>Catálogo</button><button onClick={()=>{history.replaceState(null,"","/admin");setAdmin(true)}} aria-current={admin?'page':undefined}>Administración</button></nav></div></header><main className="contenedor"><p className="demo">Prototipo académico · Contenido educativo pendiente de revisión profesional; no ofrece diagnóstico ni rutinas personalizadas.</p>{admin?<Admin/>:<Catalogo/>}</main><footer className="contenedor">Proyecto académico · Universidad Nacional de Colombia</footer></>;}
createRoot(document.getElementById('root')!).render(<App/>);
