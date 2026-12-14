# CyberLens V0.5 - protocolo de evaluacion ML

**Estado:** fase de preparacion y auditoria de datos, no resultados validados.

## Objetivo

Comparar Regresion Logistica, Random Forest y la heuristica de CyberLens
con un experimento reproducible. Evaluar por clase (precision, recall, F1, TN/FP/FN/TP)
y documentar procedencia, fechas, sesgos y limites. El porcentaje de prediccion
del modelo **no es una garantia ni una probabilidad calibrada de phishing**.

## Fuentes y permisos

- **OpenPhish Academic Use:** https://www.openphish.com/academic_use.html
- **Condiciones OpenPhish:** https://www.openphish.com/terms.html
- **OpenPhish Community Feed:** https://openphish.com/phishing_feeds.html
- **Tranco:** https://tranco-list.eu/
- **PhishTank (alternativa):** https://phishtank.org/developer_info.php

**No descargar ni redistribuir datos antes de revisar los permisos.**
El uso de OpenPhish esta sujeto a terminos de investigacion no comercial y
restricciones de distribucion. No publicar URLs de phishing, tokens ni modelos
derivados de datos con licencias restrictivas sin verificar autorizacion.

**Nota sobre etiquetas:** que un dominio este en Tranco solo refleja
popularidad relativa; NO verifica que el sitio o cada URL sea seguro.
La comparacion "phishing de feed" vs "portadas de Tranco" puede separar
las clases por procedencia y estructura, en vez de aprender phishing.

## Procedimiento Windows

1. Actualizar desde GitHub la rama feature/ml-dataset-audit-v0.5.
2. Activar el entorno Python local ya instalado en backend.
3. Ejecutar las pruebas:
   
   PowerShell:
   
       cd backend
       .\.venv\Scripts\python.exe -m unittest discover -s tests -v
       cd ..

4. Recomendado: preparar archivos locales bajo backend/data/ (carpeta
   ignorada en Git) con un CSV por clase, encabezado exacto url.
   Documentar en privado origen, fecha de obtencion, definicion de
   etiqueta, tamano, errores observados y condiciones de uso.
5. Si se verificaron y aceptaron personalmente los terminos pertinentes,
   se puede usar el ejemplo academico optativo para obtener feeds:
   
       Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass -Force
       .\scripts\train_ml_windows.ps1 -AcademicFeeds -AcceptAcademicTerms

   **No usar -AcceptAcademicTerms sin revisar antes esas condiciones.**
   El script descarga solo feeds y no visita los enlaces que contienen.
   Si el proveedor no responde, utilizar CSV locales; no evadir limites.

   Alternativa con archivos locales:

       .\scripts\train_ml_windows.ps1 -PhishingCsv "C:\datos\phishing.csv" -LegitimateCsv "C:\datos\legitimas.csv"

6. Revisar backend/models/cyberlens_ml.metrics.json. El informe incluye:
   - dataset_audit: recuentos aceptados/excluidos, grupos y advertencias
   - validation_metrics: comparacion de modelos
   - test_metrics: evaluacion final del modelo seleccionado
   - baseline_metrics: linea base heuristica sobre el mismo test
   - samples y data_notes: tamano y limites de procedencia

   El archivo .joblib es un objeto ejecutable deserializado por Python.
   Cargar exclusivamente archivos generados por el propio proyecto.

## Lectura de los resultados

- **TP:** phishing etiquetado y detectado.
- **FN:** phishing etiquetado que el modelo deja pasar; especialmente
  importante porque puede dar falsa confianza.
- **FP:** candidato legitimo marcado como phishing.
- **TN:** candidato legitimo no marcado como phishing.
- **Precision:** de lo marcado como phishing, cuantos casos eran de esa clase.
- **Recall:** de los phishing etiquetados, cuantos detecto.
- **F1:** media armonica entre precision y recall.

