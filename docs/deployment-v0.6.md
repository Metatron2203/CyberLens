# CyberLens V0.6 — integración, despliegue y presentación visual

Registro cronológico de la etapa V0.6, desde los contenedores locales hasta EC2 y la identidad visual. Los apartados iniciales describen el estado histórico de cada avance, no la situación actual. El resultado consolidado está en la [entrega final de CyberLens](entrega-final.md).

Partimos de main V0.5.0 (84e8851). Docker Desktop 4.100.1,
Engine 29.9.3 y hello-world funcionales según el registro local.
El cambio de infraestructura aún no cambia el identificador de versión
de la aplicación. No se ha creado infraestructura AWS.

## Arquitectura

- Nginx escucha únicamente en 127.0.0.1:8080 del host; proxy a frontend:3000
  y a backend:8000 para /api/ y /health.
- Frontend Next.js 15.5.29: build standalone de varias etapas con Node 24.
  NEXT_PUBLIC_API_URL=/ se fija durante el build y permite URLs del mismo
  origen. El desarrollo sin Docker conserva localhost:8000.
- Backend Python 3.12: solo dependencias base y código app, sin ML opcional.
  Proceso sin privilegios de root, SQLite en volumen cyberlens_data.
- No se montan las carpetas locales de datos, modelos ni bases de datos.
  Los contextos de build usan listas de inclusión en .dockerignore.
- Compose espera los healthchecks de frontend y backend antes de Nginx.
  El bridge de Compose no implica aislamiento de salida a Internet.
- Las imágenes base usan etiquetas de versión, no digest inmutable.
  Revisar vulnerabilidades, versiones y pinning antes de publicar.

## Prueba local Windows

Desde la raíz del repo, con Docker Desktop operativo:

    docker compose config -q
    docker compose up -d --build
    docker compose ps
    Invoke-RestMethod http://localhost:8080/health
    Invoke-RestMethod http://localhost:8080/api/ml/status

Esperado: status ok, versión 0.5.0 y trained false. Abrir
http://localhost:8080 en el navegador. Probar solo una URL ficticia,
por ejemplo https://example.com/, y comprobar historial y sesión.

    docker compose logs --tail=80
    docker compose down

Down conserva el volumen. No utilizar down -v si se quiere conservar
el historial. La base SQLite de la demo Docker es nueva e independiente
de la base local del desarrollo. No copiar modelos ni datos a la imagen.

## Límites antes de AWS

HTTP y COOKIE_SECURE=false son exclusivamente para el entorno local.
No cambiar la exposición a 0.0.0.0 ni desplegar esta configuración
directamente en Internet. En V0.6 se debe preparar TLS, cookie Secure,
origen permitido, firewall, controles de abuso, backups y revisión
de logs. No se afirma que la heurística garantice seguridad de sitios.
Los modelos no se promueven debido a los resultados de Phish360.

## Validación local observada (6C)

El desarrollador confirmó en Windows, commit 09a9200: build de ambas
imágenes completado en 51,4 s, backend y frontend healthy, Nginx activo,
único puerto publicado 127.0.0.1:8080 y volumen SQLite creado.
GET /health devolvió ok/0.5.0 y GET /api/ml/status trained=false.
Se detectó un segundo archivo docker-compose.yml, propuesta histórica de
PostgreSQL; se archivó en docs/legacy-postgres.compose.yaml para dejar
compose.yaml como única configuración autodetectada. No se eliminan volúmenes.

### Resultado de cierre 6C (02-12-2026, registro del desarrollador)

- Commit 52f64b1: compose config -q sin advertencias.
- POST /api/analyze mediante Nginx con https://example.com/: 0/100,
  low, ML no disponible y aviso de que bajo no garantiza seguridad.
- GET /api/history con la cookie de sesión devolvió registro ID 1;
  sin cookie no devolvió registros. Tras compose down (sin -v) y
  compose up -d --wait, la misma sesión recuperó el ID 1 y su fecha.
- Backend UID/GID 10001 (cyberlens); frontend UID/GID 1000 (node).
  nginx -t correcto. /app del backend contiene solo app y requirements.txt
  según el listado superficial; no demuestra ausencia exhaustiva de secretos.
- Se observó texto UTF-8 mal interpretado en la salida de PowerShell;
  comprobar en navegador antes de entrega.
- Estas pruebas son evidencia local aportada por el desarrollador, no
  una auditoría integral ni una reejecución del revisor.

## Fase 6D — EC2 privado por túnel SSH (propuesta)

Primero reproducir el despliegue local en Linux, sin exposición web pública.
Crear una instancia Ubuntu Server 24.04 LTS x86_64, tipo t3.medium
(2 vCPU, 4 GiB) como punto inicial para compilar en servidor, EBS gp3
cifrado de 25 GiB. Ajustar tamaño y región según disponibilidad, créditos
y presupuesto. No asumir gratuidad; revisar EC2, EBS, IPv4 y créditos CPU.
Configurar alerta presupuestaria (no es un límite automático de gasto).

Security group: solo TCP 22 desde la IP pública actual del desarrollador
(/32 para IPv4); no abrir 80, 443, 8080, 3000 ni 8000 en esta fase.
Exigir IMDSv2, clave SSH privada fuera del repositorio y de los archivos
de aplicación. No copiar credenciales AWS ni claves al servidor.
Instalar Docker Engine y Compose desde la documentación oficial:
https://docs.docker.com/engine/install/ubuntu/
Usar sudo docker compose, sin conceder acceso al socket innecesariamente.
Clonar la rama de desarrollo mediante acceso de solo lectura si el
repositorio es privado. No copiar datasets, joblib ni base local.
Mantener compose.yaml con Nginx ligado a 127.0.0.1:8080.

Desde Windows, sustituir la ruta de la clave y el host de EC2:
    ssh -i "RUTA_CLAVE.pem" -N -L 127.0.0.1:8081:127.0.0.1:8080 ubuntu@HOST_EC2

