# CyberLens

**Entrega final del proyecto de titulo - 4 de diciembre de 2026**

Este documento reune los resultados del desarrollo, las pruebas, el despliegue y las medidas de continuidad de CyberLens. La etapa V0.6 documenta la integracion y puesta en marcha; aqui se consolidan las evidencias de la entrega. La plataforma esta operativa para demostracion academica controlada. La comprobacion administrativa de cierre sigue registrada al final del documento. No constituye una certificacion de seguridad.

## 1. Alcance y arquitectura

Prototipo web de analisis estructural de URLs. Next.js y React
presentan resultados de FastAPI; SQLite almacena el historial aislado
por cookie de sesion. Docker Compose integra frontend, backend y
proxy Nginx; la configuracion EC2 anade TLS, limites de peticiones
y acceso restringido. El motor inspecciona texto, no visita sitios,
no consulta DNS ni sigue redirecciones. El catalogo operativo contiene
54 entidades y 115 dominios de referencia unicos, no una lista de
sitios certificados. La similitud de marcas y terminos sensibles
en espanol complementan las senales estructurales. Umbrales:
0–24 BAJO, 25–54 MEDIO, 55–100 ALTO; no son probabilidades.

## 2. Evidencias

| Comprobacion | Resultado registrado |
|---|---|
| Regresion Windows (19beba5, 04-12-2026) | 114/114 en 7,623 s; sin fallos ni omisiones; version API 0.6.0 comprobada por test |
| Catalogo | 10 metodos de prueba aprobados |
| Seis imitaciones sinteticas reproducidas en EC2 | 1/6 a 6/6 sobre umbral 25; media 8,50 a 35,33 |
| Ocho portadas del catalogo y example.org | 9/9 con 0 puntos |
| Concordancia navegador/motor | 0, 37 y 27 puntos en tres casos |
| Rate limit de prueba anterior | 15 HTTP 200, 15 HTTP 429, sin 5xx |
| Trivy de imagenes candidatas | 86 hallazgos HIGH/CRITICAL frente a 107 iniciales; 19,63 % menos |
| Build final EC2 (278b25a) | 32/32 etapas, 59,1 s; backend y frontend construidos |
| Escaneo final 04-12-2026 | Backend 53 HIGH, frontend 24 HIGH y 1 CRITICAL; 0 HIGH/CRITICAL en paquetes Python/Node escaneados. Nginx conserva su resultado anterior de 0, no reescaneado en este registro |
| SQLite | Backup de 20 KiB, restauracion aislada e integrity_check correctos; copia externa con SHA256 coincidente |
| Recuperacion HTTPS tras cambio de IP | 04-12-2026; health correcto con validacion de certificado |
| Despliegue 0.6.0 en EC2 | 04-12-2026; backend/frontend healthy, Nginx operativo, health 0.6.0 con TLS validado y los tres IDs activos coinciden con sus etiquetas locales latest |

Las 114 pruebas verifican comportamiento de software, no precision
de phishing. Las muestras ficticias y dominios de catalogo son
regresion de casos conocidos, no evaluacion estadistica independiente.
La comparacion de Trivy suma hallazgos por paquete/CVE, no CVE unicas.
El ultimo recuento de backend/frontend es 78 (77 HIGH, 1 CRITICAL), frente a 86 en el registro anterior. Trivy actualizo su base durante el escaneo; no atribuir toda la diferencia a remediacion. El hallazgo critico sigue siendo CVE-2023-45853 en zlib1g, marcado will_not_fix y sin version corregida indicada. No se presume ausencia de explotabilidad.
Ver [registro tecnico](deployment-v0.6.md) para detalles y fechas.

## 3. Investigacion ML

V0.5 evaluo 2000 URLs historicas Phish360 (1000 por clase). El modelo
hibrido obtuvo F1 69,34 %, recall 86,60 % y FPR 63,20 %; no cumplio
las metas simultaneas. No se promueve ningun modelo. La API desplegada
funciona en modo heuristico; se conservan los 25 atributos lexical-v1
y resultados historicos. La heuristica ampliada no hereda las metricas
de eficacia de versiones anteriores. Ver [investigacion](ml-evaluation-v0.5.md).

## 4. Riesgos residuales y alcance de la entrega