No comparar cifras de datasets distintos como si fueran la misma prueba.
La distribucion 50/50 tampoco representa la proporcion real de phishing
en navegacion. Una prueba sin fuga de dominios sigue sin demostrar
generalizacion temporal ni desempeno en Internet abierto.

## Requisitos antes de cerrar V0.5

- [ ] Procedencia, permisos, corte temporal y tipo de etiquetas documentados.
- [ ] Pruebas automatizadas y compilacion aprobadas despues de los cambios.
- [ ] Modelo entrenado sobre datos permitidos y guardado solo localmente.
- [ ] Auditar calidad, balance y grupos de dominios.
- [ ] Reportar conteos de FP/FN, precision, recall y F1 por conjunto.
- [ ] Realizar una prueba externa/temporal separada, si los datos lo permiten.
- [ ] Indicar explicitamente la falta de calibracion y sesgos conocidos.
- [ ] No publicar ni desplegar un modelo hasta revisar permisos y seguridad.

## Fase 2 - incertidumbre y sesgo de fuente

El primer entrenamiento local (con un maximo solicitado de 300 URL por clase)
informo 390 muestras aceptadas (96 phishing, 294 candidatas legitimas). El test
conto 49 TN, 0 FP, 2 FN y 15 TP. **Estos resultados son solo del dataset**
OpenPhish Community + Tranco en esa ejecucion; no se publican las URLs.

Antes de descargar feeds nuevos, inspecciona el reporte existente desde backend:

    .\.venv\Scripts\python.exe -m ml_scripts.inspect_report

Este comando **no descarga, no entrena y no modifica modelos**. Calcula
intervalos aproximados Wilson 95 % de recall y tasa de falsos positivos a
partir de la matriz de confusion. Un 0/49 de falsos positivos no garantiza una
tasa real de 0 %. El supuesto de observaciones independientes puede fallar
para campanas y dominios relacionados; el intervalo no corrige sesgos de
origen, fechas ni errores de etiquetado.

Los proximos entrenamientos incluyen en el informe JSON:
- test_metrics.support: tamano del test por clase y predicciones positivas
- test_metrics.error_rates: tasa de falsos negativos, falsos positivos y exactitud balanceada
- test_metrics.confidence_intervals_95_wilson: intervalos aproximados
- dataset_audit.feature_profile_by_class: medias por clase de rasgos lexicos
  como HTTP, longitud, profundidad de rutas y parametros de redireccion

Un contraste marcado entre clases puede revelar **sesgo de procedencia**:
por ejemplo, casi todos los phishing en HTTP frente a portadas Tranco en HTTPS.
No demuestra la capacidad de identificar ataques nuevos.

La evaluacion externa y/o temporal sigue pendiente. Se necesita un conjunto
independiente, con fechas/procedencia y permisos documentados, no reutilizado
para entrenar ni ajustar umbrales. No escoger el umbral usando el test final.


## Fase 3 - evaluacion externa y URLs complejas

**Estado:** implementada la herramienta; falta un corpus externo real y etiquetado.
Se anade `backend/ml_scripts/external_eval.py`, ejecutable desde `backend`.

### A. Diagnostico de ingenieria con URLs ficticias (sin descargar datos)

    .\.venv\Scripts\python.exe -m ml_scripts.external_eval --demo-synthetic

Utiliza 18 ejemplos con dominios reservados `.example`: paginas ficticias de
inicio de sesion, parametros, redirecciones, y supuestos ataques ficticios.
Compara el modelo local con la heuristica y desglosa los resultados por
categoria. **Es una prueba de estres didactica, NO una evaluacion externa
de calidad real del modelo.** No requiere huellas del modelo antiguo y no
toca URLs en Internet.

Guarda exclusivamente recuentos y metricas agregadas en
`backend/models/external_eval.metrics.json` (ignorados por Git).
El informe no incluye URLs originales ni ejemplos de falsos negativos.

### B. Evaluacion externa con datos reales y etiquetas auditadas

