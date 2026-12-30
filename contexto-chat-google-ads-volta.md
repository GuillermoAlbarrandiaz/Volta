# Contexto: informe semanal de Google Ads de Volta (chat del 28/12/2026)

Este documento recoge todo lo ocurrido en este chat: qué es el chat, qué datos hay de la cuenta y de la campaña, qué pide la tarea programada, qué pasó al ejecutarla y qué datos se llegaron a leer. Es solo contexto. No contiene normas.

---

## 1. Origen del chat

- El chat no lo inició una persona escribiendo. Lo abrió una **tarea programada** (trigger) de la cuenta de Guillermo.
  - `trigger_id`: `trig_01Qp7YbNdqG8awaU8yBUu11t`
  - Hora prevista: lunes 28/12/2026, 11:56:00 UTC
  - Hora real de ejecución: lunes 28/12/2026, 12:51:24 UTC
  - Sesión: https://claude.ai/code/session_01F2EuYQnDAVWxJz1LCc7Pbh
- Entorno de ejecución:
  - Contenedor en la nube; directorio de trabajo `/home/claude/volta`, que es un repositorio git.
  - El acceso a GitHub está limitado al repo `guillermoalbarrandiaz/volta`.
- El ordenador vinculado era el Mac de Guillermo (`guillermos-macbook-pro-local`). Se accedía a él con las herramientas del navegador integrado de la app de escritorio de Claude (`mcp__remote-devices__Claude_Browser__*`).
- Navegador preferido configurado: el navegador integrado.
- Después del informe, Guillermo escribió el 30/12/2026 pidiendo este archivo .md.

---

## 2. Negocio

- **Volta**: BCN Volta Management S.L.U.
- Actividad: gestión de alquileres en Barcelona.
- Web: voltabcn.com
- Destinatario de los informes: **Guillermo**, en español.

---

## 3. Cuenta de Google Ads

- Nombre: **"Volta BCN"**
- `ocid=8675532474`
- ID de cliente: **537-052-1003**
- Otros parámetros que añadió Google a la URL al cargar: `euid=6654241366`, `__u=7759549734`, `uscid=8675532474`, `__c=5319640426`
- La zona horaria de la cuenta es (GMT+01:00) hora de Europa central, la de Madrid.
- En el navegador integrado del Mac la sesión de Google Ads ya estaba iniciada. Se entró sin login ni verificación.

### URLs (con `&authuser=0`)

| Sección | URL |
|---|---|
| Campañas | https://ads.google.com/aw/campaigns?ocid=8675532474&authuser=0 |
| Grupos de anuncios | https://ads.google.com/aw/adgroups?ocid=8675532474&authuser=0 |
| Palabras clave | https://ads.google.com/aw/keywords?ocid=8675532474&authuser=0 |
| Términos de búsqueda | https://ads.google.com/aw/keywords/searchterms?ocid=8675532474&authuser=0 |
| Conversiones | https://ads.google.com/aw/conversions?ocid=8675532474&authuser=0 |
| Facturación (transacciones) | https://ads.google.com/aw/billing/transactions?ocid=8675532474&authuser=0 |
| Promociones | https://ads.google.com/aw/billing/promotions?ocid=8675532474&authuser=0 |

---

## 4. Configuración de la campaña

- **Campaña**: "Propietarios Barcelona - Búsqueda"
- Tipo: solo red de Búsqueda; ubicación: Barcelona.
- Fechas: del **22/12/2026 al 30/04/2027**.
- Puja: **Maximizar clics** con **CPC máximo de 3 €**.
- **Grupos de anuncios**: Gestión integral, Alquiler de temporada y Valoración.
- **Presupuesto diario**:
  - Diciembre 2026: 9,80 €/día
  - Desde el 1/1/2027: 9,79 €/día, que da un máximo de unos 298 €/mes.
- **Tope total: 800 €**, repartido así:
  - 400 € de Volta
  - 400 € de crédito promocional de Google. La condición es gastar 400 € antes del 20/02/2027, y el crédito es válido 60 días.
- **Reglas automáticas de la cuenta**:
  - "Tope promo": pausa la campaña si el gasto total supera los 390 €.
  - Tope de diciembre: 97 €.
  - Reactivación el 1/1/2027.
- **Conversiones (contactos)**:
  1. Formulario web enviado
  2. Tasador completado
  3. Clic en WhatsApp
  4. Clic en teléfono

---

## 5. Lo que pide la tarea programada (texto original, resumido sin perder nada)

