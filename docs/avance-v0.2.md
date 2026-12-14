# CyberLens V0.2 - Avance tecnico

## Objetivo del avance
Transformar el prototipo V0.1 en un MVP demostrable que no solo calcule un puntaje, sino que conserve evidencia de los analisis y utilice un conjunto mas amplio de indicadores estructurales.

## Cambios implementados

### 1. Motor heuristico ampliado
Se anadieron senales de riesgo sin visitar la URL:
- HTTP sin cifrado de transporte.
- Uso de direccion IP.
- Usuario/contrasena antes de `@`.
- Punycode y posibles dominios visualmente enganosos.
- Exceso de subdominios.
- Varios guiones en el hostname.
- Acortadores conocidos.
- Puertos web no estandar.
- Longitud excesiva.
- Profundidad de la ruta.
- Cantidad elevada de parametros.
- Codificacion porcentual abundante.
- Terminos sensibles de acceso, verificacion y pagos.

El resultado sigue siendo heuristico y no se presenta como una certeza de phishing.

### 2. Persistencia con SQLite
Cada analisis exitoso se almacena localmente con:
- URL.
- Puntaje.
- Nivel de riesgo.
- Indicadores.
- Mensaje explicativo.
- Fecha y hora.

### 3. API de historial
Se incorporo:

`GET /api/history?limit=10`

Permite recuperar los analisis mas recientes para mostrarlos en el frontend.

### 4. Interfaz V0.2
La pagina principal ahora incluye:
- Resultado visual por nivel de riesgo.
- Barra de puntaje.
- Cantidad de senales encontradas.
- Severidad por indicador.
- Historial reciente persistente.
- Aviso explicito de que el MVP no visita la URL.

### 5. Pruebas
Se agregaron pruebas unitarias para comprobar:
- URL HTTPS simple.
- URL HTTP con IP y terminos sensibles.
- Punycode.
- Credenciales antes de `@`.
- Rechazo de protocolos distintos de HTTP/HTTPS.

## Decision de seguridad
La V0.2 continua sin hacer solicitudes a URLs introducidas por el usuario. Esto evita introducir prematuramente riesgos de SSRF. La consulta remota de DNS/TLS/HTML quedara para una fase posterior con validacion y aislamiento especificos.

## Proximo avance recomendado - V0.3
Implementar analisis de reputacion y dominio de forma controlada. Orden sugerido:
1. Normalizacion y extraccion robusta del dominio registrable.
2. Resolucion DNS con bloqueo de direcciones privadas/locales.
3. Consulta de antiguedad/metadatos del dominio mediante una fuente controlada.
4. Informacion basica del certificado TLS.
5. Dashboard con estadisticas del historial.

Esto prepara las features que despues pueden utilizarse para el modelo de Machine Learning.