El CSV local debe tener columnas `url,label,category`. Etiquetas: `0` o
`legitimate` (candidata legitima validada documentalmente); `1` o
`phishing`. Categorias permitidas: `login`, `query`, `redirect`, `other`.
Una fuente externa valida debe registrar fecha, definicion de etiqueta,
procedencia, permisos y relacion temporal con el entrenamiento. **No
visitar URLs peligrosas para verificar sus etiquetas.** Las URL legitimas
complejas deben provenir de fuentes documentadas; no se debe asumir que
una URL es segura por estar en Tranco. No reutilizar datos para ajustar
el modelo despues de ver las metricas finales.

Ejemplo de ejecucion con un CSV local preparado (NO incluido en Git):

    .\.venv\Scripts\python.exe -m ml_scripts.external_eval --csv data/external.csv --source "Corpus externo auditado"

El script:
1. Extrae caracteristicas sin acceder a hosts.
2. Exige que el modelo haya guardado huellas SHA-256 del **corpus
   original completo** (incluyendo train, validacion y test).
3. Compara grupos aproximados de dominio y **rechaza todo el lote** si
   detecta cualquiera compartido; no filtra muestras silenciosamente.
4. Emite metricas agregadas globales, de la heuristica y por categoria.
   Nunca imprime URLs individuales ni tokens.

**Limitacion crucial:** el modelo entrenado antes de esta fase **no incluye
esas huellas**. El CSV externo sera rechazado por seguridad metodologica.
Primero debes entrenar un modelo nuevo con la version actualizada de
`ml_scripts.train` y un dataset cuyos terminos de uso hayas revisado.

Antes de reemplazar un modelo local, guarda una copia **privada** de tus
metricas y del modelo original si necesitas reproducir ese experimento.
El formato `.joblib` deserializa codigo: jamas cargues uno ajeno o dudoso.
Las huellas SHA-256 en el modelo **no son anonimizacion perfecta**:
el modelo nunca debe distribuirse como archivo publico y las URLs
tampoco deben subirse a GitHub.

### C. Que todavia no demuestra la fase 3

- Los 18 ejemplos inventados no acreditan rendimiento en sitios reales.
- Un CSV externo solo es valido si sus etiquetas, procedencia y fechas
  son independientes y confiables. La revision es responsabilidad humana.
- El agrupamiento de dominios es aproximado (no hay lista PSL completa);
  puede no identificar campanas compartidas entre multiples dominios.
- Los intervalos Wilson no corrigen sesgo de fuente, de campana o temporal.
- El puntaje heuristico no es una probabilidad y el ML no esta calibrado.

## Preparacion PhiUSIIL UCI 2024 (fase 3B)

Fuente: https://archive.ics.uci.edu/dataset/967/phiusiil+phishing+url+dataset
(Prasad y Chandra, 2024; licencia CC BY 4.0).
Archivo local original en `backend/data/PhiUSIIL_Phishing_URL_Dataset.csv`.

**Nunca se usa PhiUSIIL para entrenar el modelo que se probara con
PhiUSIIL.** La evaluacion debe ser independiente de seleccion de modelo,
ajustes de hiperparametros y umbrales. El dataset de 2024 es anterior al
entrenamiento de feeds de 2026; no puede presentarse como prueba temporal
futura. Su etiqueta representa la anotacion del dataset y no es una
verificacion actual del contenido del sitio.

La convencion de etiquetas se invierte obligatoriamente:
- UCI: 1 = legitima -> CyberLens 0
- UCI: 0 = phishing -> CyberLens 1

La muestra se extrae localmente con una semilla fija (2026),
sin navegar ni descargar URLs. Seleccion aleatoria por clase y grupo
aproximado de dominio, como maximo una URL por grupo. Se descartan
grupos ambiguos con ambas etiquetas y grupos compartidos con el
corpus del entrenamiento anterior. La seleccion **no consulta**
las predicciones para incluir o excluir filas.

### Comandos en PowerShell (desde backend)

