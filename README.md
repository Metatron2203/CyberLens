# CyberLens

**Proyecto de titulo, Ingenieria en Informatica.** Evalua caracteristicas estructurales de una URL para advertir sobre senales asociadas al phishing **sin visitar la direccion**. Conserva el analisis heuristico, el historial aislado por navegador y el modulo ML opcional de V0.3. En V0.4 incorpora senales explicativas sobre URLs anidadas en parametros de redireccion.

> **ADVERTENCIA:** BAJO no significa SEGURO. Los indicadores son heuristicos y la probabilidad ML es una estimacion **no calibrada** que requiere validacion sobre datos representativos. CyberLens no certifica sitios, no analiza su contenido, no sigue redirecciones y no esta listo para una operacion comercial o de seguridad empresarial.

## 1. Centro de administracion V0.7

La ruta /admin requiere HTTPS. El propietario admin gestiona las cuentas. Los evaluadores prof1, prof2 y prof3 pueden consultar evidencias, revisar la auditoria y realizar analisis. La pagina principal mantiene su acceso sin registro dentro del entorno autorizado.

La [guia de administracion](docs/evaluation-center.md) describe el alta, los permisos, el cambio de claves y las pruebas locales. La version de prueba no se ha publicado ni desplegado en EC2.

## 2. Entrega final del proyecto V0.6

- Catalogo operativo de 54 marcas y 115 dominios de referencia; similitud de una edicion acotada, sustituciones visuales y terminos sensibles en espanol.
- 114/114 pruebas aprobadas en Windows, incluida la comprobacion de la numeracion tecnica final.
- Docker Compose, Nginx, SQLite persistente y despliegue academico restringido en EC2 con HTTPS. Se comprobo la reemision de certificado tras cambio de IP y el respaldo externo con SHA256 coincidente.
- Motor heuristico operativo; ML experimental no promovido al despliegue.
- Despliegue final comprobado en EC2. Las verificaciones de cierre y los riesgos residuales estan registrados en el expediente de entrega; no se afirma seguridad ni eficacia absoluta.

**[Expediente de entrega y riesgos residuales](docs/entrega-final.md)** - [Registro de despliegue](docs/deployment-v0.6.md) - [Investigacion ML](docs/ml-evaluation-v0.5.md)

### Demostracion local con Docker

Desde la raiz del repositorio, con Docker Desktop activo:

```bash
docker compose up -d --build --wait
```

Abrir http://localhost:8080 y comprobar http://localhost:8080/health.
El modo local HTTP no equivale al despliegue HTTPS. No usar `docker compose down -v` si se quiere conservar el historial. Para EC2 consultar el registro de despliegue y mantener acceso restringido.

## 3. Historial tecnico: resumen de la V0.4

- Backend: Python 3.11+, FastAPI, Pydantic, SQLAlchemy y SQLite.
- Redirecciones: inspeccion **solo de texto** de parametros frecuentes (`next`, `redirect`, `target`, etc.) para reconocer URLs HTTP(S) anidadas y destinos fuera del host original. **No se siguen enlaces ni se hace DNS/HTTP**. Se muestran dos indicadores informativos de **+0 puntos**: `URL anidada en parámetro` y `Destino en otro host`. Un destino externo puede ser legitimo; estas senales no certifican phishing.
- Frontend: Next.js 15.5.29, React 19.1.10, TypeScript y Tailwind CSS 4.
- ML: scikit-learn y joblib; **25 caracteristicas numericas** de una URL (longitud, estructura, signos, tokens, marcas, indicios de URLs anidadas, etc.).
- Entrenamiento: **Regresion Logistica y Random Forest**; eleccion usando validacion, evaluacion final aislada, comparacion con el detector heuristico y matriz de confusion. Los grupos de dominio no se comparten entre entrenamiento, validacion y test.
- API: `/api/analyze` incluye seccion `ml`; `GET /api/ml/status` comunica si hay modelo y, cuando existe, metricas agregadas.
- Persistencia: URL reducida al origen y contenido omitido, historial por cookie de sesion y resultado ML opcional. Migracion automatica desde versiones anteriores.
- **44 pruebas automatizadas** aprobadas en Windows por el desarrollador en la rama V0.4 (API, heuristicas, redirecciones, privacidad y ML con datos ficticios). **No equivalen a una medicion real de eficacia ante phishing.**

