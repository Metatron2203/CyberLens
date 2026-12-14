# Arquitectura inicial

El usuario accede a Next.js. FastAPI conecta la interfaz con el analizador y la base de datos. La propuesta inicial contempla futuras integraciones de ML e IA.

La V0.1 no visita arbitrariamente URLs externas. Si se anade obtencion remota de
contenido, se debera implementar aislamiento y controles anti-SSRF.

## Arquitectura implementada en V0.7

Nginx distribuye el trafico HTTPS entre Next.js y FastAPI. SQLAlchemy conecta la API con SQLite en un volumen persistente. El servicio de administracion consulta datos agregados y aplica los permisos en cada operacion. La evaluacion de enlaces utiliza el motor existente sin persistir los enlaces de prueba. La [guia tecnica](evaluation-center.md) incluye los diagramas de componentes, entidades y casos de uso.