**1. Antes de cualquier reentrenamiento, respaldar el modelo y JSON:**

    $fecha = Get-Date -Format "yyyyMMdd-HHmmss"
    New-Item -ItemType Directory -Force "models\backup" | Out-Null
    Copy-Item "models\cyberlens_ml.joblib" "models\backup\cyberlens_ml-$fecha.joblib"
    Copy-Item "models\cyberlens_ml.metrics.json" "models\backup\cyberlens_ml-$fecha.metrics.json"

**2. Ejecutar pruebas y entrenar un modelo nuevo con el mismo tipo de
fuentes anteriores (OpenPhish/Tranco), solo tras revisar sus terminos:**

    .\.venv\Scripts\python.exe -m unittest discover -s tests -q
    .\.venv\Scripts\python.exe -m ml_scripts.train --academic-feeds --accept-academic-terms --max-per-class 300

El modelo resultante guarda `dataset_group_fingerprints` solo dentro
del `.joblib` local; esas huellas no aparecen en el reporte JSON ni
se deben publicar (los hashes no son anonimizacion completa).

**3. Preparar la muestra de PhiUSIIL por fuera de entrenamiento:**

    .\.venv\Scripts\python.exe -m ml_scripts.prepare_phiusiil --per-class 250

Produce `backend/data/phiusiil_external.csv` con
`url,label,category`. No sobrescribe archivos existentes:
si se repite el proceso, respalda o renombra el anterior primero.

**4. Evaluar sin visitar los sitios:**

    .\.venv\Scripts\python.exe -m ml_scripts.external_eval --csv data/phiusiil_external.csv --source "PhiUSIIL UCI 2024 independiente"

Produce `backend/models/external_eval.metrics.json`.
Revisar `model_metrics`, `heuristic_baseline_metrics`, matriz de
confusion, falsos negativos y categorias. Si detecta grupos de dominio
reutilizados, el evaluador aborta.

**Condicion para un informe academico honesto:** PhiUSIIL tiene muchas
URLs etiquetadas, pero eso no significa que los sitios sigan activos
ni que las etiquetas se puedan verificar visitandolos. No abrir URLs
maliciosas ni tratar 250 ejemplos por clase como evidencia de Internet
completo. Reportar siempre licencia, ano, extraccion, version del modelo,
definicion de clases y sesgos entre corpus.

## Fase 4 - CyberLens Lab (diagnostico sintetico)

Laboratorio educativo independiente de la interfaz publica. Se genera como
HTML local en backend/data (ignorado por Git). No instalar ni publicar como
parte de un sitio web. No reproduce interfaces oficiales ni autentica usuarios.

Desde backend:

    .\.venv\Scripts\python.exe -m unittest discover -s tests -q
    .\.venv\Scripts\python.exe -m ml_scripts.local_lab
    Start-Process "data\cyberlens_lab.html"

Contiene 12 casos ficticios (6 positivos y 6 negativos), con contextos
de redes sociales, diseno, correo, consultas y redirecciones. Todos los
hosts usan el dominio reservado .example y HTTPS. Las etiquetas provienen
del guion, no del contenido de un sitio real. Copiar las URLs como texto
a CyberLens, sin navegar a ellas.

La practica de interaccion utiliza unicamente Juanito_777 y DEMO_123.
No hay formularios de envio, autenticacion, almacenamiento, logos oficiales
ni comunicaciones de red en la pagina. Los campos de demostracion se
limpian al pulsar el boton. No introducir credenciales reales.

Para evaluar el catalogo con el modelo propio local:

    .\.venv\Scripts\python.exe -m ml_scripts.local_lab --evaluate

Se genera models/local_lab.metrics.json, separado del informe externo
PhiUSIIL. No reentrena ni modifica el modelo. No usar los resultados
sinteticos como estimacion de eficacia real ni los casos ya revisados
para seleccionar hiperparametros y reportar despues una prueba final
sobre esos mismos ejemplos.