**Importante:** el repositorio **NO contiene modelos entrenados con datos reales ni feeds de phishing**. El modelo de inferencia solo se activa despues de que entrenes uno localmente con fuentes autorizadas. Nunca presentaremos las metricas de un dataset sintetico como precision real.

## 4. Windows: instalar, comprobar y arrancar

Requisitos: Python 3.11+ (recomendado 3.12) y Node.js LTS (probado Node 24 en el equipo del desarrollador). Cuando utilices `fnm`, activa Node en cada PowerShell que lo necesite:

```powershell
fnm env --use-on-cd --shell powershell | Out-String | Invoke-Expression
fnm use 24
```

Abre tu copia local del repositorio **CyberLens**. Ejecuta PowerShell en **la carpeta raiz** (debe contener `backend`, `frontend` y `scripts`):

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\scripts\install_windows.ps1
.\scripts\check_windows.ps1
.\scripts\run_dev_windows.ps1
```

Los scripts `install_windows.ps1` y `check_windows.ps1` **regresan a la carpeta desde donde se lanzaron**. Si llegas a quedar en `frontend`, ejecuta `cd ..` antes de invocar `scripts`, o ejecuta `..\scripts\check_windows.ps1` directamente.

Interfaz: http://localhost:3000 - API: http://localhost:8000 - Swagger: http://localhost:8000/docs - salud: http://localhost:8000/health - ML: http://localhost:8000/api/ml/status

El sistema funciona en **modo heuristico** aunque no hayas entrenado ML; en ese caso aparece *SIN ENTRENAR* y `"trained": false`.

### Entrenar ML con datasets propios (opcion preferida)

Prepara **dos archivos locales** TXT (una URL por linea) o CSV (con encabezado `url`): uno con URLs de phishing **etiquetadas y verificadas** y otro con URLs candidatas legitimas que puedas justificar. No abras las URLs peligrosas para comprobarlas; usa datasets de origen confiable.

```powershell
.\scripts\train_ml_windows.ps1 -PhishingCsv "C:\datos\phishing.csv" -LegitimateCsv "C:\datos\legitimas.csv"
```

Se requieren al menos 20 URLs validas y 12 grupos de dominio distintos por clase. Puedes usar `-MaxPerClass 800` (hasta 10.000). El script guarda los archivos y modelos localmente y Git los ignora; una carpeta sincronizada (por ejemplo, OneDrive) podria copiarlos a la nube. El entrenamiento guarda:

- `backend/models/cyberlens_ml.joblib` - modelo seleccionado + metadatos; **cargalo solo si fue generado localmente por CyberLens**. Los archivos `joblib` de terceros no son seguros de deserializar.
- `backend/models/cyberlens_ml.metrics.json` - comparacion de modelos y test final; no contiene URLs de ejemplo.

**No compartas los datos originales** ni distribuyas modelos entrenados sobre fuentes sujetas a restricciones de licencia.

### Obtencion opcional de feeds academicos

Para una **prueba de investigacion educativa no comercial**, existe un comando optativo que descarga exclusivamente los feeds **OpenPhish Community** (muestras reportadas como phishing) y **Tranco** (dominios populares usados como *proxy* de candidatos legitimos). **No visita ninguna URL de la lista**:

```powershell
.\scripts\train_ml_windows.ps1 -AcademicFeeds -AcceptAcademicTerms
```

Solo ejecutalo tras revisar y aceptar las condiciones de cada fuente:

- OpenPhish: https://openphish.com/terms.html y https://openphish.com/phishing_feeds.html. Uso academico/personal no comercial; **prohibe redistribuir los datos** sin autorizacion, y sus terminos pueden imponer restricciones a productos derivados. https://openphish.com/academic_use.html para el programa academico.
- Tranco: https://tranco-list.eu/ y https://tranco-list.eu/methodology.
- Alternativa: PhishTank publica feeds verificados, pero para descargas automatizadas recomienda **clave de aplicacion** y `User-Agent` descriptivo: https://www.phishtank.org/developer_info.php. Este script **no** descarga PhishTank automaticamente.

**Limitacion metodologica fundamental:** el conjunto *phishing de un feed activo vs portadas de dominios Tranco* tiene sesgo fuerte. Por ejemplo, un modelo podria aprender que tener ruta larga significa phishing, cuando multitud de sitios legitimos tambien tienen rutas largas. Por ello, sus metricas **no se pueden extrapolar a Internet real**, aunque el test este separado por dominio. No utilizar el modelo para bloquear navegacion ni afirmar exactitud general.

El script requiere conexion a Internet para descargar **solo los feeds**. Si falla por acceso, licencia o cambios en endpoints, utiliza archivos CSV locales. No uses reintentos agresivos para esquivar limites de proveedor.

### Resultados del entrenamiento

En el navegador, vuelve a analizar una URL y aparecera la seccion **Machine Learning experimental** con estimacion de la clase phishing, modelo y aviso de incertidumbre. El **puntaje heuristico 0–100 NO se modifica ni se combina** con esa estimacion hasta que calibremos modelos sobre datos representativos en una etapa posterior. La API carga un modelo local actualizado automaticamente al cambiar su archivo.

Los analisis guardan exclusivamente origen y metadatos sanitizados. Para no introducir rupturas, se anadio `ml_result_json` de manera compatible con SQLite anterior.

## 5. Pruebas y verificacion

```powershell
.\scripts\check_windows.ps1
cd frontend
npm run build
cd ..
```

El desarrollador verifico **44/44 pruebas de backend**, la compilacion de produccion del frontend y el ejemplo visual de redireccion en Windows. Tras modificar la version, repite estas comprobaciones antes de integrar la rama a `main`.

Puedes probar manualmente `https://example.com/` y `https://g00gle.example.com/login` como casos orientativos. Para una prueba de URL anidada usa un **destino ficticio**:

