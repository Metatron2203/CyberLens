# CyberLens

**Entrega final del proyecto de título — 4 de diciembre de 2026**

Este documento reúne los resultados del desarrollo, las pruebas, el despliegue y las medidas de continuidad de CyberLens. La etapa V0.6 documenta la integración y puesta en marcha; aquí se consolidan las evidencias de la entrega. La plataforma está operativa para demostración académica controlada. La comprobación administrativa de cierre sigue registrada al final del documento. No constituye una certificación de seguridad.

## Alcance y arquitectura

Prototipo web de análisis estructural de URLs. Next.js y React
presentan resultados de FastAPI; SQLite almacena el historial aislado
por cookie de sesión. Docker Compose integra frontend, backend y
proxy Nginx; la configuración EC2 añade TLS, límites de peticiones
y acceso restringido. El motor inspecciona texto, no visita sitios,
no consulta DNS ni sigue redirecciones. El catálogo operativo contiene
54 entidades y 115 dominios de referencia únicos, no una lista de
sitios certificados. La similitud de marcas y términos sensibles
en español complementan las señales estructurales. Umbrales:
0–24 BAJO, 25–54 MEDIO, 55–100 ALTO; no son probabilidades.

## Evidencias

| Comprobación | Resultado registrado |
|---|---|
| Regresión Windows (19beba5, 04-12-2026) | 114/114 en 7,623 s; sin fallos ni omisiones; versión API 0.6.0 comprobada por test |
| Catálogo | 10 métodos de prueba aprobados |
| Seis imitaciones sintéticas reproducidas en EC2 | 1/6 a 6/6 sobre umbral 25; media 8,50 a 35,33 |
| Ocho portadas del catálogo y example.org | 9/9 con 0 puntos |
| Concordancia navegador/motor | 0, 37 y 27 puntos en tres casos |
| Rate limit de prueba anterior | 15 HTTP 200, 15 HTTP 429, sin 5xx |
| Trivy de imágenes candidatas | 86 hallazgos HIGH/CRITICAL frente a 107 iniciales; 19,63 % menos |
| Build final EC2 (278b25a) | 32/32 etapas, 59,1 s; backend y frontend construidos |
| Escaneo final 04-12-2026 | Backend 53 HIGH, frontend 24 HIGH y 1 CRITICAL; 0 HIGH/CRITICAL en paquetes Python/Node escaneados. Nginx conserva su resultado anterior de 0, no reescaneado en este registro |
| SQLite | Backup de 20 KiB, restauración aislada e integrity_check correctos; copia externa con SHA256 coincidente |
| Recuperación HTTPS tras cambio de IP | 04-12-2026; health correcto con validación de certificado |
| Despliegue 0.6.0 en EC2 | 04-12-2026; backend/frontend healthy, Nginx operativo, health 0.6.0 con TLS validado y los tres IDs activos coinciden con sus etiquetas locales latest |

Las 114 pruebas verifican comportamiento de software, no precisión
de phishing. Las muestras ficticias y dominios de catálogo son
regresión de casos conocidos, no evaluación estadística independiente.
La comparación de Trivy suma hallazgos por paquete/CVE, no CVE únicas.
El último recuento de backend/frontend es 78 (77 HIGH, 1 CRITICAL), frente a 86 en el registro anterior. Trivy actualizó su base durante el escaneo; no atribuir toda la diferencia a remediación. El hallazgo crítico sigue siendo CVE-2023-45853 en zlib1g, marcado will_not_fix y sin versión corregida indicada. No se presume ausencia de explotabilidad.
Ver [registro técnico](deployment-v0.6.md) para detalles y fechas.

## Investigación ML

V0.5 evaluó 2000 URLs históricas Phish360 (1000 por clase). El modelo
híbrido obtuvo F1 69,34 %, recall 86,60 % y FPR 63,20 %; no cumplió
las metas simultáneas. No se promueve ningún modelo. La API desplegada
funciona en modo heurístico; se conservan los 25 atributos lexical-v1
y resultados históricos. La heurística ampliada no hereda las métricas
de eficacia de versiones anteriores. Ver [investigación](ml-evaluation-v0.5.md).

## Riesgos residuales y alcance de la entrega