El laboratorio solo prueba el flujo de analisis lexico y la interaccion
didactica. No detecta formularios, HTML, robo de credenciales o ataques
en tiempo real. El entrenamiento multidataset y una evaluacion real
reservada continuan pendientes.

## Fase 4B - modelo candidato con muestreo multidataset

Tras observar 247 falsos positivos de 250 negativos en PhiUSIIL y
6 de 6 en CyberLens Lab, se anadio un experimento controlado con las
fuentes locales PhiUSIIL y LegitPhish. Ambas usan la convencion
1=legitima y 0=phishing, que se invierte al preparar los datos.

Desde backend, con los CSV originales, el modelo previo generado por
la fase 3 y data/phiusiil_external.csv:

    .\.venv\Scripts\python.exe -m unittest discover -s tests -q
    .\.venv\Scripts\python.exe -m ml_scripts.train_balanced --per-stratum 500

Muestreo reproducible por fuente y complejidad (ruta adicional o query),
mismo numero de cada clase por estrato, unicamente HTTPS. Primero se
seleccionan estratos complejos. Se descartan grupos conflictivos, grupos
del corpus previo y los del test historico PhiUSIIL, y se limita a una
URL por grupo. Si no hay al menos 25 casos complejos de cada clase y
100 muestras totales, el programa aborta. No inventa ejemplos para
completar cuotas. ISCX-URL2016 no se usa por falta de URLs originales.

El resultado se guarda en models/cyberlens_ml_balanced.joblib y
models/cyberlens_ml_balanced.metrics.json. El archivo activo
cyberlens_ml.joblib permanece intacto. El informe incluye la auditoria
matched_sampling con cantidades por fuente y complejidad.

El test reservado pertenece al mismo corpus curado, NO es una prueba
externa nueva. Restringir HTTPS y emparejar clases son decisiones de
control experimental, no una politica de seguridad ni un reflejo de
la prevalencia real. Se necesita una fuente externa independiente
antes de promover el candidato. No entrenar con los casos de CyberLens
Lab ya observados; conservarlos como diagnostico, no evidencia final.
Todos los archivos de datos y modelos permanecen locales.

## Fase 4C - comparacion de datos reales, sinteticos e hibridos

El candidato Random Forest obtuvo 95 % de precision, 88,37 % de recall
y 4,84 % de falsos positivos en su test interno de 253 muestras.
En los 500 casos historicos PhiUSIIL (grupos excluidos) obtuvo 95,38 %
de precision, 49,6 % de recall y 2,4 % de falsos positivos.
El diagnostico ficticio de 18 casos permanecio con 100 % de falsos positivos.
Estos resultados proceden de la consola aportada por el desarrollador.

El modulo generate_synthetic.py genera 160 escenarios hipoteticos por clase
por defecto, con dominios reservados .test, sin marcas reales, paginas,
autenticacion, datos personales ni conexiones de red. Las etiquetas son
supuestos experimentales, no evidencia de que una URL sea phishing.

Desde backend:

    .\.venv\Scripts\python.exe -m unittest discover -s tests -q
    .\.venv\Scripts\python.exe -m ml_scripts.compare_hybrid --synthetic-per-class 160

El comparador reconstruye la muestra HTTPS emparejada de 1264 registros
y verifica que coincida el conjunto de grupos del candidato anterior
(esta verificacion no garantiza igualdad de todas las filas originales).
Entrena tres Random Forest con hiperparametros identicos:
A, solo entrenamiento real; B, solo sintetico; C, ambos.
Evalua exclusivamente en la misma validacion real de desarrollo,
incluyendo desglose simple/complejo. No consulta el test interno ya
reportado, ni los 500 registros historicos, ni las etiquetas del laboratorio.
No modifica o publica los modelos. Guarda models/hybrid_comparison.metrics.json.