```text
https://redirector.example.org/r?next=https%3A%2F%2Fotra.example.net%2Flogin
```

En V0.4 el motor heuristico muestra `URL anidada en parámetro` y `Destino en otro host` como indicadores informativos **sin puntos adicionales**. Con el ejemplo ficticio anterior se espera **7/100, BAJO** por el termino `login`; **BAJO no garantiza seguridad**. El extractor ML tambien marca caracteristicas de redireccion, pero sin un modelo entrenado no ofrece una prediccion ML. Se inspecciona el texto, **no** se verifica un salto de redireccion real. Rechazar una cadena pegada de Reddit con Markdown, espacios o `http\://` es **correcto**; esa prueba evalua el validador, no la deteccion real de phishing. La cadena reportada en el caso Reddit no debe abrirse en tu navegador.

## 6. V0.5: investigacion ML completada e integrada

La rama historica `feature/ml-dataset-audit-v0.5` introdujo un reporte agregado de calidad
de datos (recuentos de entradas, muestras aceptadas y excluidas, grupos de dominio,
balance de clases y advertencias de procedencia). No incluye ni publica las URLs
de entrenamiento. El resultado se incorpora a `cyberlens_ml.metrics.json` como
`dataset_audit` cuando se ejecuta el script de entrenamiento.

El protocolo de investigacion y las advertencias sobre permisos y sesgos estan en
[`docs/ml-evaluation-v0.5.md`](docs/ml-evaluation-v0.5.md). **Hay resultados historicos medidos por el desarrollador, pero no un modelo validado para publicar.**