| Riesgo | Medidas existentes | Pendiente / tratamiento |
|---|---|---|
| Falsos negativos y positivos | Indicadores explicables; BAJO no garantiza seguridad | Evaluación independiente del nuevo heurístico; no usar para bloqueo automático |
| Catálogo parcial y cambios de dominios | Referencias versionadas; comparación por límite DNS | Revisar titularidad, dominios alternativos y mantenimiento |
| CVE de imágenes | Parches aplicados; usuarios no root en frontend/backend; no-new-privileges; acceso restringido | 53 HIGH backend, 24 HIGH y 1 CRITICAL frontend (04-12); Nginx 0 HIGH/CRITICAL en auditoría anterior. Revisar aplicabilidad y parches; no ocultar hallazgos |
| Disponibilidad de AWS Academy e IP dinámica | Recuperación SSH, procedimiento de reemisión TLS, respaldo externo | No prometer disponibilidad continua; comprobar lab/IP antes de defensa |
| Certificado de corta duración | Emisión y reemisión comprobadas | Vence 10-12-2026 19:02:55 UTC; renovación manual o reemisión para defensa |
| Privacidad e historial | Rutas y parámetros omitidos; sesión aislada; retención configurada | No introducir URLs con secretos; conservar respaldo privado; no equivale a autenticación empresarial |
| Exposición y carga | HTTPS, límites Nginx, API privada en red Docker | Confirmar reglas efectivas; no hay auditoría integral del host, pentest ni ensayo de carga representativo |

Se propone limitar esta entrega a demostración académica controlada;
no autoriza uso comercial ni acceso indiscriminado desde Internet.
La aceptación del alcance y de los riesgos corresponde al responsable
del proyecto. No se presume aprobación del profesor o de la institución.

## Continuidad y demostración

- AWS: comprobar IP pública actual y conectarse por SSH con la clave
  privada local. Mantener 22 y 443 limitados a IPs autorizadas.
  Configurar CYBERLENS_PUBLIC_HOST con la IP vigente y usar
  compose.yaml + compose.https.yaml. No publicar 8000/3000.
- Certificado: si cambió la IP, emitir para la nueva IP con Certbot
  standalone, perfil shortlived y nombre cyberlens-ip, conservando
  los volúmenes de certificados. Si no cambió, renovar antes de
  vencer usando el procedimiento documentado. Habilitar temporalmente
  80 para HTTP-01, cerrarlo aun si falla la emisión. Comprobar SAN,
  fechas, nginx -t, recargar y verificar /health sin -k.
  No se ha configurado renovación automática. Ver
  [registro de despliegue](deployment-v0.6.md).
- Defensa 17-12-2026: comprobar vigencia e IP el día anterior y
  antes de la presentación. El certificado del 04-12 no cubre esa fecha.
- Alternativa local: desde el repositorio, con Docker Desktop y
  Compose activos, ejecutar docker compose up -d --build --wait
  y abrir http://localhost:8080. Es una demo local HTTP, no TLS
  público. Prepararla y probarla antes de la defensa; no compartir
  la base de datos, claves ni modelos locales. No ejecutar down -v
  si se desea conservar el historial.
- Copia externa: respaldo del 02-12 verificado por SHA256 el 04-12;
  los datos posteriores no están incluidos. Conservar fuera del
  repositorio y seguir el procedimiento de restauración aislada.

## Proyección posterior a la entrega

Como etapa futura, se contempla registrar un dominio propio, configurar DNS,
HTTPS y alojamiento estable, revisar la seguridad antes de habilitar acceso
público y preparar la indexación en buscadores. No forma parte del alcance
de esta entrega ni implica que un dominio concreto esté disponible.

## Comprobaciones de cierre

- [x] Evidencias funcionales, catálogo y regresión del código candidato.
- [x] Recuperación TLS tras cambio de IP y respaldo externo verificado.
- [ ] Confirmar cierre efectivo del puerto 80.
- [x] Repetir 114 pruebas con versión 0.6.0 (19beba5).
- [x] Build y auditoría final de backend/frontend (278b25a); Nginx sin cambios. Identidad de las tres imágenes activas verificada contra etiquetas locales latest.
- [x] Confirmar health 0.6.0 vía HTTPS y servicios operativos.
- [ ] Confirmar análisis web con imágenes finales y persistencia tras recarga.
- [ ] Revisar y aceptar alcance académico restringido y riesgos residuales.
- [ ] Integrar y etiquetar versión final.