La comparacion es exploratoria: el tamano de entrenamiento difiere entre
A/B/C y las plantillas ficticias tienen su propio sesgo. No confundir una
mejora en validacion con eficacia externa. No se selecciona el modelo final
ni se elige un umbral con los tests historicos; se necesita un corpus
nuevo, independiente y reservado antes de promover un modelo.

## Fase 4D - seleccion del umbral en validacion

La fase 4C fue comprobada con 81 pruebas. En 203 casos de validacion
(109 positivos, 94 negativos), el entrenamiento hibrido obtuvo
precision 94 %, recall 86,24 %, F1 89,95 % y FPR 6,38 %.
El modelo solo real obtuvo FPR 8,51 % con el mismo recall.
En el subconjunto complejo (17 negativos, 20 positivos), las falsas
alarmas pasaron de 5 a 3. Es evidencia exploratoria, no una estimacion
final ni una comparacion que aisle el efecto de tamano del entrenamiento.

Desde backend, despues de actualizar la rama:

    .\.venv\Scripts\python.exe -m unittest discover -s tests -q
    .\.venv\Scripts\python.exe -m ml_scripts.tune_hybrid_threshold

Reconstruye los 1264 grupos del corpus real y los 320 casos sinteticos
de la fase 4C. Entrena Random Forest con la misma particion real de
entrenamiento y sinteticos, sin ajustar con el test de 253 casos ni
los 500 casos historicos. Explora una malla fija de umbrales de 0.05
a 1.00 con paso 0.05 unicamente sobre la validacion de desarrollo.
Maximiza verdaderos positivos sujeto a FPR <= 10 % observado; en empate
minimiza falsos positivos y luego elige el umbral mayor.
Reporta por separado si alcanza recall >= 90 %. No fuerza una solucion
cuando no hay umbral factible, y no reentrena tras congelar el umbral.

Produce models/hybrid_threshold.metrics.json con la curva y, si hay
umbral factible, models/cyberlens_ml_hybrid_candidate.joblib. Los dos
archivos permanecen locales. No sobrescribe resultados anteriores,
ni modifica el modelo activo. El candidato contiene experimental_only
y la API rechaza su activacion accidental. El evaluador offline usa
decision_threshold (por defecto 0.5 en modelos anteriores).
El candidato registra conservadoramente todos los grupos conocidos,
incluidos los historicos excluidos, para rechazar su reutilizacion
como nueva prueba externa.

El informe es de desarrollo y se selecciona en la misma validacion ya
observada: no estima eficacia final ni garantiza el limite FPR fuera
del conjunto. Un umbral factible no implica que el modelo alcance la
meta de recall ni que deba desplegarse. La evaluacion independiente
y el motor de decision con opcion incierta siguen pendientes.

## Fase 4E - consenso experimental con abstencion

Fase 4D: 89 pruebas aprobadas en Windows. Umbral seleccionado 0,40:
96 TP, 13 FN, 9 FP y 85 TN en 203 casos de validacion. Recall 88,07 %
y FPR 9,57 %; meta recall >=90 % no alcanzada. No es test final.

Se anade consensus-v1, una politica fija para investigacion:
ambos motores alertan => alto; discrepancia => incierto; ambos por
debajo del umbral => bajo. ML no disponible => incierto.
El umbral heuristico es 25 y se respeta decision_threshold del candidato.
No se modifica la API, no se reentrena y no se usan pruebas historicas
para ajustar esta regla. Ambos motores comparten senales lexicas:
su coincidencia no aporta confirmacion independiente.

Desde backend:

    .\.venv\Scripts\python.exe -m unittest discover -s tests -q
    .\.venv\Scripts\python.exe -m ml_scripts.evaluate_consensus

El informe models/consensus_validation.metrics.json presenta la tabla
de 2 clases por 3 decisiones, cobertura, errores entre las decisiones
no inciertas, tasa de phishing marcado bajo y tasa de legitimas
que requieren revision. Verifica huellas del candidato y reproduce
sus metricas de validacion antes de guardar. Los casos inciertos
no son detecciones confirmadas ni deben ocultar falsos negativos.