### Evaluacion de cierre (Phish360)

104/104 pruebas de backend aprobadas en Windows. Evaluacion de 2000 URLs
historicas (1000 por clase) con grupos aproximadamente disjuntos respecto
a los corpus conocidos. F1 del hibrido: 69,34 %; recall 86,60 %;
falsos positivos 63,20 %. El equilibrado obtuvo FPR 56,80 % y recall 80,50 %.
Ningun modelo cumple todas las metas experimentales. El consenso deja
67,65 % de casos inciertos. Ver resultados completos y limites en
[`docs/ml-evaluation-v0.5.md`](docs/ml-evaluation-v0.5.md).

Se conserva el codigo de investigacion y los resultados locales, sin
promover los modelos ni integrar el consenso en la API. Para el despliegue
academico restringido, no copiar datos ni modelos locales: usar el modo
heuristico educativo, con advertencias claras. Instalacion limpia y build
confirmados en Windows con Next.js 15.5.29 y PostCSS 8.5.23; npm audit
reporto 0 vulnerabilidades. La version 0.5.0 se verifico y el PR #2 se fusiono.

### Inspeccionar la incertidumbre del primer entrenamiento sin repetir descargas

El experimento local inicial tuvo 390 muestras aceptadas y un test con
49 TN, 0 FP, 2 FN y 15 TP. Para calcular intervalos aproximados Wilson 95 %
desde el informe JSON que ya guardaste, ejecuta **desde `backend`**:

```powershell
.\.venv\Scripts\python.exe -m ml_scripts.inspect_report
```

Este comando no visita URLs, no descarga datos, no entrena ni modifica el modelo.
Los nuevos entrenamientos agregan ademas tasas de error, tamanos de clases y
un perfil agregado de posibles sesgos de procedencia entre clases.
Estas mediciones **no** certifican el rendimiento real de CyberLens.
Consulta [`docs/ml-evaluation-v0.5.md`](docs/ml-evaluation-v0.5.md).

### V0.5 Fase 3 - evaluacion externa y pruebas de URLs complejas

Primero prueba, sin descargas ni abrir URLs, el conjunto **ficticio** de
18 casos de login, consultas y redirecciones:

```powershell
cd backend
.\.venv\Scripts\python.exe -m ml_scripts.external_eval --demo-synthetic
```

Esta demo **no mide eficacia de phishing real**. Guarda solo metricas
agregadas en `backend/models/external_eval.metrics.json`.

Una evaluacion externa real requiere un CSV etiquetado independiente con
columnas `url,label,category` (categorias: `login`, `query`, `redirect`,
`other`). El modelo antiguo carece de huellas de dominios de su corpus,
por lo que **debe reentrenarse con el codigo nuevo** antes de poder
verificar ausencia de grupos superpuestos. No uses los datos de la
evaluacion externa para entrenar o elegir umbrales. Consulta
[`docs/ml-evaluation-v0.5.md`](docs/ml-evaluation-v0.5.md).

### PhiUSIIL: preparacion del primer corpus externo

Si descargaste `backend/data/PhiUSIIL_Phishing_URL_Dataset.csv` de UCI,
puedes preparar una muestra equilibrada de hasta 250 URLs por clase
sin visitar los sitios ni publicar URLs originales. **UCI codifica
`1=legítima, 0=phishing`; CyberLens invierte esas etiquetas.**

Antes de evaluar un CSV real, es obligatorio reentrenar el modelo
con el codigo reciente para registrar los grupos de dominios de
entrenamiento y prueba original. Respalda tu modelo actual antes.

```powershell
cd backend
.\.venv\Scripts\python.exe -m ml_scripts.prepare_phiusiil --per-class 250
.\.venv\Scripts\python.exe -m ml_scripts.external_eval --csv data/phiusiil_external.csv --source "PhiUSIIL UCI 2024 independiente"
```