Acceder a http://localhost:8081 por el túnel. No es aún HTTPS público;
el canal remoto viaja cifrado por SSH. Mantener la terminal del túnel
abierta durante la prueba. Antes de publicar, preparar HTTPS, cookies
Secure, límites de solicitudes, revisión de imágenes/dependencias,
control de acceso y backups. No crear recursos sin autorización del
titular ni afirmar que se han provisionado.

### Resultado parcial 6D — AWS Academy (02-12-2026)

Según la salida de terminal aportada por el desarrollador:
- Instancia académica Ubuntu 24.04.5 LTS x86_64, 2 vCPU, 3,7 GiB
  de RAM y 22 GB disponibles antes de instalar Docker.
- Docker Engine 29.10.1 y Compose 5.8.1; hello-world exitoso.
- Clon de la rama feature/aws-deployment-v0.6, commit b10b8bb.
- Build de frontend y backend terminado en 71,1 s; ambos healthy,
  Nginx activo y volumen nuevo cyberlens_cyberlens_data.
- Puertos 3000 y 8000 internos; único puerto publicado por Compose:
  127.0.0.1:8080.
- GET /health devuelve ok/0.5.0; GET /api/ml/status devuelve
  trained=false y texto en español correctamente codificado.
- No se ha comprobado aún el navegador mediante túnel SSH, el POST
  remoto, las reglas efectivas de AWS, IMDSv2, ni HTTPS público.
- Se evita publicar la IP temporal y la ruta privada de la clave.
  Los créditos y la duración de la instancia dependen del laboratorio.
  No se ha verificado acceso ni disponibilidad fuera de la sesión.
- Evidencia reportada, no ejecución independiente del revisor.

### Medición puntual de recursos EC2 (02-12-2026)

Registro aportado por el desarrollador mediante docker stats --no-stream,
free -h y df -h /:

| Servicio | CPU puntual | Memoria |
|---|---:|---:|
| Nginx | 0,00 % | 3,426 MiB |
| Frontend | 24,29 % | 42,68 MiB |
| Backend | 36,51 % | 51,89 MiB |
| Suma | 60,80 % | 97,996 MiB |

Host: 3,7 GiB RAM total, 766 MiB usados, 3,0 GiB disponibles;
sin swap. Disco raíz: 24 G, 4,1 G usados, 20 G disponibles (18 %).
La memoria de los tres contenedores equivale aproximadamente al 2,55 %
del límite mostrado de 3,742 GiB, compartido por los servicios.
La suma CPU no es una utilización normalizada de todo el host ni una
medición sostenida. No se ha ejecutado una prueba de carga ni se
puede inferir capacidad de usuarios simultáneos de esta muestra.
POST e historial por túnel SSH confirmados mediante PowerShell; revisión visual pendiente.

### Cierre funcional 6D — acceso remoto (02-12-2026)

Desde Windows PowerShell 5.1, a través de localhost:8081 y túnel SSH:
- GET /health: ok, cyberlens-api, versión 0.5.0.
- POST /api/analyze con https://example.com/: riesgo 0, low, aviso de
  que no garantiza seguridad, ML no disponible.
- GET /api/history con la misma sesión recuperó ID 1, fecha UTC
  2026-12-02T04:22:48.787318. Compatible con la base independiente de EC2.
- PowerShell 5.1 muestra mojibake en mensaje ML; curl en Ubuntu mostró
  acentos correctos. Revisión visual del navegador todavía pendiente.

Se confirma el recorrido funcional remoto privado. No equivale a un
servicio web público ni a una auditoría de seguridad. Fase 6E: revisar
restricciones de AWS Academy, reglas efectivas de entrada e IMDSv2,
plan de TLS, protección contra abuso, dependencias e imágenes antes de
exposición pública. No publicar el puerto 8080 directamente.

## Fase 6E — TLS por IP (AWS Academy)

El desarrollador confirma reglas de entrada iniciales y emisión exitosa
por Certbot 5.10.0, perfil shortlived, IP pública, 02-12-2026.
Vencimiento informado: 08-12-2026. No registrar IP, correo, claves ni
contenido de certificados en Git. La IP puede cambiar al reiniciar EC2.

El overlay compose.https.yaml sustituye la publicación 8080 por 443,
activa COOKIE_SECURE y fija ALLOWED_ORIGINS al origen HTTPS de la IP.
Los certificados se montan solo en Nginx, en modo lectura, usando live
y archive del linaje cyberlens-ip para conservar enlaces y renovaciones.
No se publica el puerto 80 de la aplicación. Certbot standalone podrá
utilizarlo temporalmente para renovación. TLS 1.2/1.3, cabeceras,
5 solicitudes/s por IP en API/health con burst 10, límite de 20
conexiones concurrentes por IP y cuerpo de 16 KiB. Estos límites son
iniciales, no resultados de pruebas de carga ni protección DDoS completa.

Desde EC2, con 80 y 443 cerrados en el grupo de seguridad:

    git pull --ff-only
    export CYBERLENS_PUBLIC_HOST=IP_CERTIFICADA
    dc_tls() { sudo env CYBERLENS_PUBLIC_HOST="$CYBERLENS_PUBLIC_HOST" docker compose -f compose.yaml -f compose.https.yaml "$@"; }
    dc_tls config -q
    dc_tls run --rm --no-deps nginx nginx -t
    dc_tls up -d --wait
    dc_tls ps
    dc_tls exec nginx nginx -t
    curl --fail --resolve "$CYBERLENS_PUBLIC_HOST:443:127.0.0.1" "https://$CYBERLENS_PUBLIC_HOST/health"

No usar curl -k. Si falla, mantener 443 cerrado y revisar logs.
El túnel anterior a 8080 deja de responder en modo TLS.
Rollback: con 443 cerrado, ejecutar sudo docker compose up -d --wait
sin overlay, nunca down -v. El volumen SQLite se conserva.

