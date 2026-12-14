"use client";

import { FormEvent, ReactNode, useCallback, useEffect, useRef, useState } from "react";
import "./center.css";

type Summary = {
  name:string; role:"OWNER"|"EVALUATOR"; csrf:string; at:number; version:string; risks:Record<string,number>;
  host:Record<string,number|boolean>;
  accounts:{name:string;active:number;role:string}[];
  events:{at:number;actor:string;action:string;target:string}[];
};
type Evidence = {catalog:string; goals:string[]; rules:[string,number,string][]; brands:[string,string[],string[]][]};
type Result = {risk_score:number;risk_level:string;indicators:{name:string;points:number}[]};
const sections = ["Resumen","Monitorización","Infraestructura","Motor heurístico","Machine Learning","Objetivos","Seguridad","Pruebas","Base de datos","Cuentas","Auditoría","Documentación"];
const repo = "https://github.com/Metatron2203/CyberLens";
const date = (t:number) => new Date(t*1000).toLocaleString("es-CL",{timeZone:"America/Santiago"});
const na = "Sin datos";
const labels:Record<string,string> = {low:"Bajo",medium:"Medio",high:"Alto",other:"Sin clasificar"};
const proof = [
  ["Parcial","docs/entrega-final.md","Validación limitada y ML experimental."],
  ["Documentado","docs/requisitos.md","Requisitos del prototipo."],
  ["Implementado","backend/app/api/routes.py","La API integra el análisis, las interfaces y la persistencia del historial por sesión."],
  ["Implementado","backend/app/analyzer/url_analyzer.py","Motor y demostración en esta consola."],
  ["Experimentado","docs/ml-evaluation-v0.5.md","Entrenamiento y evaluación externa."],
  ["Parcial","nginx/https.conf","Controles en código. Verificar secretos y configuración en EC2."],
  ["Parcial","docs/entrega-final.md","Pendiente validar usabilidad y carga sostenida."]
];
const titles:Record<string,string> = {
  "docs/arquitectura.md":"Arquitectura del sistema",
  "docs/requisitos.md":"Requisitos del prototipo",
  "docs/entrega-final.md":"Evidencias y limitaciones de la entrega",
  "docs/deployment-v0.6.md":"Despliegue y auditorías de seguridad",
  "docs/ml-evaluation-v0.5.md":"Evaluación completa de Machine Learning",
  "backend/app/analyzer/url_analyzer.py":"Implementación del motor heurístico",
  "backend/app/api/routes.py":"Integración de la API y persistencia",
  "nginx/https.conf":"Controles HTTPS documentados",
  "compose.https.yaml":"Arquitectura del despliegue HTTPS"
};
function Source({path}:{path:string}) {
  const file = ["nginx/https.conf","compose.https.yaml"].includes(path)?"docs/deployment-v0.6.md":path;
  return <a href={repo+"/blob/8a7c0b2be64fcf4eb4260a4b96d0c658b3fe3828/"+file} target="_blank" rel="noreferrer">{titles[path]}</a>;
}
function Table({headers,rows}:{headers:string[];rows:ReactNode[][]}) {
  return <div className="scroll"><table><thead><tr>{headers.map(h=><th key={h}>{h}</th>)}</tr></thead>
    <tbody>{rows.map((r,i)=><tr key={i}>{r.map((x,j)=><td key={j}>{x}</td>)}</tr>)}</tbody></table></div>;
}
function Cards({items}:{items:[string,ReactNode][]}) {
  return <div className="tiles">{items.map(([title,value])=><article className="panel" key={title}><small>{title}</small><strong>{value}</strong></article>)}</div>;
}
async function request(path:string, body?:object, csrf?:string) {
  const res = await fetch("/api/admin/"+path,{cache:"no-store",signal:AbortSignal.timeout(10000),
    ...(body ? {method:"POST",headers:{"Content-Type":"application/json","X-CSRF":csrf||"login"},body:JSON.stringify(body)}:{})});
  if(!res.ok) {
    const message = path==="accounts" && [400,422].includes(res.status) ? (await res.json()).detail : null;
    if(typeof message==="string")throw new Error(message);
    throw res.status;
  }
  return res.json();
}