- Rol: el analista de Google Ads de Volta. Todo el informe va en español para Guillermo.
- **Informe semanal**: de lunes a domingo de la semana anterior, en hora de Madrid. Los datos se leen directamente en el navegador integrado de Claude, leyendo antes el skill `built-in-browser`.
- **Solo lectura**: no se cambia nada en Google Ads. Si una página pide inicio de sesión, verificación o CAPTCHA, no se intenta y se dice.
- Selector de fechas: la semana anterior, la semana previa a esa (para comparar) y "Desde siempre".
- Contenido, claro y accionable, en unas 400 palabras como máximo:
  1. **Tabla de la semana frente a la semana anterior**: coste (€), impresiones, clics, CTR, CPC medio, contactos totales y por tipo, coste por contacto y tasa de conversión (contactos/clics).
  2. **Embudo**: impresiones → clics → contactos, con el dinero invertido, el coste por clic y el coste por contacto.
  3. **Por grupo de anuncios**: coste, clics, contactos y coste por contacto; cuál funciona mejor y cuál peor.
  4. **Palabras clave y términos de búsqueda**: los 5 que más gastan, los que traen contactos y una lista concreta de términos irrelevantes para excluir.
  5. **Dinero**: gasto acumulado, cobros a la tarjeta en la semana, estado de la promoción (400 € propios y crédito) y proyección.
  6. **Recomendación en 3 puntos**, sin aplicarla. Ejemplos: excluir términos, mover presupuesto entre grupos, cambiar la puja a Maximizar conversiones cuando haya 15–20 contactos, o mantener, subir o bajar la inversión.
- Inicio del informe: "⚠️ ALERTA:" si hay anuncios sin publicarse o rechazados, o si la campaña está pausada. Si no, un titular de una línea con el resultado de la semana.
- Entrega: la respuesta final es el informe y se envía por email a Guillermo. Si no se puede acceder al ordenador o a Google Ads, se dice exactamente qué falló.

---

## 6. Qué pasó en la ejecución del 28/12/2026

1. Se cargó el skill `anthropic-skills:built-in-browser` y las herramientas del navegador integrado.
2. Se abrió la página de campañas (`navigate`), que cargó bien. Título: "Campañas - Volta BCN - Google Ads", con la sesión iniciada.
3. Se leyó el texto de la página (`get_page_text`) con el rango de fechas por defecto, **18/11/2026 – 28/12/2026**. No se cambió el rango.
4. Al pedir una captura de pantalla para usar el selector de fechas, el Mac **no respondió en 124 s** (timeout).
5. El siguiente intento (`find`) devolvió: *"The device this session is bound to is not connected to the bridge"*. El Mac probablemente estaba dormido o sin conexión, o la app de Claude estaba cerrada.
6. Las herramientas `mcp__remote-devices__*` desaparecieron de la sesión. No se usó otro navegador (Chrome ni el navegador en la nube) porque la tarea pedía el integrado.
7. No se modificó nada en Google Ads.
8. Se envió a Guillermo una notificación push y email con el resumen del fallo y los datos parciales. La respuesta final fue un informe parcial que empezaba con ⚠️ y explicaba el fallo.

---

## 7. Datos leídos

Rango por defecto: 18/11/2026 – 28/12/2026. Como la campaña empezó el 22/12, en la práctica son los datos del **22 al 28/12/2026**, con el día 28 incompleto.

**Campaña "Propietarios Barcelona - Búsqueda"**

| Métrica | Valor |
|---|---|
| Presupuesto | 9,80 €/día |
| Nivel de optimización | 76,7 % |
| Tipo | Búsqueda |
| Conversiones | 0,00 |
| Tasa de conversión | 0,00 % |
| Coste/conv. | 0,00 € |
| Impresiones | 896 |
| Clics | 82 |
| CTR | 9,15 % |
| Coste | 65,59 € |
| CPC medio (calculado: 65,59 / 82) | ≈ 0,80 € |

- Los totales de "todas las campañas" y de la cuenta coinciden: es la única campaña, 1 de 1.
- La columna "Estado" salió vacía en el texto extraído, así que **no se pudo confirmar** si la campaña o los anuncios están activos, limitados, rechazados o pausados.
- El gráfico mostraba "CPC medio" como serie temporal del 18/11 al 28/12/2026.
- Aviso de la página: los informes no se generan en tiempo real.

### Qué no se pudo leer

- Estado de la campaña y de los anuncios
- La semana exacta del 21 al 27/12 y la semana anterior. La campaña empezó el 22/12, así que la semana del 14 al 20/12 no tiene datos.
- Grupos de anuncios, palabras clave y términos de búsqueda
- Conversiones por tipo y estado de las acciones de conversión
- Facturación (cobros a la tarjeta) y estado de la promoción

---

## 8. Observaciones del informe parcial

- **0 contactos con 82 clics**: puede ser normal en la primera semana, o puede que alguna acción de conversión no esté registrando. En el informe se sugirió comprobar en Conversiones que las 4 acciones aparezcan como "Registrando".
- **Gasto de diciembre**: 65,59 € de los 97 € del tope, a unos 9,4 €/día. Con ese ritmo, diciembre debería cerrar por debajo del tope a 31/12.
- Para tener el informe completo hace falta que el Mac esté despierto, conectado y con la app de Claude abierta, y volver a lanzar la tarea.

---

## 9. Petición de Guillermo después del informe (30/12/2026)

> "Quiero que generes un archivo .MD de todo lo que hemos hablado en este chat para pasárselo a Claude Code en un brain, quiero todo el contexto, no establezcas normas, las normas van en el brain, trae todo el contexto, no te dejes nada."

Este archivo es la respuesta a esa petición.
