# CyberLens V0.7 - Centro de administracion y evaluacion

**Revision local del 13 de diciembre de 2026. Sin publicacion ni despliegue.** Rama `feature/evaluation-center` de [Metatron2203/CyberLens](https://github.com/Metatron2203/CyberLens/tree/feature/evaluation-center). La copia de pruebas corresponde a 8a7c0b2 con V0.7 y la separacion de roles ya aplicadas.

## 1. Correcciones del 13/12/2026

La base de esta revision es el indice de CyberLens-v07-test en feature/evaluation-center, con los 18 cambios de V0.7 ya preparados. El parche CyberLens-v07-final.patch se aplica una sola vez sobre esa version, desde la raiz del proyecto. No combinarlo con los parches historicos descritos mas adelante.

1. Comprobar la rama y el estado con `git status -sb`. Conservar los cambios preparados.
2. Verificar con `git apply --check ../CyberLens-v07-final.patch` y aplicar con `git apply ../CyberLens-v07-final.patch`. Adaptar solo la ruta del parche si se guarda en otra carpeta.
3. Revisar con `git diff --check`. Para revertir exclusivamente este ajuste sin cambios posteriores, comprobar con `git apply -R --check ../CyberLens-v07-final.patch` antes de usar `git apply -R ../CyberLens-v07-final.patch`.

### Gestion de claves

OWNER autoriza cada operacion con su clave actual. La accion establecer exige una clave nueva y su confirmacion para un docente. La accion cambiar corresponde a la propia cuenta. Los limites son de 16 a 128 caracteres para OWNER y de 8 a 128 para EVALUATOR. No se recortan espacios de las credenciales. La generacion aleatoria es una accion independiente. Los cambios revocan las sesiones del destinatario. El estado de activacion y los limites de acceso se conservan. La actualizacion periodica mantiene los formularios ante fallos transitorios. La expiracion de sesion cierra el panel.

### Diagnostico del acceso de prof1

La version anterior generaba una clave aleatoria de 32 caracteres al restablecer y podia ignorar una clave suministrada en esa accion. La interfaz anterior solo permitia generar. El hash Argon2id admitio la clave exacta en pruebas aisladas. Se reprodujo HTTP 401 con un espacio adicional y con una cuenta inactiva, aun despues de un restablecimiento correcto. Ambos casos dejaban el mismo evento de rechazo. Cinco fallos generaron bloqueo HTTP 429 en el siguiente intento, sin registrar otro rechazo. No se pudo identificar la causa individual del incidente a partir de ese evento. La nueva auditoria distingue la cuenta inactiva de las credenciales invalidas sin registrar secretos.

### Validacion de la revision

- Regresion inicial de 128 pruebas en 24,628 s. Suite ampliada de 133 pruebas en 48,114 s, sin fallos ni omisiones.
- Cinco pruebas adicionales para asignacion directa, validacion, autorizacion, longitudes minimas y cuentas inactivas o bloqueadas.
- Compilacion Next.js y configuracion de Compose verificadas. El acceso local a Docker y al bloqueo de Buildx fue denegado. Las imagenes requieren reconstruccion.
- HTTPS aislado con certificado temporal verificado, Uvicorn, HTML compilado de /admin y ocho recursos estaticos. Se probaron los cuatro inicios y cierres de sesion, el cambio de las tres claves y la prohibicion de desactivar al propietario. Esta prueba no incluye Nginx ni interaccion visual en navegador. Edge se cerro al iniciar y el navegador integrado no pudo conectarse a la instancia aislada.

## 2. Ajuste de permisos

| Capacidad | OWNER - admin | EVALUATOR - prof1, prof2, prof3 |
|---|---|---|
| Consultar todas las secciones, auditoria, metricas y evidencias | Si | Si |
| Evaluar enlaces y cambiar contrasena propia | Si | Si |
| Activar, desactivar y restablecer claves de docentes | Si | No |
| Administrar la cuenta admin | Solo su titular, sin autodesactivacion | No |

Se mantienen las cuatro identidades fijas y el alta inicial local. No existe edicion de roles ni alta arbitraria desde el panel. FastAPI obtiene el actor de la sesion y el rol de SQLite en la misma transaccion que aplica el cambio. El endpoint de cuentas devuelve HTTP 403 y registra el rechazo si se intenta gestionar otra cuenta sin permisos, cambiar privilegios o enviar campos adicionales. El evaluador solo recibe su ficha en la lista de cuentas. La auditoria sigue visible. La autorizacion se comprueba incluso con una solicitud directa.

### Migracion

Requiere SQLite 3.31 o posterior tanto en la imagen nueva como en la de reversion. Al arrancar, PRAGMA table_xinfo detecta si falta la columna virtual role y ALTER TABLE la agrega una sola vez. El nombre admin determina OWNER y las demas identidades autorizadas reciben EVALUATOR. No se reescriben contrasenas ni estados, sesiones o analisis. Comprobar antes que admin este activo si se migra una instalacion anterior. Un admin previamente desactivado se conserva desactivado. No repetir el alta. Al revertir a 07f06ef se recuperan los permisos amplios de los profesores, por lo que se deben desactivar sus cuentas antes de esa reversion y conservar el acceso restringido.

## 3. Parches historicos de V0.7

Estos pasos solo corresponden a instalaciones anteriores. Omitirlos en CyberLens-v07-test.

Elegir un solo archivo. CyberLens-v0.7.patch integra V0.7 completa desde 19beba5. Si ya se aplico V0.7 inicial (07f06ef), sustituir el nombre en los comandos de aplicacion y reversion por CyberLens-v0.7-roles.patch, que solo contiene este ajuste.

En una copia limpia de la rama indicada, con el parche en el directorio superior, ejecutar en orden y detenerse ante cualquier error. Si el servidor tiene configuracion propia, mantenerla fuera de esta operacion. No aplicar sobre EC2 directamente.

```sh
git status --short --branch
git branch --show-current
git apply --check ../CyberLens-v0.7.patch
git apply --index ../CyberLens-v0.7.patch
git diff --cached --check
git diff --cached --stat
```

## 4. Archivos y alcance

| Archivos | Finalidad |
|---|---|
| backend/app/administration.py, backend/app/main.py | Rutas privadas, sesiones, alta inicial, auditoria, agregados, API 0.7.0 |
| backend/app/evidence.json | Objetivos literales del Informe final apartado 5.3.1–2 y 21 senales extraidas del codigo. Actualizar al cambiar reglas |
| backend/requirements.txt | cryptography 50.0.2 para Argon2id |
| backend/tests/test_administration.py, backend/tests/test_api.py | Catorce pruebas nuevas y expectativa de version |
| frontend/app/admin/page.tsx, frontend/app/admin/center.css | Acceso, navegacion, resumen y once secciones adicionales |
| frontend/package.json, frontend/package-lock.json | Version 0.7.0 |
| compose.https.yaml, nginx/https.conf | Certificado de cyberlens.app y archivo de renovaciones |
| compose.metrics.yaml, ops/collect.py | Montaje opcional de solo lectura y muestreo Linux |
| ops/cyberlens-docker.service, ops/cyberlens-metrics.service, ops/cyberlens-metrics.timer | Exportador fijo separado, recolector con usuario dinamico y temporizador |
| docs/evaluation-center.md | Esta guia |

## 5. Arquitectura y limites

```mermaid
flowchart TD
  A[Navegador autorizado] --> B[DNS cyberlens.app]
  B --> C
  subgraph EC2
    subgraph Compose
      C[Nginx HTTPS 443] --> D[Next.js / y /admin]
      C --> E[FastAPI /api y /health]
      E --> F[Motor heurístico]
      E --> G[SQLite en cyberlens_data]
    end
    H[Exportador Docker fijo] --> I[Recolector Linux]
    I --> J[JSON de solo lectura]
    J --> E
  end
```

El inicio publico sigue disponible dentro de la red autorizada. La pantalla de acceso se entrega como pagina estatica. Los datos administrativos se autorizan en cada solicitud. La demostracion usa analyze_url directamente, sin persistir la entrada, activar ML ni ejecutar la depuracion del historial publico. No se modificaron las reglas. El arranque conserva la rutina anterior prepare_database, que ya podia redactar URLs heredadas. La migracion administrativa es aditiva.

```mermaid
erDiagram
  ADMIN_ACCOUNTS ||--o{ ADMIN_SESSIONS : mantiene
  ADMIN_ACCOUNTS {
    text name PK
    text phc
    integer active
    text role "virtual"
  }
  ADMIN_SESSIONS {
    text id PK
    text name FK
    integer expires
  }
  ADMIN_EVENTS {
    integer at
    text actor
    text action
    text target
  }
  ANALYSIS_RECORDS {
    integer id PK
    text risk_level
    integer risk_score
    datetime created_at
  }
```

Modelo parcial de analisis. La auditoria usa nombres logicos para admitir rechazos desconocidos y altas locales. La interfaz muestra los ultimos 50 eventos. El agregado agrupa por nivel de riesgo y no devuelve filas individuales.

### Casos de uso UML

```plantuml
@startuml
left to right direction
actor Visitante
actor "Usuario del panel" as Admin
actor "OWNER" as Owner
actor "EVALUATOR" as Evaluator
Admin <|-- Owner
Admin <|-- Evaluator
rectangle CyberLens {
  Visitante --> (Analizar enlace)
  Visitante --> (Consultar historial propio)
  Admin --> (Iniciar sesión)
  Admin --> (Consultar métricas y evidencias)
  Admin --> (Evaluar sin guardar)
  Admin --> (Consultar auditoría)
  Admin --> (Cambiar contraseña propia)
  Owner --> (Gestionar cuentas)
  (Gestionar cuentas) ..> (Confirmar contraseña) : <<include>>
  Admin --> (Cerrar sesión)
}
@enduml
```

## 6. Operacion y seguridad

- POST /api/admin/login exige origen HTTPS permitido y cabecera X-CSRF de inicio. Tras el acceso, GET /api/admin/overview entrega el token CSRF derivado de la sesion y GET /api/admin/evidence entrega catalogo, indicadores y objetivos. POST /api/admin/evaluate, /accounts y /logout bajo el mismo prefijo exigen sesion, origen y token. No almacenar respuestas en cache.
- Argon2id con 64 MiB, tres iteraciones, una via y sal aleatoria. Cookie __Host-cyberlens_admin, Secure, HttpOnly, SameSite Strict, caducidad absoluta de una hora. SQLite conserva solo el resumen del token. Cinco fallos por usuario o veinte globales en cinco minutos bloquean el acceso temporalmente. La reconfirmacion tambien limita intentos. El bloqueo global puede afectar a la comision.
- Solo OWNER puede gestionar las cuentas de docentes. Se impide la autodesactivacion, se serializan las escrituras y no hay borrado de cuentas. Los cambios revocan sesiones. Una clave generada desde el panel se muestra durante 60 segundos, sigue valida hasta cambiarla y no se fuerza su rotacion. Entregarla en privado. Tras la defensa, desactivar prof1, prof2 y prof3 desde admin y rotar la clave de admin.
- La consola actualiza cada 15 segundos. La latencia corresponde al recorrido del navegador al resumen. El host se muestrea cada 30 segundos. A los 90 segundos se descartan las muestras. TLS se verifica contra el Nginx local con SNI cyberlens.app. DNS solo prueba resolucion. La ausencia de datos puede significar error o recolector inactivo. Nginx expone estado de proceso, los otros dos contenedores usan healthchecks. Se esperan nombres cyberlens-SERVICIO-1.
- El unico proceso que necesita permiso Docker es la unidad de exportacion fija del host. El cliente Docker local tiene privilegios elevados. Proteger las unidades con propietario root, sin edicion por la aplicacion. El recolector separado no recibe parametros ni accede al socket. FastAPI conserva UID 10001. No hay acceso administrativo al host desde la interfaz.

## 7. Validacion local del 12/12/2026

| Comprobacion | Resultado |
|---|---|
| python -m unittest discover -v -s tests desde backend | 123/123 anteriores en 17,510 s. Suite ampliada 128/128 en 19,906 s sin omisiones |
| Cinco pruebas de roles | Migracion repetida desde esquema previo, acceso de los tres docentes, escalamiento rechazado con 403 y sesiones ajenas intactas, cambio propio y control OWNER |
| Seguridad y privacidad | Alta unica, hashes, autorizacion, origen, cookie, CSRF, cierre, caducidad, limite, desactivacion, ultimo administrador, cambios, revocacion, agregados y muestra vencida |
| Next.js 15.5.29 y TypeScript | Build correcto de / y /admin. Dependencias locales reutilizadas porque npm ci sin red no encontro yallist |
| Docker Compose con HTTPS y metricas | config -q correcto. Python compilo el recolector |
| Antes del ajuste de roles - TestClient, 100 GET autenticados consecutivos a overview | Mediana 5,25 ms, p95 6,11 ms, cero fallos. SQLite temporal sin analisis. Sin red, concurrencia ni contenedores |

La suite uso Python 3.12, el entorno de regresion disponible y cryptography local. Advertencias de obsolescencia en TestClient/httpx y Node. No se verificaron instalacion limpia, navegador interactivo, imagenes, systemd en Linux, TLS real, carga concurrente ni EC2. Docker Desktop no respondio. Mantener pendiente la validacion de usabilidad.

[Expediente historico](https://github.com/Metatron2203/CyberLens/blob/8a7c0b2be64fcf4eb4260a4b96d0c658b3fe3828/docs/entrega-final.md) - [ML](https://github.com/Metatron2203/CyberLens/blob/8a7c0b2be64fcf4eb4260a4b96d0c658b3fe3828/docs/ml-evaluation-v0.5.md). El 04/12 se registraron 53 HIGH en backend, 24 HIGH y 1 CRITICAL en frontend, CVE-2023-45853 en zlib1g. Nginx no se reescaneo ese dia. Repetir Trivy y revisar aplicabilidad antes de autorizar V0.7. El rendimiento historico de phishing no se transfiere a la heuristica actual. Los objetivos 5 y 6 requieren validacion adicional.

## 8. Despliegue manual posterior a la revision

1. Ensayar primero en un entorno aislado. Conservar las reglas de acceso academico de EC2, solo HTTPS 443 para usuarios autorizados. Comparar el Nginx y Compose efectivos con los del parche. Preservar cualquier ajuste del host, el dominio, la renovacion, /etc/letsencrypt/live/cyberlens.app/ y /etc/letsencrypt/archive/cyberlens.app/. No reemplazar archivos efectivos a ciegas. Confirmar CYBERLENS_PUBLIC_HOST=cyberlens.app y el proyecto Compose cyberlens con su volumen existente.
2. Registrar IDs de imagenes activas, etiquetarlas para rollback y guardar configuracion efectiva en ubicacion privada. Realizar copia consistente con sqlite3.backup de la base actual, comprobar integrity_check y restauracion en una copia aislada. Detenerse si no se identifica el volumen o si falla el respaldo.
3. Para metricas opcionales, instalar ops/collect.py en /opt/cyberlens-metrics/ y las tres unidades en /etc/systemd/system/, propiedad de root y sin permisos de escritura para terceros. Validar con systemd-analyze verify, ejecutar systemctl daemon-reload y systemctl enable --now cyberlens-metrics.timer. Comprobar /run/cyberlens/status.json, legibilidad por UID 10001 y renovacion de la muestra antes del montaje. Si se omite este paso, retirar solo el argumento -f compose.metrics.yaml de los ejemplos.
4. Validar configuracion, construir en entorno limpio, ejecutar pruebas y escanear las tres imagenes antes de sustituir servicios. Los siguientes comandos son para una ventana autorizada.

```sh
export CYBERLENS_PUBLIC_HOST=cyberlens.app
dc() { docker compose -p cyberlens -f compose.yaml -f compose.https.yaml -f compose.metrics.yaml "$@"; }
dc config -q
dc build backend frontend
# Tras aprobar escaneos y respaldo
dc up -d --no-build backend frontend
dc ps
dc up -d --no-build nginx
dc exec nginx nginx -t
dc exec nginx nginx -s reload
```

5. Solo en el primer alta, ejecutar `dc exec backend python -m app.administration` en una terminal privada sin grabacion, redirecciones ni capturas. Solicita la clave del propietario sin mostrarla en pantalla y rechaza reinicializaciones. Las claves iniciales aleatorias de profesores no se imprimen. Configurarlas en Cuentas antes de distribuirlas por un canal privado. Nunca incluirlas en el repositorio o en el informe.
6. Verificar HTTPS desde una red autorizada, /health 0.7.0, / sin registro, /admin en movil y escritorio, los cuatro accesos, cierre, 401 sin cookie, revocacion, muestras y conteos. Confirmar persistencia y que el ML permanezca inactivo. Revisar permisos de archivos al instalar desde Windows y conservar finales LF en Linux.

## 9. Reversion del despliegue

Si fallan TLS, autenticacion, analisis o persistencia, restringir el trafico y conservar los registros. Revocar sesiones administrativas antes de una futura reactivacion. Recuperar la configuracion efectiva anterior con el certificado del dominio, quitar el override opcional y volver a etiquetar las imagenes previas con los nombres originales. Con el mismo proyecto y volumen ejecutar `docker compose -p cyberlens -f compose.yaml -f compose.https.yaml up -d --no-build --force-recreate`. Validar Nginx, /health, analisis y conteos. Deshabilitar el temporizador si ya no se usa. Las tablas aditivas pueden permanecer. No recrear el volumen ni restaurar automaticamente una copia antigua sobre datos nuevos. Ante corrupcion, probar la recuperacion por separado y conciliar las escrituras posteriores antes de cualquier sustitucion.

Para retirar unicamente el parche en una copia de trabajo sin cambios adicionales, comprobar primero `git apply --reverse --check ../CyberLens-v0.7.patch` y luego ejecutar `git apply --reverse --index ../CyberLens-v0.7.patch`.