Para una futura evaluacion externa, el script admite --external-csv
y --output con un nuevo JSON. Requiere ambas clases, una URL por grupo,
y rechaza grupos de dominio previamente conocidos. La separacion por
dominio es aproximada, no verifica procedencia, temporalidad ni seguridad.
Auditar la fuente y congelar la politica antes de examinar sus resultados.
La politica no se activa en la API; requiere evaluacion independiente
y revision de los riesgos antes de cualquier integracion.

## Fase 4F - evaluacion externa historica Phish360

Fase 4E: 97 pruebas aprobadas. En validacion, consenso produjo
85/9/0 casos legitimos y 13/87/9 casos phishing (bajo/incierto/alto).
La tasa de incertidumbre fue 47,29 % y el 11,93 % del phishing quedo
en bajo. No se integra esta politica en la API.

Fuente: Almakhamreh y Bozkir (2026), CrossPhire,
https://doi.org/10.3390/app16020751, seccion 5.1 y tabla 5.
Dataset Phish360: https://web.cs.hacettepe.edu.tr/~selman/phish360-dataset/
Recoleccion historica 2020–2023; la independencia de campanas y de las
fuentes originales no esta garantizada. Revisar condiciones de uso antes
de ejecutar; disponibilidad publica no implica permiso de redistribucion.

Archivos esperados en backend/data/Phish360:
Phish360_legit.parquet y Phish360_phish.parquet.
PyArrow es una dependencia opcional del evaluador, no de la API.
Desde backend:

    .\.venv\Scripts\python.exe -m pip install pyarrow
    .\.venv\Scripts\python.exe -m unittest discover -s tests -q
    .\.venv\Scripts\python.exe -m ml_scripts.evaluate_phish360 --accept-academic-use

Lee solamente las columnas URL y Class (tambien admite class sin ambiguedad). Verifica que las etiquetas
concuerden con los archivos, descarta URLs invalidas y duplicadas,
grupos conflictivos y la union de grupos conocidos de los tres modelos
mas las muestras historicas. Muestreo fijo semilla 2026, una URL por
grupo, hasta 1000 por clase, minimo 25. Se incluyen HTTP y HTTPS.
No seleccionar usando las predicciones. No se guardan URLs extraidas.

Compara regresion logistica y Random Forest equilibrado (0,50), candidato
hibrido (0,40), heuristica (25) y consenso V1 sin ajustar parametros.
Se reporta por esquema y complejidad para los modelos ML; la precision
de una muestra equilibrada no representa la prevalencia real.
El JSON models/phish360_final.metrics.json contiene metricas agregadas
y hashes SHA-256 de archivos, no URLs ni credenciales. No sobrescribir
ni reajustar modelos tras observar este informe. El resultado es
historico y cruzado entre datasets, no validacion temporal prospectiva.
El candidato sigue bloqueado en la API y los tres modelos quedan intactos.

Correccion de esquema: el desarrollador confirmo 6416 filas legitimas y
4332 phishing, ambas con URL y Class. Las 102 pruebas previas pasaron;
se anaden dos pruebas de regresion del lector (104 esperadas).
Los valores efectivos de Class todavia requieren comprobacion local.
No se alteran los criterios de muestreo, los modelos ni los umbrales.

## Cierre de investigacion V0.5 - resultados observados

Registro de la ejecucion del desarrollador en Windows, 24-11-2026
(hora de Chile): 104/104 pruebas aprobadas. PyArrow 26.0.1. Phish360
contiene 6416 registros con Class=legit y 4332 con Class=phish.
El protocolo congelado selecciono 1000 casos de cada clase, 2000 grupos
distintos; 690 filas excluidas por grupos conocidos, 114 duplicadas y
21 grupos conflictivos. La comprobacion de solapamiento aproximado paso.
Se conservaron los tres modelos y sus umbrales. El informe agregado
local es models/phish360_final.metrics.json, con hashes de los archivos
y modelos para trazabilidad. No se publican URLs ni modelos.

