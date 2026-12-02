# V0.6 — contenedores locales (6A / 6B)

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

Pendiente: análisis POST real con URL ficticia, aislamiento de sesión,
persistencia tras recrear contenedores, privilegios efectivos y ausencia
de archivos locales sensibles en los contenedores. Estas pruebas se realizan
por el desarrollador; no se ha ejecutado Docker desde el entorno de revisión.
