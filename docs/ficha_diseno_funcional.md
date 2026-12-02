# Ficha de Diseño Funcional

## 1. Problema de negocio
El equipo de atención de una tienda en línea responde a mano las consultas de postventa, sobre todo sobre devoluciones y envíos, buscando la política aplicable en un PDF de 40 páginas. Cada consulta toma cerca de 8 minutos y llegan unas 60 por semana (estimación), y las respuestas varían según quién conteste. Se espera que cualquier integrante del equipo obtenga en menos de un minuto una respuesta que diga qué política aplica y de dónde sale.

## 2. Requerimientos y alcance (MVP)
### Requerimientos funcionales
- RF-01: El sistema recibe una consulta de postventa en un endpoint y responde en JSON con la decisión, el motivo, la política citada y la respuesta al cliente.
- RF-02: Cada respuesta cita al menos una política, con el nombre del documento de origen.
- RF-03: El sistema calcula en código los días desde la entrega y aplica el plazo según la categoría del producto y el estado del pedido; si el pedido no existe, responde requiere_revision sin llamar al modelo.
- RF-04: El sistema responde el estado de envío de un pedido con los datos de la base de datos.
- RF-05: Una persona aprueba antes de confirmar un reembolso.
- RF-06: El sistema consulta el sistema de pedidos real de la empresa.
- RF-07: El servicio se levanta desde un contenedor Docker con un solo comando.
### Requerimientos no funcionales
- RNF-01: Rendimiento: el endpoint responde en menos de 15 segundos en al menos 9 de cada 10 consultas de prueba.
- RNF-02: Seguridad: en los registros de las 10 consultas de prueba no aparece el texto completo de la consulta ni de los documentos, solo longitudes y conteos.
- RNF-03: Calidad: al menos 8 de 10 respuestas del conjunto de prueba citan la política correcta.
### Alcance
Imprescindible: RF-01, RF-02, RF-03, RF-07
Deseable: RF-04, RF-05
Fuera de alcance: RF-06

## 3. Arquitectura de la solución
Diagrama: docs/diagrama_arquitectura_ficha.png

- Modelo: Gemini (API), con gemini-3.6-flash. La clave se lee de la variable GEMINI_API_KEY en el archivo .env.
- Vector store: Chroma, persistido en la carpeta vectorstore/ con las políticas indexadas.
- Orquestación: LangGraph coordina la recuperación, el filtro de inyección y la generación con citas.
- Exposición: servicio FastAPI con el endpoint POST /consultas.
- Empaquetado: imagen Docker que monta el índice como volumen. La clave entra al arrancar el contenedor y no queda dentro de la imagen.

## 4. Criterios de aceptación
- CA-01 (RF-01): Al enviar la pregunta "¿Cuál es el plazo para devolver un producto?" al endpoint POST /consultas, la respuesta es un JSON con los campos "decision", "motivo", "politica" y "respuesta".
- CA-02 (RF-01): Al enviar una consulta vacía, el servicio responde con código 422 y un error en JSON, y la consulta válida que se envía después responde con código 200.
- CA-03 (RF-02): Para la pregunta "¿Cuál es el plazo para devolver un producto?", el campo "politica" nombra el PDF de origen de la política y no está vacío.
- CA-04 (RF-02): Ante la pregunta "¿Venden tarjetas de regalo?", que las políticas no cubren, el campo "respuesta" dice que no encuentra la información y el campo "politica" va vacío.
- CA-05 (RF-03): Ante una consulta sobre el pedido "PED-9999", que no existe, la decisión es "requiere_revision" y el modelo no se llama (el contador de llamadas queda en 0).
- CA-06 (RF-03): Para el pedido "1042" (electrónica, entregado el 2026-10-05), consultado el 2026-10-22, el plazo calculado en código es de 17 días y la decisión es "rechazada".
- CA-07 (RF-07): Con el repositorio limpio y siguiendo solo el README, un solo comando levanta el contenedor y una consulta de prueba responde con código 200 en menos de 10 minutos desde el inicio.
- CA-08 (RNF-01): En las 10 consultas de prueba, al menos 9 responden en menos de 20 segundos.
- CA-09 (RNF-02): En los registros de las 10 consultas de prueba no aparece el texto completo de la consulta ni el de los documentos; solo aparecen longitudes y conteos.
- CA-10 (RNF-03): Al menos 8 de las 10 respuestas del conjunto de prueba citan la política correcta.

## 5. Plan de construcción por hitos
Horas disponibles: 20 h
Margen de imprevistos: 4 h
- H1 (3 h): Servicio FastAPI con el endpoint POST /consultas que responde JSON con decisión, motivo, política y respuesta. Cubre: RF-01. Se comprueba con: CA-01, CA-02.
- H2 (1 h): Reglas de plazo y estado del pedido en código; si el pedido no existe, responde requiere_revision sin llamar al modelo. Cubre: RF-03. Se comprueba con: CA-05, CA-06.
- H3 (1 h): Respuestas con política citada desde el índice Chroma persistido. Cubre: RF-02. Se comprueba con: CA-03, CA-04.
- H4 (3 h): Servicio empaquetado en un contenedor Docker con el índice montado como volumen. Cubre: RF-07. Se comprueba con: CA-07.
- H5 (6 h): Pruebas de latencia, de registros y de calidad de citas, documentación y ensayo de la defensa. Cubre: RNF-01, RNF-02, RNF-03. Se comprueba con: CA-08, CA-09, CA-10.
