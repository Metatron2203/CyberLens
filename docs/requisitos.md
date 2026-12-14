# Requisitos

## Funcionales
RF01. Ingresar una URL.
RF02. Validar que use HTTP o HTTPS.
RF03. Calcular un puntaje de riesgo entre 0 y 100.
RF04. Mostrar los indicadores encontrados y su aporte al puntaje.
RF05. Clasificar el riesgo como bajo, medio o alto.
RF06. Guardar cada analisis en una base de datos local.
RF07. Consultar los analisis recientes desde la interfaz.
RF08. Detectar indicadores estructurales como IP, HTTP, Punycode, credenciales en URL, exceso de subdominios, terminos sensibles, codificacion y puertos no estandar.

## No funcionales
RNF01. Validacion de entradas.
RNF02. Separacion frontend/backend.
RNF03. Secretos fuera del codigo.
RNF04. Proteccion anti-SSRF obligatoria antes de implementar fetching remoto.
RNF05. Diseno responsive.
RNF06. El MVP no debe visitar ni descargar contenido de las URLs analizadas.
RNF07. La API debe exponer un endpoint de salud para diagnostico.