| Metodo | Umbral | TN | FP | FN | TP | Precision | Recall | F1 | FPR | Exactitud balanceada |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Regresion logistica original | 0,50 | 50 | 950 | 13 | 987 | 50,96 % | 98,70 % | 67,21 % | 95,00 % | 51,85 % |
| Random Forest equilibrado | 0,50 | 432 | 568 | 195 | 805 | 58,63 % | 80,50 % | 67,85 % | 56,80 % | 61,85 % |
| Random Forest hibrido | 0,40 | 368 | 632 | 134 | 866 | 57,81 % | 86,60 % | 69,34 % | 63,20 % | 61,70 % |
| Heuristica | 25 | 990 | 10 | 817 | 183 | 94,82 % | 18,30 % | 30,68 % | 1,00 % | 58,65 % |

Consenso V1: legitimas 365 bajo / 628 incierto / 7 alto; phishing
113 bajo / 725 incierto / 162 alto. Cobertura 32,35 %; incertidumbre
67,65 %. La tasa de phishing bajo es 11,3 %. Contar alto e incierto
juntos cubre 88,7 % de phishing y 63,5 % de legitimas: no equivale
a deteccion confirmada. La politica no se promueve a la API.

### Interpretacion y decision de cierre

- No se alcanzan simultaneamente las metas exploratorias (precision
  y recall >=90 %, FPR <=10 %, exactitud balanceada >=90 %).
- La mejor F1 del hibrido no demuestra que los sinteticos por si solos
  causen mejora: tambien difieren umbral, tamano de entrenamiento y
  seleccion de datos. El equilibrado tiene menor FPR y ligeramente
  mayor exactitud balanceada en esta muestra.
- El cambio de distribucion entre fuentes es sustancial: Phish360
  aporta 457 negativas complejas y 918 positivas complejas; 611
  negativas y 657 positivas HTTP. Incluso en el subconjunto HTTPS
  el hibrido tiene FPR 67,87 %, frente a 62,47 % del equilibrado.
  Restringir HTTPS no basta para resolver el sesgo.
- Los datos son historicos, la seleccion balanceada no representa
  prevalencia real y el agrupamiento simplificado no garantiza
  independencia de campanas. No afirmar rendimiento prospectivo.
- Se cierra el ciclo de investigacion actual sin reajustar con el test
  Phish360. No promover ningun modelo evaluado como detector fiable.
  Conservar inferencia opcional unicamente como demostracion local
  experimental, y el candidato de fase 4D bloqueado. El despliegue
  publico previsto debe usar el modo heuristico sin modelos locales
  ni datasets y advertir que un puntaje bajo no garantiza seguridad.
  Tampoco la heuristica es un detector validado para bloquear URLs.
- Pendientes de entrega: comprobaciones del frontend, revision de
  dependencias y del diff, integracion de V0.5 y despliegue seguro.
  La investigacion futura puede estudiar reputacion, fuentes mas
  representativas y validacion prospectiva con datos nuevos.

Las metricas fueron aportadas por el desarrollador; no se volvieron
a ejecutar los datos originales en el entorno de revision.

### Verificacion previa a integracion

El desarrollador confirmo instalacion limpia con npm ci, auditoria npm sin
vulnerabilidades detectadas y compilacion de produccion exitosa en Windows
tras aplicar PostCSS 8.5.23 mediante override (commit dba1926). La advertencia
sobre scripts de instalacion de Tailwind no impidio el build. No se autorizaron
scripts adicionales. Repetir comprobaciones en Linux antes de desplegar.
Se sincronizan las etiquetas de version 0.5.0 de API, prueba de salud y frontend;
la verificacion posterior a ese cambio esta pendiente. No se alteran modelos.
La revision del diff no mostro archivos de datos, modelos ni bases de datos;
no constituye una auditoria de secretos o seguridad exhaustiva.