Si la prueba es correcta, autorizar 443 solo desde la IP del
desarrollador y verificar navegador, POST, historial, cookie Secure,
cabeceras y rate limiting antes de considerar exposición pública.

Renovación: abrir 80 temporalmente, comprobar IP vigente y ejecutar
Certbot renew --cert-name cyberlens-ip usando los mismos montajes,
y recargar Nginx (dc_tls exec nginx nginx -s reload) si se renovó.
Cerrar 80 tras validar. No hay renovación automática configurada.
Si cambia la IP, emitir un certificado para la nueva y ajustar el
origen HTTPS antes de usarla. No exponer una clave privada en Git.
Revisar https://letsencrypt.org/2026/03/11/shorter-certs-certbot y
https://docs.docker.com/reference/compose-file/merge/ .

Estado: emisión confirmada por el desarrollador; overlay y configuración
creados, ejecución y validación TLS pendientes. Aún no autorizado el
acceso abierto a Internet ni verificada la seguridad integral.

### Validación TLS en EC2 (02-12-2026)

Registro del desarrollador, commit be09182:
- Compose config -q y nginx -t (contenedor temporal y activo) correctos.
- Overlay iniciado; frontend/backend healthy; Nginx activo.
- Publicación única 0.0.0.0:443->443/tcp. El 80/tcp mostrado por la
  imagen de Nginx no es un puerto publicado en el host. Backend y
  frontend conservan sus puertos internos.
- curl --fail --resolve IP:443:127.0.0.1 https://IP/health sin -k
  devuelve ok/0.5.0: TLS, identidad IP y cadena aceptadas por curl
  desde EC2. No comprueba todavía alcance externo ni todos los
  protocolos/cifrados disponibles.
- Mensaje de entrada de Nginx sobre archivo de configuración solo
  lectura esperado; comprobación de sintaxis exitosa.
- Pendiente prueba desde Windows por HTTPS directo con regla 443
  limitada a IP autorizada, navegador, análisis, cookie Secure/HttpOnly,
  historial, cabeceras y rate limiting. Mantener 80 cerrado salvo
  validación/renovación y no autorizar acceso indiscriminado.
- Renovación automática, auditoría de seguridad y pruebas de carga
  pendientes. Evidencia aportada, no ejecución independiente.

### Validación HTTPS desde Windows (02-12-2026)

Salida aportada por el desarrollador:
- curl.exe --fail https://IP/health, sin -k: ok, cyberlens-api, 0.5.0.
- POST /api/analyze con https://example.com/: riesgo 0, low y aviso
  de que no garantiza seguridad. ML no disponible según planificación.
- GET /api/history con la misma sesión recuperó ID 2, fecha
  2026-12-02T05:04:58.964842.
- PowerShell GetCookies confirmó cyberlens_session, Secure=True,
  HttpOnly=True, Path=/. No se registró el valor de la cookie.
- Acceso directo HTTPS desde Windows confirmado, sin túnel para la API.
  No demuestra acceso desde otras redes ni verifica reglas efectivas
  del grupo de seguridad. El acceso debe seguir restringido.
- Persisten caracteres mal interpretados por PowerShell 5.1; la revisión
  visual del navegador sigue pendiente.

Pendientes: confirmar cabeceras, aislamiento de sesiones en HTTPS,
límites de solicitudes con una prueba breve y controlada, renovación,
revisión de dependencias/imágenes, backups y revisión visual. No se
afirma que el servicio esté preparado para exposición indiscriminada.

### Controles de seguridad HTTPS (02-12-2026)

Resultados aportados por el desarrollador:
- GET /health desde Windows: HTTP 200, Server: nginx sin versión,
  X-Content-Type-Options: nosniff, Referrer-Policy: no-referrer,
  X-Frame-Options: DENY.
- GET /api/history sin cookie desde Windows: [].
- Prueba breve en EC2 contra /health mediante curl, validando TLS,
  30 peticiones totales con hasta 6 procesos simultáneos:
  15 HTTP 200 y 15 HTTP 429; ninguna respuesta 5xx reportada.
  Confirma la aplicación del límite ante esa ráfaga, no el rendimiento
  máximo, capacidad multiusuario ni resistencia DDoS.
- Los errores posteriores de PowerShell corresponden a comandos Bash
  pegados en Windows; no invalidan la ejecución correcta en EC2.

Pendientes: prueba visual en navegador, auditoría de dependencias
e imágenes, renovación del certificado, backup/restauración, comprobación
de reglas efectivas de AWS y revisión previa a cualquier acceso público.
Mantener acceso HTTPS restringido a IP autorizada. Evidencia reportada,
no reejecutada de manera independiente.

## Auditoría inicial de imágenes y remediación candidata (02-12-2026)

Trivy 0.76.2, base de vulnerabilidades descargada el mismo día,
escaneo de tar exportados de las imágenes desplegadas, HIGH/CRITICAL:

| Imagen | SO HIGH | Lenguaje HIGH | CRITICAL | Total |
|---|---:|---:|---:|---:|
| Backend Debian 13.8 | 54 | 3 | 0 | 57 |
| Frontend Debian 12.15 | 38 | 1 | 1 | 40 |
| Nginx Alpine 3.24.4 | 10 | 0 | 0 | 10 |
| Total | 102 | 4 | 1 | 107 |

