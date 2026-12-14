# CyberLens: estado de las entregas

- **V0.2.1 - entregada**: backend, heuristica, SQLite, privacidad por sesion y 25 pruebas; frontend compilado en Windows el 10-11-2026 segun el registro del desarrollador.
- **V0.3 - entregada academicamente**: 25 caracteristicas lexicas, entrenamiento supervisado (Regresion Logistica vs Random Forest), separacion aproximada por dominio, metricas precision/recall/F1 y matriz de confusion para validacion y test, comparacion heuristica, inferencia opcional en API/Next.js y 35 pruebas. **No incluye un modelo entrenado y validado con datos reales**.
- **V0.4 - integrada en main**: inspeccion textual de URLs anidadas y destinos externos con indicadores informativos de +0 puntos. 44 pruebas de backend confirmadas. Sin navegacion ni DNS.
- **V0.5 - integrada en main (84e8851)**: auditoria, comparacion de datasets, laboratorio sintetico, entrenamiento hibrido, umbral de desarrollo y consenso experimental. 104/104 pruebas de backend confirmadas en Windows; comparacion externa historica Phish360 de 2000 grupos completada. Ningun modelo cumple las metas simultaneas: no promover ML ni consenso como detectores validados. Ver [resultados y limitaciones](ml-evaluation-v0.5.md). Instalacion limpia, build frontend y npm audit (0 hallazgos) confirmados en Windows tras corregir PostCSS. Version 0.5.0 verificada: 104 pruebas y build correctos. PR #2 fusionado.
- **V0.6 - integracion y despliegue**: Docker/Compose, EC2, TLS, limites Nginx, catalogo ampliado, auditoria y recuperacion SQLite. Incluye la identidad visual de CyberLens y las comprobaciones de infraestructura. Ver [registro](deployment-v0.6.md).
- **CyberLens - entrega final**: consolidacion de la evidencia, 114/114 pruebas aprobadas, respaldo externo verificado y despliegue operativo. Ver [expediente de entrega](entrega-final.md) para el estado de cierre y los riesgos residuales.
- **Trabajo futuro, fuera del alcance de entrega**: dominio propio, alojamiento estable, DNS, indexacion y revision previa al acceso publico; validacion independiente de eficacia, mantenimiento del catalogo, monitoreo y pruebas de carga representativas, revision de CVE residuales y continuidad de infraestructura. No promover ML sin evidencia.

## Principios y limites

- Un indicador de redireccion no prueba phishing; muchas redirecciones a dominios externos son legitimas.
- El motor **no sigue ni abre** las URLs proporcionadas y no garantiza detectar redirecciones efectivas del servidor.
- El puntaje heuristico **no es una probabilidad**. Un resultado BAJO no certifica seguridad.
- No se deben presentar metricas de datasets sinteticos como rendimiento real en Internet; el ML sigue siendo experimental.
