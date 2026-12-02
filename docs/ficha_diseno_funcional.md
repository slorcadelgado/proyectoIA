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
[PENDIENTE]

## 5. Plan de construcción por hitos
[PENDIENTE]