**No utilices el corpus de PhiUSIIL para entrenar este mismo modelo**.
Los comandos completos de copia de seguridad, pruebas y reentrenamiento
estan en [`docs/ml-evaluation-v0.5.md`](docs/ml-evaluation-v0.5.md).

## 7. Diseno de ML y limitaciones de evaluacion

1. Extrae caracteristicas de las URLs como texto. Nunca solicita el destino ni ejecuta HTML/JS.
2. Descarta duplicados y grupos de dominio que aparecen en ambas clases.
3. Separa grupos aproximadamente por dominio registrable (reglas simplificadas; sustituir por Public Suffix List completa si se necesita rigor academico mayor).
4. Separa conjuntos `train`, `validation` y `test` usando grupos disjuntos. Compara Regresion Logistica y Random Forest sobre `validation` y reentrena el ganador en `train+validation`.
5. Evalua **una unica vez** sobre `test` e informa **precision**, **recall**, **F1** y `TN/FP/FN/TP`. Calcula el mismo conjunto test para la heuristica (umbral de precaucion ≥25).
6. El modelo generado no esta calibrado para probabilidades fiables y las clases pueden estar sesgadas. La evaluacion externa historica de V0.5 esta documentada; la validacion prospectiva, robustez y ensayos de usabilidad siguen pendientes.

El reportado *accuracy* sobre ejemplos ficticios no es evidencia de desempeno de ciberseguridad. Solo se incluiran metricas verdaderas del dataset que tu entrenes, con fecha y procedencia.

## 8. Seguridad y configuracion

- `backend/.env.example` configura SQLite, CORS, cookies y retencion; no publiques un `.env` real.
- `frontend/.env.local` puede configurar `NEXT_PUBLIC_API_URL` (por defecto `http://localhost:8000`).
- Las cookies del historial son `HttpOnly; SameSite=Lax`; no constituyen autenticacion empresarial.
- El modelo se almacena localmente en carpeta ignorada por Git; no cargues `.joblib` desconocidos.
- La correccion de PostCSS mediante override de Next.js quedo en el commit `dba1926`. El desarrollador verifico `npm ci`, `npm audit` (0 vulnerabilidades detectadas) y `npm run build` en Windows. No equivale a una auditoria integral; repetir en el entorno de despliegue. **No** uses `npm audit fix --force` sin revisar cambios.
- No habilites acceso publico ni envies URLs reales con tokens a servicios externos. No hay DNS, TLS, reputacion, crawling ni deteccion de redirecciones efectivas.

## 9. Historial y migraciones

Antes de cambiar una instalacion existente, respalda `backend/cyberlens.db` (si tienes datos que debas conservar). La migracion agrega la columna opcional `ml_result_json`, conserva el historial que ya pertenece a tu navegador y mantiene el saneamiento de URLs. La cookie de sesion no identifica usuarios entre equipos o instalaciones.

## 10. Archivos importantes

- `backend/app/analyzer/url_analyzer.py`: motor heuristico e integracion de indicadores de redireccion de V0.4.
- `backend/app/analyzer/redirect_analysis.py`: inspeccion lexica, sin conexiones de red, de destinos anidados y externos.
- `backend/app/ml/features.py`: caracteristicas de la URL (25 valores).
- `backend/ml_scripts/train.py`: entrenamiento, separacion agrupada, comparacion y metricas.
- `backend/app/ml/model.py`: inferencia opcional desde modelo local confiable.
- `backend/app/api/routes.py`: API, historial y ML.
- `frontend/app/page.tsx`: interfaz con bloque ML experimental.
- `backend/tests/test_ml.py`: pruebas de entrenamiento e inferencia con datos sinteticos exclusivamente para comprobar ingenieria.
- `backend/tests/test_redirect_analysis.py`: nueve pruebas de redireccion, codificacion, dominios internos y privacidad.
- `docs/roadmap.md`: proximas etapas de validacion y entrega.

**CyberLens es un prototipo academico de analisis lexico de URLs y ML experimental, NO un detector comercial validado.**
