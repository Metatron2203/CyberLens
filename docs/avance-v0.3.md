# Informe de avance V0.3 - Machine Learning experimental

## Estado tecnico
La V0.3 implementa extraccion de 25 caracteristicas lexicas, entrenamiento local de dos clasificadores, particiones por dominio, seleccion usando validacion y evaluacion final sobre holdout; comparacion con la linea base heuristica. La inferencia de un modelo local se expone por `/api/analyze` con campo `ml` y `/api/ml/status`. Las salidas ML se registran de forma opcional en SQLite; no se persisten URLs completas.

## Evidencias de calidad disponibles
- La suite automatizada consta de 35 pruebas y paso en el entorno de desarrollo de esta entrega; las pruebas de ML usan ejemplos artificiales exclusivamente para comprobar el codigo y el guardado/carga de modelos.
- Se conservaron las 25 pruebas de V0.2.1 (tras actualizar el numero de version) y se anadieron 10 mas.
- El usuario ya verifico en Windows que V0.2.1 compila con Next.js 15.5.29. El build V0.3 debe confirmarse en el mismo equipo (el registro de npm no respondio a la instalacion en el entorno de construccion del ZIP).

## Limitaciones que NO deben presentarse como logros alcanzados
- No hay dataset academico de URLs verificadas ni metricas reales incluidas en el ZIP.
- La calidad de fuentes y representatividad requieren evaluacion externa y revision de terminos de uso.
- Split por dominio es aproximado (sin Public Suffix List completa).
- Probabilidad del modelo NO calibrada; la clase "legitimo" de Tranco es solo un proxy.
- No hay seguimiento de redirecciones, DNS/TLS, inspeccion remota ni uso productivo.

## Como generar evidencia academica real
Ejecutar `train_ml_windows.ps1` con CSV etiquetados verificables o, previa lectura de licencias, feeds academicos; conservar archivo `.metrics.json` en repositorio de evidencia PRIVADO, sin copiar URLs peligrosas al informe. Documentar numero de muestras, fecha, clases, grupos y origen; comparar matrices de confusion con la linea base de CyberLens. Repetir evaluacion con conjunto externo temporal independiente en V0.4.