Son hallazgos paquete-CVE, no CVE únicas ni explotación demostrada.
Starlette 0.47.3: CVE-2025-62727, CVE-2026-48818, CVE-2026-54283;
última corrección indicada por el escáner 1.3.1. FastAPI 0.116.1
requiere una serie antigua de Starlette; candidato FastAPI 0.162.7,
sujeto a resolución de dependencias y regresión.
Frontend: tar 7.5.22 de npm global (CVE-2026-140252); no se requiere
npm en runtime standalone. CVE-2023-45853 en zlib1g Debian 12,
will_not_fix; Debian indica que contrib/minizip no se compila desde
ese paquete fuente (https://security-tracker.debian.org/tracker/CVE-2023-45853).
Verificar alcance; no ocultar el hallazgo. Nginx: 10 hallazgos en
libcrypto3, libssl3 y libxml2, con versiones corregidas indicadas.
También hay parches disponibles para libzstd1, PAM y zlib.
Gran parte de los demás hallazgos carece de versión corregida reportada.

Cambios candidatos: apt-get upgrade en imágenes Debian runtime;
FastAPI 0.162.7 y pip check; retirar npm/corepack/yarn globales solo
del runtime Node; Dockerfile de Nginx con apk upgrade. No cambiar
la lógica del analizador ni reemplazar los servicios activos hasta
reconstruir, reescanear y probar. No usar --ignore-unfixed.
Los cambios no se han construido ni ejecutado desde el revisor.
Mantener acceso restringido; no afirmar eliminación de vulnerabilidades.
Los tags base siguen siendo mutables; registrar digests y revisar
parches futuros. Conservar las imágenes previas como respaldo antes
de construir; no ejecutar down -v ni subir los tar/DB/claves a Git.

### Segundo escaneo (02-12-2026, candidato a57b811)

Build completo 37/37, 79,8 s; FastAPI 0.162.7, Starlette 1.10.0,
pip check sin incompatibilidades. Trivy 0.76.2, HIGH/CRITICAL,
mismas opciones y caché de DB, dos ejecuciones con igual resultado:

| Imagen | Antes | Después HIGH | Después CRITICAL | Después total |
|---|---:|---:|---:|---:|
| Backend | 57 | 53 | 0 | 53 |
| Frontend | 40 | 32 | 1 | 33 |
| Nginx | 10 | 0 | 0 | 0 |
| Total | 107 | 85 | 1 | 86 |

Reducción neta 21 hallazgos paquete-CVE (19,63 %). No son CVE únicas.
Dependencias Python y Node escaneadas: 0 HIGH/CRITICAL; Nginx: 0
HIGH/CRITICAL. Los 86 restantes corresponden a paquetes Debian, sin
versión corregida indicada en el informe. CVE-2023-45853 sigue
contabilizada como CRITICAL en zlib1g Bookworm; Debian Security Tracker
explica que contrib/minizip no se construye en ese paquete fuente de
Bookworm (https://security-tracker.debian.org/tracker/CVE-2023-45853).
No excluirla ni declarar ausencia de riesgo sin verificar inventario.
Persisten otros riesgos; no se ha auditado el host ni todas las severidades.

Imágenes nuevas construidas y escaneadas, no hay evidencia aún de
sustitución de los contenedores activos. Pendiente regresión funcional,
backup verificable y despliegue restringido, revisión de los riesgos
residuales y renovación TLS. No abrir 443 a todo Internet.
Evidencia aportada por el desarrollador, no reejecución del revisor.

### Regresión inicial del candidato (02-12-2026)

Prueba con TestClient en cyberlens-backend:latest, sin red, base
SQLite temporal en /tmp, COOKIE_SECURE=true y origen HTTPS de prueba.
Seis comprobaciones exitosas según salida del desarrollador:
health, análisis example.com con riesgo 0, cookie Secure/HttpOnly,
historial de una entrada, historial vacío sin sesión y rechazo 422
de una URL inválida. Starlette emitió una advertencia de deprecación
de httpx en TestClient; no hubo fallo. La suite completa de regresión
no se ha repetido aún y esta prueba no valida el frontend ni Nginx.

Siguiente paso: backup SQLite consistente usando sqlite3.Connection.backup
desde el backend activo, con origen de solo lectura, archivo privado
fuera de Git y verificación PRAGMA integrity_check sobre una copia
separada. Una copia en el mismo disco no protege contra pérdida de EC2;
conservar una copia autorizada fuera del laboratorio si es necesario.
No reemplazar la base activa para probar restauración. Después comprobar
nginx -t del candidato y actualizar con Compose --no-build --pull never
manteniendo HTTPS restringido. Verificar salud, análisis, sesión,
persistencia y cabeceras; conservar etiquetas pre-audit para rollback.
No ejecutar down -v. Riesgo residual y renovación TLS pendientes.

### Backup previo al despliegue (02-12-2026)

El desarrollador generó una copia consistente mediante sqlite3.backup
desde el backend activo, con origen de solo lectura, fuera del repositorio.
Archivo de 20 KiB, permisos 0600 y PRAGMA integrity_check = ok.
También ejecutó nginx -t sobre la imagen candidata mediante Compose:
sintaxis correcta y prueba exitosa. El mensaje sobre configuración
de solo lectura es esperado.

Pendiente: restauración aislada, copia externa autorizada, despliegue
de las imágenes auditadas sin reconstruir ni descargar otras imágenes,
comprobación de IDs de imagen activos y regresión completa. No borrar
el volumen SQLite ni las imágenes pre-audit. Mantener 443 restringido
y 80 cerrado. Backup e integridad comprobados según salida del
desarrollador; no se ha probado todavía recuperación ante pérdida de EC2.

### Restauración aislada y despliegue de remediación (02-12-2026)

El desarrollador restauró el respaldo SQLite en un contenedor
temporal sin red ni volumen de producción; integrity_check = ok.
Después ejecutó Compose up -d --wait --no-build --pull never:
tres servicios iniciados, frontend y backend healthy, Nginx activo
en 443, nginx -t correcto. FastAPI 0.162.7 y Starlette 1.10.0
confirmados dentro del backend activo. curl con validación TLS
desde EC2 devuelve status ok / API 0.5.0.
No se ha comprobado aún la identidad exacta de las tres imágenes
activas frente a los IDs auditados, ni la regresión completa posterior
al despliegue, ni continuidad de historial con sesión previa.
Conservar el respaldo privado y las etiquetas pre-audit.
Pendientes: copia externa autorizada, prueba visual HTTPS, regresión
completa, revisión del riesgo residual y procedimiento de renovación.
Mantener acceso restringido. Evidencia aportada por el desarrollador.

### Identidad de imágenes y presentación (02-12-2026)

El desarrollador confirmó que los IDs de los tres contenedores activos
coinciden con los tags candidatos locales escaneados. La captura de
pantalla muestra el frontend inicial cargado por HTTPS, textos con
acentos y el historial vacío de ese navegador. No demuestra aún POST
desde el navegador ni persistencia entre recargas.

Por solicitud del desarrollador se añadió un isotipo SVG inspirado en
el logo original (ojo y escudo, adaptación a fondo oscuro), usado en
cabecera y favicon; se sustituyó el distintivo técnico de versión por
«Motor para tu protección» y se incluyeron consejos de navegación en
el pie, conservando explícitamente que un riesgo bajo no garantiza
seguridad. Se simplificaron los textos de historial y el mensaje de
análisis complementario no disponible, sin modificar API ni detector.
La versión técnica sigue disponible en /health y documentación.
Estos cambios frontend requieren nuevo build, escaneo y revisión visual;
los resultados previos corresponden a las imágenes antes del branding.
No afirmar que el frontend nuevo está desplegado hasta comprobarlo.

### Escaneo y actualización del frontend (02-12-2026)

El desarrollador exportó cyberlens-frontend:latest a frontend-branding.tar
y ejecutó Trivy 0.76.2 con HIGH/CRITICAL: Debian 12.15, 33 hallazgos
(32 HIGH, 1 CRITICAL), sin hallazgos de esas severidades en los paquetes
Node escaneados. El recuento coincide con la auditoría anterior; permanece
CVE-2023-45853 y no se aplicaron exclusiones. Se ejecutó Compose up
para frontend sin build/pull ni dependencias, healthy, seguido de
nginx -t y recarga exitosa. El registro aportado comienza en docker save
y no incluye git pull/build; confirmar que la imagen activa contiene
el nuevo isotipo y los textos, y que el navegador los muestra.
No confundir igualdad del recuento con ausencia de vulnerabilidades.
Pendiente regresión completa y prueba funcional del navegador.

### Validación visual del branding (02-12-2026)

El desarrollador confirmó el archivo SVG en /app/public (767 bytes)
y HTTP 200 para /cyberlens-mark.svg mediante TLS validado desde EC2.
La captura del navegador muestra isotipo, favicon, nuevo distintivo,
historial y consejos de navegación, con acentos correctamente visibles.
Se confirma el branding en ejecución, no aún la prueba de análisis
desde el navegador ni la persistencia tras recargar. El escaneo previo
del frontend conserva 33 hallazgos Debian (32 HIGH, 1 CRITICAL).
Pendientes: suite completa en entorno separado, regresión web funcional,
continuidad TLS, respaldo externo y decisión documentada sobre riesgos
residuales. Mantener acceso restringido y PR en borrador.

### Regresión en Windows (02-12-2026)

El desarrollador actualizó el código a 1abfa77 y creó un entorno
Python 3.12 separado con requirements-ml.txt. FastAPI 0.162.7,
Starlette 1.10.0, NumPy 2.5.5 y joblib 1.5.2 instalados; pip check
sin incompatibilidades. Tres ejecuciones de unittest discover -s tests
-v: 104 descubiertas, 101 exitosas, 3 omitidas por PyArrow opcional,
0 fallos y 0 errores. Duraciones 19,425 s, 3,148 s y 3,156 s.
Advertencias de deprecación en TestClient/httpx y joblib/NumPy;
no impidieron las pruebas. El error cd backend se debe a que el
directorio actual ya era backend. No registrar como 104/104 hasta
instalar PyArrow en el entorno de pruebas y repetir. No instalar
dependencias de investigación en EC2 ni reentrenar los modelos
congelados. Evidencia aportada por el desarrollador.

### Regresión completa aprobada (02-12-2026)

El desarrollador reporta pip check sin incompatibilidades y ejecución
de unittest discover -s tests -v en Windows: 104 pruebas, 5,755 s,
OK sin fallos, errores ni omisiones. Las tres pruebas de lectura
Parquet/Phish360 anteriormente omitidas ahora pasan. Continúan avisos
de deprecación de TestClient/httpx y joblib/NumPy. No se atribuyen
métricas de detección a la cantidad de pruebas unitarias.
Pendientes: prueba funcional en navegador, continuidad TLS, copia
externa del respaldo, revisión de riesgo residual y cierre de versión.
La defensa académica está prevista para el 17-12-2026; se propone
congelar el alcance técnico antes del 05-12-2026 para preparar la defensa.
No se considera esta evidencia una autorización de exposición pública.

### Pruebas funcionales en navegador (02-12-2026)

Capturas aportadas por el desarrollador: example.com 0/100 BAJO;
IP reservada 192.0.2.10 sobre HTTP con /login 45/100 MEDIO
(HTTP +12, IP +26, términos sensibles +7); URL anidada de prueba
example.org a external.test 7/100 BAJO (término sensible +7,
URL anidada y destino externo informativos +0). Entrada invalid
rechazada con mensaje comprensible. Historial muestra los tres
análisis válidos con rutas y parámetros omitidos. No se acredita
recarga explícita por las capturas ni detección de phishing real.
Pendiente comprobar persistencia tras recarga y ampliar casos
legítimos con dominios públicos conocidos, sin cambiar los umbrales
para favorecer esos casos ni presentar una muestra pequeña como
validación estadística. No se ha confirmado aún copia externa.

### Casos legítimos complementarios (02-12-2026)

Puntajes reportados por el desarrollador tras analizar las diez URLs
propuestas en el navegador (no reejecutados por el revisor):

| URL de prueba | Puntaje /100 | Nivel |
|---|---:|---|
| https://www.solotodo.cl/ | 7 | BAJO |
| https://www.mercadolibre.cl/ | 0 | BAJO |
| https://store.steampowered.com/ | 7 | BAJO |
| https://www.bancoestado.cl/ | 6 | BAJO |
| https://portal.inacap.cl/ | 6 | BAJO |
| https://www.chileatiende.gob.cl/ | 12 | BAJO |
| https://www.solotodo.cl/login | 7 | BAJO |
| https://store.steampowered.com/login/?l=spanish&redir=&redir_ssl=1 | 7 | BAJO |
| https://www.mercadolibre.cl/tienda/mercado-libre | 0 | BAJO |
| https://nwm.bancoestado.cl/content/bancoestado-public/cl/es/home/home.html | 0 | BAJO |

Promedio 5,2; mínimo 0; máximo 12; tres casos con 0 puntos.
Umbrales del código: BAJO 0–24, MEDIO 25–54, ALTO 55–100.
Ningún caso cruzó el umbral de 25. Muestra de conveniencia con
dominios repetidos y sin casos positivos: no estima precisión, recall
ni FPR poblacional, ni acredita que todas las páginas estén libres
de amenazas o que las rutas respondan actualmente. No se visitan
las URLs durante el análisis. No se modificaron pesos o umbrales.
Los puntajes no identifican por sí solos qué reglas contribuyeron.
Pendiente: recarga del navegador, respaldo externo, continuidad TLS,
revisión de riesgos y cierre de versión. Acceso restringido.

### Caja negra exploratoria: imitaciones ficticias y redirecciones (02-12-2026)

Resultados comunicados por el desarrollador (sin captura de cada
entrada/indicador ni reproducción independiente):

| Caso | Puntaje | Nivel |
|---|---:|---|
| SoloTodo ficticio | 7 | BAJO |
| Mercado Libre ficticio | 0 | BAJO |
| Steam ficticio | 7 | BAJO |
| BancoEstado ficticio | 30 | MEDIO |
| INACAP ficticio | 7 | BAJO |
| ChileAtiende ficticio | 0 | BAJO |
| HTTP y términos sensibles | 19 | BAJO |
| Puerto no estándar | 53 | MEDIO |
| Subdominios | 19 | BAJO |
| Punycode | 33 | MEDIO |
| Caja negra A | 7 | BAJO |
| Caja negra B | 20 | BAJO |

12 casos artificiales, 202 puntos acumulados, media 16,83, rango
0–53, 9 BAJO, 3 MEDIO, 0 ALTO. Comparación descriptiva con los 10
casos legítimos reportados (media 5,2). No son muestras independientes
ni etiquetas de phishing confirmado; no inferir sensibilidad,
especificidad o eficacia poblacional. Las cajas negras reproducen
estructuras sintéticas, no la cadena real del caso histórico.

Revisión estática: KNOWN_BRANDS contiene bancoestado y mercadopago,
pero no solotodo, mercadolibre, steampowered, inacap ni chileatiende.
La sustitución LEET es limitada; no implementa distancia de edición
general. Los términos sensibles son principalmente ingleses y se
suman por categoría. Las señales de redirección externa/anidada tienen
peso cero por falta de calibración; se informa la señal, no se sigue
la cadena ni se visita el destino. Esto explica limitaciones de
cobertura, pero no permite atribuir cada puntaje sin indicadores.
Hay discrepancias a verificar: por ejemplo, el caso A propuesto
codificado tiene al menos cinco secuencias porcentuales (+8) y login
(+7) según el código, mientras el desarrollador reportó 7.
Reproducir con entradas exactas en el backend activo sin red ni datos
personales, registrar indicadores, y distinguir entrada original de
su representación redacted. No modificar reglas ni umbrales para
forzar resultados en la muestra exploratoria. Mantener detector
heurístico orientativo, acceso restringido y ML experimental.

### Candidato de cobertura de marcas (02-12-2026)

Por solicitud del desarrollador, se amplió el catálogo operativo a
54 entidades y 115 dominios de referencia únicos (versión 2026-12-02.1).
Archivo app/analyzer/brand_catalog.py: catálogo local versionado,
no base de reputación en vivo ni lista de sitios certificados.
Selección inicial basada en servicios habituales y referencias públicas,
incluidos CMF Educa (https://www.cmfchile.cl/educa/621/w3-article-27676.html),
SoloTodo (https://www.solotodo.cl/legal_information?tab=0),
ChileAtiende (https://www.chileatiende.gob.cl/),
INACAP (https://portal.inacap.cl/), Steam
(https://store.steampowered.com/), y sitios de las entidades.
No se ha comprobado exhaustivamente la titularidad, vigencia ni
todos los dominios regionales y alternativos; mantener revisión manual.

Coincidencia de etiquetas, segmentos unidos por guiones, alias,
sustituciones visuales y distancia de una edición (incluida
transposición adyacente) para alias de seis o más caracteres,
excepto nombres ambiguos. Se agregan términos españoles por
segmento. Se mantiene un máximo de una señal de marca por URL,
20 puntos por mención y 30 por imitación; sin cambios en los
umbrales. Una mención puede quedar en BAJO y seguir siendo una
advertencia. No se sigue ninguna URL ni se confirma reputación.
Las referencias se comparan por límite de etiqueta DNS, no por
sufijo arbitrario, y no desactivan otras señales estructurales.
No hay garantía de ausencia de falsos positivos, homógrafos
Unicode o imitaciones no contempladas.

Se preservan las constantes originales de lexical-v1 y las 25
características del ML. No se reentrenan ni promueven modelos.
La heurística sí cambió: sus métricas históricas corresponden a
la versión anterior, no al candidato nuevo. No atribuirle esos
resultados sin nueva evaluación independiente.

Diez métodos nuevos de unittest en tests/test_brand_catalog.py
(con subcasos para referencias y ejemplos reservados .test),
incluyen prueba de compatibilidad ML. Esperar 114 pruebas si
la suite anterior mantiene sus 104 métodos. Casos exploratorios
ya conocidos sirven como regresión, no como validación ciega.
Cambios incorporados en rama candidata, aún sin ejecutar suite,
reconstruir, reescanear ni desplegar. Reproducir discrepancias de
la línea base y evaluar casos legítimos/no relacionados nuevos;
mantener acceso restringido. No publicar todavía.

### Regresión del catálogo ampliado (02-12-2026)

El desarrollador actualizó Windows al commit 834fbbe y ejecutó
test_brand_catalog.py: 10/10 métodos correctos en 0,095 s.
Suite completa: 114/114 pruebas correctas en 4,561 s, sin omisiones
ni fallos. Continúan avisos de deprecación de TestClient/httpx
y joblib/NumPy. Las pruebas verifican los casos incluidos, no
demuestran precisión de detección en Internet ni titularidad de
todos los dominios de referencia. Pendiente build, escaneo y prueba
del backend actualizado en EC2, comparación con entradas exactas,
casos nuevos y revisión de falsos positivos. No recalibrar pesos
con los casos de regresión. Mantener acceso restringido.

### Construcción de catálogo y corrección de permisos (02-12-2026)

El desarrollador reprodujo los seis puntajes base en el backend
anterior y el caso A: 7 puntos, redirección anidada y externa
informativas. Corrección de la observación anterior: la entrada A
contiene cuatro secuencias porcentuales, no cinco; el peso de
codificación no se activa. Los resultados de esa línea base coinciden.

EC2 actualizada a cd03843, imagen previa etiquetada pre-catalog,
build correcto (13/13, 0,7 s, dependencias en caché).
Trivy 0.76.2 sobre backend-catalog.tar: 53 HIGH Debian, 0 CRITICAL,
0 HIGH/CRITICAL en paquetes Python escaneados; mismo total que la
auditoría anterior, sin versiones corregidas indicadas en esa tabla.
No equivale a ausencia de vulnerabilidades.
El nuevo contenedor quedó unhealthy y el import de brand_catalog.py
falló por PermissionError (Errno 13). nginx -t y recarga correctos
no prueban que el backend esté disponible.

Corrección ee7c98b: normalizar permisos de directorios a 0755 y
archivos a 0644 bajo /app/app durante build, conservar propiedad
root y USER 10001:10001; agregar import y análisis mínimo como
usuario runtime durante la construcción. No modificar permisos
del volumen SQLite ni ejecutar la aplicación como root.
Pendiente reconstrucción, smoke test aislado, nuevo escaneo,
despliegue healthy, verificación HTTPS y comparación de puntajes.
Si falla, recuperar imagen pre-catalog y conservar volumen.

### Permisos corregidos; verificar imagen activa (02-12-2026)

EC2 actualizada a 86825f3. Build 15/15 correcto (1,5 s);
normalización de permisos e import bajo USER no privilegiado
correctos. Import aislado sin red: versión de catálogo 2026-12-02.1,
54 marcas. Imagen exportada backend-catalog-fixed.tar; Trivy 0.76.2
reportó 53 HIGH Debian, 0 CRITICAL y 0 HIGH/CRITICAL Python.
Primer despliegue healthy en 5,9 s; nginx -t y reload correctos;
frontend healthy y health HTTPS status ok (versión API 0.5.0).
Al final del registro se ejecutó la secuencia de recuperación
pre-catalog y recreación del backend; healthy en 6,4 s.
Por ello no se acredita que el catálogo ampliado siga activo.
Restaurar la imagen corregida ya escaneada desde el tar local,
verificar catálogo y usuario en contenedor activo, health HTTPS
y comparar casos de regresión sin visitar las URLs. No modificar
ni eliminar el volumen SQLite. Pendiente respaldo externo,
continuidad TLS y cierre de versión.

### Comparación preliminar tras ampliación (02-12-2026)

El desarrollador comunicó 33/100 para cada uno de seis casos
ficticios anteriores: SoloTodo, Mercado Libre, Steam, BancoEstado,
INACAP y ChileAtiende. Línea base: 7, 0, 7, 30, 7, 0 respectivamente.
Media reportada 8,5 -> 33; casos que alcanzan 25 puntos 1/6 -> 6/6.
Resultado provisional: no se adjuntaron entradas exactas, indicadores
ni comprobación posterior del contenedor activo. Los seis puntajes
idénticos no concuerdan con los pesos del código revisado (30 por
imitación, 20 por mención y 7 por término sensible en ruta). Para las
seis entradas exactas de la prueba anterior se esperan, por lectura
del código, cinco resultados de 37 y uno de 27; no son resultados
ejecutados. Verificar versión, entradas e indicadores del motor y API
antes de cerrar la comparación. No alterar pesos para ajustar la
muestra. No interpretar casos artificiales de regresión como
sensibilidad de detección de phishing real.

### Comparación reproducida en contenedor activo (02-12-2026)

Evidencia del desarrollador: dc_tls exec backend, catálogo 2026-12-02.1.
Las entradas exactas de los seis casos reproducidos dan:

| Caso | Anterior | Actual | Señales nuevas/actuales |
|---|---:|---:|---|
| SoloTodo | 7 | 37 | Imitación +30, término sensible +7 |
| Mercado Libre | 0 | 37 | Imitación +30, término sensible +7 |
| Steam | 7 | 37 | Imitación +30, término sensible +7 |
| BancoEstado | 30 | 37 | Imitación +30, término sensible +7 |
| INACAP | 7 | 37 | Imitación +30, término sensible +7 |
| ChileAtiende | 0 | 27 | Mención +20, término sensible +7 |

Media 8,50 -> 35,33; casos con >=25 puntos 1/6 -> 6/6.
Se sustituyen los puntajes preliminares de 33 para esta comparación
del motor. La causa exacta de la discrepancia anterior en navegador
no está establecida; comprobar respuesta de API y presentación.
Ocho dominios de referencia (Amazon, AliExpress, Facebook, Falabella,
Banco de Chile, Santander, Entel, Starken) y example.org como control:
9/9 BAJO, 0 puntos, sin indicadores impresos. Health HTTPS ok, API
todavía 0.5.0. La importación y el análisis confirman el catálogo
activo; no se ha comprobado el ID exacto de imagen en este registro.
Las pruebas no son una evaluación independiente de detección:
las seis imitaciones son regresiones y las referencias forman parte
del catálogo. Pendiente comprobar API y persistencia en navegador,
casos nuevos fuera de los usados en desarrollo, copia externa,
continuidad TLS, riesgos residuales y cierre de versión.

### Recuperación de servicio tras cambio de IP (04-12-2026)

Tras reiniciar el laboratorio, la instancia conservó su clave SSH y
dirección privada, pero cambió la dirección IPv4 pública. El primer
intento de sustituir el certificado IP falló por timeout HTTP-01.
El desarrollador levantó un servidor temporal de prueba y lo detuvo.
El segundo intento de Certbot standalone, perfil shortlived y mismo
nombre de certificado cyberlens-ip, fue exitoso. OpenSSL confirmó SAN
para la nueva IP y vigencia hasta 10-12-2026 19:02:55 UTC.
Compose HTTPS arrancó los tres servicios; nginx -t y reload correctos.
curl con --resolve y validación TLS habilitada devolvió status ok,
API 0.5.0. No se publican direcciones IP ni claves en el repositorio.
Cerrar puerto 80 tras validación, conservar SSH/443 restringidos.
No se ha confirmado el cierre de 80 ni la renovación automática.
La defensa del 17-12-2026 requiere verificar la IP y renovar o emitir
un certificado vigente previamente; mantener demo local alternativa.
Pendientes: prueba API/navegador, copia externa, riesgos y cierre.

### Verificación web y respaldo externo (04-12-2026)

Captura del historial de navegador aportada por el desarrollador:
Amazon 0 BAJO, imitación ficticia SoloTodo 37 MEDIO e imitación
ficticia ChileAtiende 27 MEDIO. Coinciden con los resultados directos
del motor. No se confirma explícitamente recarga F5 ni se explica
la discrepancia preliminar de 33 puntos; no usar esos valores.
SCP desde Windows: copia del respaldo SQLite del 02-12-2026, 20 KiB,
en directorio privado fuera del repositorio. SHA256 calculado en
EC2 y Windows coincide (diferencia de mayúsculas sin significado).
La restauración aislada fue comprobada anteriormente. Este respaldo
no incluye los análisis posteriores a su creación. No incluir
archivos SQLite, claves, rutas privadas ni datos de sesión en Git.

### Candidato de entrega 0.6.0

Actualizados los metadatos de versión FastAPI, health, prueba API,
package.json y las dos entradas raíz del lockfile; no se cambian
dependencias ni reglas de detección. Pendiente repetir suite,
builds, auditoría de las imágenes finales y health 0.6.0.
El cierre y las limitaciones se resumen en entrega-final.md.

### Regresión de versión 0.6.0 (04-12-2026)

Registro PowerShell aportado por el desarrollador: actualización
fast-forward a 19beba5, suite completa de 114 pruebas en 7,623 s,
OK sin fallos ni omisiones. Test de health con versión 0.6.0
aprobado. Avisos de deprecación Starlette/httpx y joblib/NumPy
persisten; no se cambian dependencias por estos avisos. Falta
reconstruir y escanear imágenes de la versión numerada, comprobar
servicio HTTPS activo y completar puerta de entrega.

### Build y auditoría de imágenes 0.6.0 (04-12-2026)

EC2 actualizada a 278b25a; imágenes anteriores etiquetadas pre-v060.
Build 32/32 en 59,1 s, npm ci, Next.js build y prueba de importación
del backend correctos. Exportaciones backend-v060.tar y frontend-v060.tar.
Trivy 0.76.2 actualizó su base de vulnerabilidades. Backend Debian 13.8:
53 HIGH, 0 CRITICAL, 0 HIGH/CRITICAL Python. Frontend Debian 12.15:
24 HIGH, 1 CRITICAL, 0 HIGH/CRITICAL Node. Hallazgo crítico
CVE-2023-45853 (zlib1g), will_not_fix, sin versión corregida indicada.
No se reescaneó Nginx en este registro (último resultado conocido 0).
Suma de backend/frontend 78 frente a 86 anterior y 107 inicial
incluyendo Nginx; recuento por paquete/CVE, bases de vulnerabilidades
de fechas distintas, no atribuir toda la diferencia a parches.
Las etapas de actualización de paquetes del sistema usaron caché.
No acredita ausencia de vulnerabilidades ni aptitud para producción.
Pendiente desplegar imágenes ya auditadas, verificar identidad,
versión API, resultados web, recarga y restricciones de entrada.

### Despliegue de versión 0.6.0 (04-12-2026)

El desarrollador ejecutó Compose HTTPS sin reconstrucción ni pull,
con espera de servicios (7,2 s). Backend/frontend healthy; Nginx
activo, configuración válida y reload correcto. Health HTTPS con
--resolve a loopback y verificación TLS habilitada devolvió status
ok, service cyberlens-api, version 0.6.0. Los IDs de imagen de los
tres contenedores coincidieron con sus respectivas etiquetas latest
locales (backend, frontend, nginx: OK). No se compararon hashes
independientes de los archivos tar en este paso. No se publican
puertos de backend ni frontend en el host; sólo TCP 443 por Nginx
según compose ps. Esto no verifica las reglas efectivas de AWS.
Pendiente confirmar análisis y recarga web en la versión final,
cierre de la regla temporal 80, acceso restringido y aceptación
de riesgos residuales antes de integración y etiquetado.