export default function Center(){
  const [s,set]=useState<Summary|null>(null);
  const [e,setEvidence]=useState<Evidence>();
  const [page,go]=useState(0);
  const [notice,say]=useState("");
  const [offline,fail]=useState(false);
  const [busy,lock]=useState(false);
  const [ms,latency]=useState(0);
  const [result,show]=useState<Result>();
  const [secret,reveal]=useState("");
  const [filter,search]=useState("");
  const epoch=useRef(0);
  const clear=useCallback(()=>{
    epoch.current++; set(null);setEvidence(undefined);show(undefined);reveal("");go(0);search("");
  },[]);
  const refresh=useCallback(async()=>{
    const id=++epoch.current;
    try{
      const start=performance.now();
      const data:Summary=await request("overview");
      const elapsed=Math.round(performance.now()-start);
      const evidence:Evidence=await request("evidence");
      if(id!==epoch.current)return;
      latency(elapsed);set(data);setEvidence(evidence);fail(false);
    }catch(error){
      if(id!==epoch.current)return;
      if(error===401)clear();
      fail(error!==401);
    }
  },[clear]);
  useEffect(()=>{void refresh();return ()=>{epoch.current++}},[refresh]);
  useEffect(()=>{
    if(!s||busy)return;
    const timer=setInterval(refresh,15000);
    return ()=>clearInterval(timer);
  },[s,busy,refresh]);
  async function submit(event:FormEvent<HTMLFormElement>,path:string){
    event.preventDefault();
    const form=event.currentTarget;
    const data=Object.fromEntries(new FormData(form));
    if(path==="accounts"){
      const button=(event.nativeEvent as SubmitEvent).submitter as HTMLButtonElement|null;
      data.action=button?.value||"cambiar";
      if(["cambiar","establecer"].includes(String(data.action))){
        const min=data.name==="admin"?16:8;
        const length=Array.from(String(data.password)).length;
        if(length<min||length>128){say("La nueva contraseña debe tener entre "+min+" y 128 caracteres.");return}
        if(data.password!==data.confirmation){say("Las contraseñas no coinciden.");return}
      }else{
        delete data.password;
        delete data.confirmation;
        const verb=data.action==="restablecer"?"generar una nueva contraseña aleatoria para":data.action;
        if(!confirm("¿Confirmas la operación de "+verb+" "+data.name+"?"))return;
      }
    }
    lock(true);say("");reveal("");show(undefined);epoch.current++;

    try{
      const res=await request(path,data,s?.csrf);
      if(path==="logout"){clear();return}
      if(path==="evaluate"){show(res);return}
      form.reset();
      if(res.temporary)reveal(res.temporary);
      if(path==="accounts"){
        const message=data.action==="activar"?"Cuenta activada":data.action==="desactivar"?"Cuenta desactivada":"Contraseña actualizada";
        say(message+" para "+data.name+". "+(res.active?"":"La cuenta sigue inactiva. ")+
          (res.limited?"El bloqueo por intentos continúa hasta cinco minutos. ":"")+
          (data.name===s?.name?"Inicia sesión con la nueva contraseña.":"Se cerraron las sesiones de esa cuenta."));
      }
      await refresh();
    }catch(error){
      if(error===401)clear();
      say(error instanceof Error && error.constructor===Error?error.message:
        error===429?"Límite de intentos. Espera cinco minutos.":
        error===401?(path==="login"?"Credenciales inválidas o cuenta inactiva.":"La sesión venció. Vuelve a ingresar."):
        error===403?"Verifica la contraseña actual y los permisos de tu sesión.":
        "No se pudo confirmar la operación. Verifica la conexión y el estado de la cuenta antes de repetirla.");
    }finally{lock(false)}
  }
  useEffect(()=>{if(secret){const id=setTimeout(()=>reveal(""),60000);return ()=>clearTimeout(id)}},[secret]);
  if(!s||!e)return <main className="center login"><form className="panel" onSubmit={ev=>submit(ev,"login")}>
    <a href="/">CyberLens</a><h1>Acceso administrativo</h1><p>Centro de evaluación - Comisión autorizada</p>
    <label>Usuario<input required name="name" autoComplete="username"/></label>
    <label>Contraseña<input required name="password" type="password" autoComplete="current-password"/></label>
    <button disabled={busy}>Iniciar sesión</button><p role="alert">{offline?"No se pudo verificar la API. ":null}{notice}</p>
    <a href="/">Volver al analizador</a></form></main>;

  const h=s.host;
  const total=Object.values(s.risks).reduce((a,b)=>a+b,0);
  const status=(k:string)=>h[k]===true?"Operativo":h[k]===false?"Con incidencia":na;
  const pct=(k:string)=>typeof h[k]==="number"?h[k]+" %":na;
  const navigate=(i:number)=>{go(i);say("");reveal("");show(undefined)};
  const services=<Cards items={[["Backend - Docker",status("backend")],["Frontend - Docker",status("frontend")],["Nginx - proceso",status("nginx")]]}/>;
  return <main className="center shell"><aside><a href="/">CyberLens</a>
    <nav>{sections.map((x,i)=><button key={x} aria-current={page===i?"page":undefined} onClick={()=>navigate(i)}>{x}</button>)}</nav>
    <form onSubmit={ev=>submit(ev,"logout")}><button disabled={busy}>Salir - {s.name}</button></form></aside>
    <section key={page}><header><small>ADMINISTRACIÓN / COMISIÓN</small><h1>{sections[page]}</h1>
    <p>Actualizado el {date(s.at)} - Chile - cada 15 s</p></header>
    {offline&&<p role="alert">Sin conexión. Los datos corresponden a la última consulta.</p>}
    {notice&&<p role="status">{notice}</p>}
    {page===0&&<><Cards items={[["API - respuesta","En línea"],["Versión API","v"+s.version],["Análisis registrados",total],["Ida y vuelta",ms+" ms"]]}/>{services}</>}
    {(page===0||page===8)&&<article className="panel"><h2>Distribución de riesgo - {total} registros</h2>
      {Object.keys(labels).map(k=><div className={"bar "+k} key={k}><span>{labels[k]}</span><div><i style={{width:((s.risks[k]||0)*100/(total||1))+"%"}}/></div>{s.risks[k]||0}</div>)}
      <p>SQLite - Recuento de registros conservados. El panel no consulta URLs ni historiales individuales.</p></article>}
    {page===0&&<div className="tiles">{sections.slice(1).map((x,i)=><button key={x} onClick={()=>navigate(i+1)}>{x} </button>)}</div>}
    {page===1&&<><h2>Host EC2</h2><p>{typeof h.at==="number"?"Muestra del "+date(h.at):"Recolector ausente o muestra vencida."}</p>
      <Cards items={[["CPU - 1 s",pct("cpu")],["RAM",pct("ram")],["Disco raíz",pct("disk")],["Tiempo activo",typeof h.uptime==="number"?Math.floor(h.uptime/3600)+" h "+Math.floor(h.uptime%3600/60)+" min":na],
        ["TLS validado - vence",typeof h.tls==="number"?date(h.tls):na],["DNS - resolución",status("dns")],["API - navegador a resumen",ms+" ms"]]}/>
      <h2>Contenedores Docker</h2>{services}<p>Backend y frontend usan healthchecks. Nginx informa ejecución. CPU y RAM corresponden al host completo.</p></>}
    {page===2&&<><p>Arquitectura de referencia - <Source path="docs/deployment-v0.6.md"/></p>
      <div className="flow"><b>Navegador a DNS - cyberlens.app</b>HTTPS - 443
      <article className="panel"><h2>AWS EC2 - Docker Compose</h2><b>Nginx - terminación TLS</b>
      <div className="tiles"><b>/ y /admin<br/>Next.js - React</b><b>/api y /health<br/>FastAPI a SQLAlchemy a SQLite<br/>Volumen cyberlens_data</b></div></article></div>
      {services}<Source path="compose.https.yaml"/></>}
    {page===3&&<><form className="panel" onSubmit={ev=>submit(ev,"evaluate")}><label>Demostración sin guardar historial<input name="url" required type="url" maxLength={2048} placeholder="https://example.org"/></label><button disabled={busy}>Analizar</button>
      {result&&<div role="status"><h2>{result.risk_score}/100 - {labels[result.risk_level]}</h2>{result.indicators.map(x=><p key={x.name}>{x.name} - +{x.points}</p>)}</div>}</form>
      <h2>Indicadores de riesgo</h2><p>El motor identifica señales en el texto del enlace sin visitar el sitio. Los puntos se suman hasta 100. El nivel es bajo hasta 24, medio de 25 a 54 y alto desde 55. El puntaje no representa una probabilidad.</p>
      <details><summary>Consultar los {e.rules.length} indicadores</summary><Table headers={["Señal","Puntos","Interpretación"]} rows={e.rules}/></details>
      <h2>Catálogo {e.catalog} - {e.brands.length} entidades</h2><input aria-label="Buscar marca o dominio" placeholder="Buscar marca o dominio" value={filter} onChange={ev=>search(ev.target.value)}/>
      <Table headers={["Marca","Dominios de referencia"]} rows={e.brands.filter(b=>b.join().includes(filter.toLowerCase())).map(([name,,domains])=>[name,domains.join(", ")])}/></>}
    {page===4&&<><h2>Componente experimental</h2>
      <article className="panel"><h2>Modelos evaluados</h2><p>Se compararon la regresión logística y dos variantes de Random Forest, una equilibrada y otra híbrida.</p>
      <h2>Datos utilizados</h2><p>Se utilizaron PhiUSIIL y LegitPhish. El entrenamiento híbrido incorporó datos sintéticos. La evaluación externa utilizó 2.000 enlaces históricos de Phish360, repartidos por igual entre enlaces legítimos y phishing.</p>
      <h2>Resultados y decisión</h2><p>El modelo híbrido obtuvo el mejor equilibrio entre precisión y detección según F1, pero clasificó erróneamente como peligrosos muchos enlaces legítimos. Ningún modelo alcanzó simultáneamente las metas de detección y falsos positivos. El componente permanece fuera de producción.</p>
      <Source path="docs/ml-evaluation-v0.5.md"/></article></>}
    {page===5&&<><p>Informe final, apartados 5.3.1 y 5.3.2. Evaluación basada en evidencias.</p>
      {e.goals.map((g,i)=><article key={g} className="panel"><small>{i?"OE "+i:"Objetivo general"} - {proof[i][0]}</small><h2>{g}</h2><p>{proof[i][2]}</p><Source path={proof[i][1]}/></article>)}
      <p>Pendiente - estudio de usabilidad con participantes y prueba de carga sostenida.</p></>}
    {page===6&&<><Table headers={["Control","Alcance"]} rows={[
      ["HTTPS","Nginx admite TLS 1.2 y 1.3. La vigencia del certificado se consulta en Monitorización."],
      ["Sesión administrativa","Las contraseñas se protegen con Argon2id. La cookie utiliza Secure, HttpOnly y SameSite Strict. Las sesiones duran una hora. Las operaciones requieren protección CSRF y origen HTTPS."],
      ["Límites","Se permiten hasta cinco fallos por cuenta y veinte en total en cinco minutos. Nginx limita cada IP a cinco solicitudes por segundo con una ráfaga de diez."],
      ["Validación y SSRF","Se aceptan enlaces HTTP y HTTPS de hasta 2.048 caracteres. El motor no visita destinos ni sigue redirecciones."]]}/>
      <h2>Resultados históricos de Trivy</h2>
      <p>Los hallazgos de severidad HIGH o CRITICAL en imágenes candidatas disminuyeron de 107 a 86. El recuento corresponde a combinaciones de paquete y CVE.</p>
      <p>El 02/12/2026, el backend corregido presentó 53 hallazgos HIGH y ninguno CRITICAL en Debian. No se detectaron hallazgos HIGH o CRITICAL en Python.</p>
      <p>El 04/12/2026 se registraron 53 HIGH en el backend y 24 HIGH y un CRITICAL en el frontend. El hallazgo crítico corresponde a CVE-2023-45853 en zlib1g, con estado will_not_fix. Nginx no se volvió a evaluar ese día. La revisión de aplicabilidad y el escaneo de V0.7 siguen pendientes.</p>
      <Source path="docs/deployment-v0.6.md"/></>}
    {page===7&&<><h2>Histórico - 04/12/2026</h2><p>114/114 en 7,623 s. Seis imitaciones sintéticas sobre el umbral y nueve portadas con 0 puntos. Ráfaga previa de 30 peticiones - 15 HTTP 200 y 15 HTTP 429. Sin evidencia de carga sostenida.</p><Source path="docs/entrega-final.md"/>
      <h2>V0.7 - ejecución local</h2><p>13/12/2026 - 128 pruebas originales y 5 pruebas adicionales de contraseñas aprobadas. Build de Next.js y configuración Compose validados. Medición anterior al ajuste de roles - 100 consultas consecutivas a overview con TestClient y sin análisis guardados - mediana 5,25 ms y p95 6,11 ms. Sin red ni carga concurrente. Las pruebas locales no certifican el servidor activo.</p></>}
    {page===8&&<><h2>Modelo entidad–relación</h2><div className="flow"><b>admin_accounts (name PK) 1 a N admin_sessions (name FK)</b><b>admin_events - actor y destino lógicos</b><b>analysis_records - independiente de cuentas administrativas</b></div></>}
    {page===9&&<><p>{s.role==="OWNER"?"Puedes gestionar las cuentas de la comisión. Cada modificación revoca las sesiones de la cuenta afectada.":"Puedes cambiar tu propia contraseña. Al hacerlo se cerrarán tus sesiones."}</p>
      {secret&&<article className="panel">Contraseña aleatoria visible durante 60 segundos. Entrégala por un canal privado. <code style={{userSelect:"all"}}>{secret}</code> <button onClick={()=>reveal("")}>Ocultar</button></article>}
      {s.accounts.filter(a=>s.role==="OWNER"||a.name===s.name).map(a=><form className="panel" key={a.name} onSubmit={ev=>submit(ev,"accounts")}>
        <h2>{a.name} - {a.role} - {a.active?"Activa":"Inactiva"}</h2><input type="hidden" name="name" value={a.name}/>
        <label>{a.name===s.name?"Tu contraseña actual":"Contraseña actual del administrador"}<input required type="password" autoComplete="current-password" name="current"/></label>
        <label>{a.name===s.name?"Nueva contraseña":"Nueva contraseña del profesor"} (mínimo {a.role==="OWNER"?16:8} caracteres)
          <input type="password" autoComplete="new-password" name="password"/></label>
        <label>Confirmar nueva contraseña<input type="password" autoComplete="new-password" name="confirmation"/></label>
        <div className="tiles">
          <button disabled={busy} value={a.name===s.name?"cambiar":"establecer"}>Cambiar contraseña</button>
          {a.name!==s.name&&s.role==="OWNER"&&<>
            <button disabled={busy} value={a.active?"desactivar":"activar"}>{a.active?"Desactivar":"Activar"}</button>
            <button disabled={busy} value="restablecer">Generar contraseña aleatoria</button>
          </>}
        </div></form>)}</>}
    {page===10&&<Table headers={["Chile","Actor","Acción","Cuenta"]} rows={s.events.map(x=>[date(x.at),x.actor,x.action,x.target])}/>}
    {page===11&&<><h2>Casos de uso</h2><div className="flow">
      <b>Visitante: analizar enlaces y consultar su propio historial.</b>
      <b>Evaluador: consultar evidencias, evaluar enlaces y revisar la auditoría.</b>
      <b>Propietario: gestionar las cuentas.</b></div>
      <a href={repo}>Repositorio de CyberLens en GitHub</a>
      {["docs/arquitectura.md","docs/requisitos.md","docs/entrega-final.md","docs/deployment-v0.6.md","docs/ml-evaluation-v0.5.md"].map(path=><article className="panel" key={path}><Source path={path}/></article>)}</>}
    </section></main>
}