| Riesgo | Medidas existentes | Pendiente / tratamiento |
|---|---|---|
| Falsos negativos y positivos | Indicadores explicables; BAJO no garantiza seguridad | Evaluacion independiente del nuevo heuristico; no usar para bloqueo automatico |
| Catalogo parcial y cambios de dominios | Referencias versionadas; comparacion por limite DNS | Revisar titularidad, dominios alternativos y mantenimiento |
| CVE de imagenes | Parches aplicados; usuarios no root en frontend/backend; no-new-privileges; acceso restringido | 53 HIGH backend, 24 HIGH y 1 CRITICAL frontend (04-12); Nginx 0 HIGH/CRITICAL en auditoria anterior. Revisar aplicabilidad y parches; no ocultar hallazgos |
| Disponibilidad de AWS Academy e IP dinamica | Recuperacion SSH, procedimiento de reemision TLS, respaldo externo | No prometer disponibilidad continua; comprobar lab/IP antes de defensa |
| Certificado de corta duracion | Emision y reemision comprobadas | Vence 10-12-2026 19:02:55 UTC; renovacion manual o reemision para defensa |
| Privacidad e historial | Rutas y parametros omitidos; sesion aislada; retencion configurada | No introducir URLs con secretos; conservar respaldo privado; no equivale a autenticacion empresarial |
| Exposicion y carga | HTTPS, limites Nginx, API privada en red Docker | Confirmar reglas efectivas; no hay auditoria integral del host, pentest ni ensayo de carga representativo |

Se propone limitar esta entrega a demostracion academica controlada;
no autoriza uso comercial ni acceso indiscriminado desde Internet.
La aceptacion del alcance y de los riesgos corresponde al responsable
del proyecto. No se presume aprobacion del profesor o de la institucion.

## 5. Continuidad y demostracion

- AWS: comprobar IP publica actual y conectarse por SSH con la clave
  privada local. Mantener 22 y 443 limitados a IPs autorizadas.
  Configurar CYBERLENS_PUBLIC_HOST con la IP vigente y usar
  compose.yaml + compose.https.yaml. No publicar 8000/3000.
- Certificado: si cambio la IP, emitir para la nueva IP con Certbot
  standalone, perfil shortlived y nombre cyberlens-ip, conservando
  los volumenes de certificados. Si no cambio, renovar antes de
  vencer usando el procedimiento documentado. Habilitar temporalmente
  80 para HTTP-01, cerrarlo aun si falla la emision. Comprobar SAN,
  fechas, nginx -t, recargar y verificar /health sin -k.
  No se ha configurado renovacion automatica. Ver
  [registro de despliegue](deployment-v0.6.md).
- Defensa 17-12-2026: comprobar vigencia e IP el dia anterior y
  antes de la presentacion. El certificado del 04-12 no cubre esa fecha.
- Alternativa local: desde el repositorio, con Docker Desktop y
  Compose activos, ejecutar docker compose up -d --build --wait
  y abrir http://localhost:8080. Es una demo local HTTP, no TLS
  publico. Prepararla y probarla antes de la defensa; no compartir
  la base de datos, claves ni modelos locales. No ejecutar down -v
  si se desea conservar el historial.
- Copia externa: respaldo del 02-12 verificado por SHA256 el 04-12;
  los datos posteriores no estan incluidos. Conservar fuera del
  repositorio y seguir el procedimiento de restauracion aislada.

## 6. Proyeccion posterior a la entrega

Como etapa futura, se contempla registrar un dominio propio, configurar DNS,
HTTPS y alojamiento estable, revisar la seguridad antes de habilitar acceso
publico y preparar la indexacion en buscadores. No forma parte del alcance
de esta entrega ni implica que un dominio concreto este disponible.

## 7. Comprobaciones de cierre

- [x] Evidencias funcionales, catalogo y regresion del codigo candidato.
- [x] Recuperacion TLS tras cambio de IP y respaldo externo verificado.
- [ ] Confirmar cierre efectivo del puerto 80.
- [x] Repetir 114 pruebas con version 0.6.0 (19beba5).
- [x] Build y auditoria final de backend/frontend (278b25a); Nginx sin cambios. Identidad de las tres imagenes activas verificada contra etiquetas locales latest.
- [x] Confirmar health 0.6.0 via HTTPS y servicios operativos.
- [ ] Confirmar analisis web con imagenes finales y persistencia tras recarga.
- [ ] Revisar y aceptar alcance academico restringido y riesgos residuales.
- [ ] Integrar y etiquetar version final.
