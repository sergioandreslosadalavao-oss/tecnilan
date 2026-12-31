# Plan de trabajo y aprendizaje — Tecnilan

Este documento es tu guía personal para aprender mientras construimos el sistema. Cada fase indica el objetivo, los conceptos que vas a practicar, el entregable y un ejercicio que haces tú. El detalle técnico de especificaciones y tareas vive en `odd/tasks/tecnilan-mvp.md`.

## Estado general (2026-12-30)

| Fase | Tema | Código | Ejercicio tuyo |
|------|------|--------|----------------|
| 0 | Esqueleto | Completada | — |
| 1 | Fundamentos de Django | Base lista (Fase 0) | pendiente |
| 2 | Clientes y equipos | Implementada | pendiente |
| 3 | Solicitudes | Implementada | pendiente |
| 4 | Agenda y citas | Implementada | pendiente |
| 5 | Trabajo técnico y cierre | Implementada | pendiente |
| 6 | Vista del cliente (token) | Implementada | pendiente |
| 7 | Configuración y catálogo | Parcial (falta catálogo) | pendiente |
| 8 | Seguridad, datos y pruebas | Implementada (+ login por rol, correo, legales) | pendiente |
| 9 | Despliegue sin costo | Pendiente | pendiente |
| 10 | WhatsApp (opcional) | Pendiente | pendiente |

**Siguiente trabajo acordado:** actualización de documentación (hecha) y después **frontend/estilos**. El repositorio está en https://github.com/sergioandreslosadalavao-oss/tecnilan con ramas `main` (estable), `develop` (integración), `qa` (pruebas) y `feature/<nombre>` por funcionalidad.

## Cómo trabajamos

1. **Una fase a la vez.** No se avanza a la siguiente hasta que la actual esté terminada y entendida.
2. **Primero la prueba, después el código.** Cada regla nueva se escribe como prueba que falla (RED), luego se implementa (GREEN), luego se ordena (REFACTOR).
3. **Cada fase tiene un ejercicio tuyo.** Yo genero la estructura y explico; tú escribes al menos una parte y me la muestras para revisarla con vos.
4. **Si algo no se entiende, se pregunta.** Copiar y pegar sin entender no cuenta como avanzar.
5. **Una entrega por vez.** Antes de pasar a la siguiente fase, correr todas las pruebas y dejar la rama limpia.

---

## Fase 0 — Esqueleto (COMPLETADA)

**Objetivo:** proyecto Django funcionando con los modelos base y login del personal.

**Hecho:**
- Proyecto Django 5.2 con apps `accounts`, `clients`, `service_requests`, `appointments`.
- Usuario personal con rol `admin` / `technician` (Jesús es admin y puede hacer tareas de técnico).
- Modelos: Cliente, Equipo, Solicitud, Cita, Comentario, Ítem de compra.
- Login del personal, panel mínimo y admin de Django con todos los modelos.
- 13 pruebas automáticas en verde (`.venv/bin/python manage.py test`).

**Lo que tienes que saber de esta base:**
- `AUTH_USER_MODEL = 'accounts.User'` reemplaza al usuario por defecto de Django.
- `can_manage_agenda()` decide si el usuario es administrador.
- `Client.access_token` es la llave del link privado del cliente.
- `Appointment.status` tiene 4 estados: `waiting`, `in_progress`, `done`, `cancelled`.

---

## Fase 1 — Fundamentos de Django

**Estado:** base de código lista (Fase 0); falta tu ejercicio y tu resumen.

**Objetivo:** entender el recorrido de una petición: URL → vista → plantilla, y cómo el ORM habla con la base.

**Conceptos:** proyecto vs. app, `settings.py`, `urls.py`, vistas, plantillas, ORM, migraciones, admin, shell.

**Entregable:** nada de código nuevo; un resumen tuyo de una página (o audio) explicando:
- Qué pasa desde que entras a `/login/` hasta que ves el panel.
- Qué es un modelo, qué es una migración y por qué la base no se toca a mano.

**Ejercicio tuyo:**
1. Levanta el servidor, ejecuta `createsuperuser` y entra a `/admin/`. Crea un cliente con un equipo.
2. En `python manage.py shell`: crea una solicitud y una cita con el ORM. Verifícalas en el admin.
3. Explica con tus palabras qué hace `path("", include("accounts.urls"))` y para qué sirve el token CSRF.

**Criterio de terminado:** explicas el recorrido con tus palabras y creaste los datos por shell.

---

## Fase 2 — Clientes y equipos (CRUD del panel)

**Estado: IMPLEMENTADA (commit 5ca40a3).** Se añadieron listado y búsqueda por nombre/teléfono, detalle, alta/edición de clientes, alta/edición de equipos en el detalle y desactivación lógica del cliente. El acceso se limita a usuarios autenticados con rol admin (o superusuario); la desactivación conserva equipos e historial. Hay pruebas de acceso por rol, validación de teléfono duplicado y operaciones del CRUD.

**Objetivo:** listar, buscar, crear, editar y desactivar clientes y equipos desde el panel interno.

**Conceptos:** vistas basadas en funciones y en clases, formularios de Django, plantilla base, validación, búsqueda por teléfono, primeras peticiones con HTMX.

**Entregable:**
- Pantallas de clientes (listado con búsqueda por nombre/teléfono, detalle con sus equipos, alta y edición).
- Alta/edición de equipos dentro del detalle del cliente.
- Solo el rol `admin` entra a esta sección.
- Pruebas: permisos por rol y validación del teléfono único.

**Ejercicio tuyo:** escribir el formulario y la vista del alta de cliente, y una prueba que verifique que un `technician` no puede entrar.

**Criterio de terminado:** puedes crear un cliente con dos equipos desde el panel y un técnico recibe un rechazo.

---

## Fase 3 — Solicitudes (manual y web)

**Estado (2026-12-30):** implementada (commit d78f9dc): formulario público `/solicitud/`, alta manual del admin `/solicitudes/nueva/`, listado `/solicitudes/`, consentimiento Ley 1581 y teléfono normalizado. La vista del cliente con token es la Fase 6.

**Objetivo:** registrar solicitudes desde llamada/WhatsApp (lo hace el admin) y desde un formulario público web (lo hace el cliente).

**Conceptos:** formularios y validaciones, búsqueda/creación de cliente por teléfono sin duplicar, transacciones, URL con token, estados de la solicitud.

**Entregable:**
- Alta manual de solicitud por el admin, registrando `channel` (llamada/WhatsApp/web).
- Formulario público de solicitud (sin login) con casilla de consentimiento de tratamiento de datos (Ley 1581).
- Creación automática del cliente y del equipo si no existen; si el teléfono ya existe, se reutiliza el cliente.
- Las solicitudes nacen en `pending_review`.
- Pruebas: no se duplica un cliente con el mismo teléfono; el formulario público no crea citas.

**Ejercicio tuyo:** el formulario público y su plantilla.

**Criterio de terminado:** un cliente deja una solicitud desde la web y aparece pendiente en el panel.

---

## Fase 4 — Agenda y citas

**Estado (2026-12-30):** implementada (commit 89e0387): agenda con permisos admin/técnico, cita desde solicitud (confirma la solicitud), validación de horario de apertura y cruces por técnico, cancelar/editar solo admin, técnico solo cambia estado de sus citas.

**Objetivo:** que el admin convierta una solicitud en cita confirmada, asigne técnico y controle la agenda.

**Conceptos:** reglas de negocio, permisos personalizados, decoradores/mixins, detección de superposición de horarios, transacciones, estados de la cita.

**Entregable:**
- El admin confirma una solicitud: elige fecha/hora, técnico y duración estimada, y crea la cita en `waiting`. La solicitud pasa a `confirmed`.
- El admin puede descartar la solicitud (`discarded`).
- Advertencia de conflicto si el técnico ya tiene otra cita que se superpone (regla provisional; los márgenes serán configurables).
- Solo el admin puede crear, reprogramar y cancelar citas.
- El técnico ve solo sus citas y puede marcar `in_progress` y `done`; no puede tocar la agenda ni cancelar.
- Pruebas: un técnico no modifica agenda; un admin no puede cancelar por un técnico; conflicto de horario detectado.

**Ejercicio tuyo:** la regla de superposición de horarios como función con pruebas (test-first).

**Criterio de terminado:** el flujo solicitud → cita confirmada funciona con permisos correctos.

---

## Fase 5 — Trabajo técnico y cierre

**Estado (2026-12-30):** implementada (commit 98d4ea1): detalle `/agenda/<pk>/`, cierre editable por admin o técnico asignado, lista de compras y comentarios con autor.

**Objetivo:** que el técnico documente el servicio y registre lo que hay que comprar.

**Conceptos:** formsets, campos de solo escritura/lectura, restricciones de integridad, comentarios con autoría polimórfica (usuario o cliente).

**Entregable:**
- Al marcar `in_progress` la cita guarda la hora de inicio; al marcar `done` se calcula la duración real si no se cargó a mano.
- Campos de cierre: diagnóstico, trabajo realizado, recomendaciones.
- Lista de compras (`PurchaseItem`) por cita.
- Comentarios visibles para admin, técnico y cliente, con autor correcto.
- Pruebas: el comentario exige exactamente un autor; el técnico no cambia datos de agenda.

**Ejercicio tuyo:** la vista de cierre del servicio para el técnico.

**Criterio de terminado:** una cita se cierra con todo su detalle y un comentario aparece en el hilo.

---

## Fase 6 — Vista del cliente (link privado)

**Estado (2026-12-30):** implementada (commit de6b863): portal del cliente por token en `/mi-servicio/<token>/`, solo lectura + comentarios, regeneración de link desde el detalle del cliente.

**Objetivo:** que el cliente consulte sus citas, comentarios y lista de compras sin contraseña.

**Conceptos:** acceso por token, seguridad de enlaces (no adivinables, regenerables), minimización de datos.

**Entregable:**
- Ruta `/mi-servicio/<token>/` que muestra solo los datos de ese cliente: sus citas, comentarios y lista de compras (solo lectura).
- El cliente puede agregar comentarios; no edita nada más.
- Token inválido o cliente inactivo: respuesta 404.
- Pruebas: el token no muestra datos de otro cliente; no hay edición.

**Ejercicio tuyo:** la vista y el template del link privado.

**Criterio de terminado:** un cliente abre su link y ve lo suyo sin ver nada ajeno.

---

## Fase 7 — Configuración y catálogo

**Estado parcial (2026-12-30):** horario de apertura implementado y editable en `/admin/` (modelo `OpeningHours`, commit 9295df4: lun–vie 07:00–12:00 y 14:00–18:00, sáb 08:00–13:00). Duraciones y márgenes configurables en `/admin/` → *Configuración de agenda* (`AgendaConfig`, commit 9267101, duración por defecto 60 min, margen 0 min). Falta el catálogo de servicios/tipos de electrodoméstico.

**Objetivo:** dejar configurables los datos que decidimos aplazar (horarios, duraciones, márgenes, catálogo de servicios y tipos de electrodoméstico).

**Conceptos:** modelos de configuración, admin, valores por defecto, permisos.

**Entregable:**
- Modelo de configuración de agenda (días y horarios de atención, duración por defecto, margen entre citas) editable por el admin, con valores provisionales.
- Catálogo de servicios con tipo (preventivo/correctivo) y duración referencial.
- El cálculo de conflictos usa la configuración.

**Ejercicio tuyo:** el modelo de configuración y su pantalla de edición.

**Criterio de terminado:** cambiar un horario en el panel cambia la advertencia de conflictos sin tocar código.

---

## Fase 8 — Seguridad, datos y pruebas

**Estado (2026-12-30):** implementada (commit 5f21755): settings de producción, portal sin caché, `/contacto/` con aviso Ley 1581, respaldo con `backup_data`, `.env.example`. Añadidos posteriores: login separado por rol (`/login/` admin y `/login/tecnico/`, commit 5d3440d), correo de confirmación de cita con Gmail SMTP (commits 9ddad7d y 337e3c4) y páginas `/politica-de-privacidad/` (Ley 1581 de 2012) y `/terminos/`. Suite: 91 pruebas en verde.

**Objetivo:** cerrar los requisitos no funcionales del documento.

**Conceptos:** matriz de permisos, pruebas por rol, variables de entorno, hardening, respaldos, Ley 1581 de 2012.

**Entregable:**
- Matriz de permisos implementada y probada (admin, técnico, cliente con token).
- Consentimiento de datos guardado con fecha en la solicitud web.
- Revisión de `check --deploy` y ajustes (DEBUG por variable, ALLOWED_HOSTS, HTTPS en producción).
- Plan de respaldo: `pg_dump` semanal desde GitHub Actions a artefacto privado.
- Pruebas: cada acción sensible rechazada para quien no tiene permiso.

**Ejercicio tuyo:** listar los permisos por role y crear dos pruebas de rechazo.

**Criterio de terminado:** la suite cubre los permisos y no hay secretos en el repositorio.

---

## Fase 9 — Despliegue sin costo

**Estado:** pendiente (T9).

**Objetivo:** publicar el sistema en internet gastando 0.

**Conceptos:** WSGI y gunicorn, archivos estáticos, variables de entorno, PostgreSQL gestionado, plataforma como servicio (Render), dominio y HTTPS.

**Entregable:**
- Base PostgreSQL en Neon (plan gratuito) con las migraciones aplicadas.
- App en Render (plan gratuito) con gunicorn, estilos y variables de entorno configuradas.
- URL pública con HTTPS; comprobación de que el login y el panel funcionan.
- Documento de despliegue en `docs/`.

**Ejercicio tuyo:** hacer el primer despliegue paso a paso y explicar qué es un cold start.

**Criterio de terminado:** el sistema se usa desde la URL pública.

---

## Fase 10 — WhatsApp (opcional, al final)

**Estado:** pendiente (T10).

**Objetivo:** recibir mensajes del número empresarial mediante la API oficial (Meta Cloud API) sin costo.

**Conceptos:** webhooks, validación de firma, idempotencia, tokens y secretos, ventana de atención de 24 h, plantillas.

**Entregable:**
- Webhook que recibe mensajes y crea una solicitud pendiente asociada al cliente por teléfono.
- Procesamiento sin duplicados (mismo evento recibido dos veces).
- Envío de confirmaciones solo cuando el admin confirme la cita.
- Pruebas con eventos simulados.

**Ejercicio tuyo:** el endpoint del webhook con su prueba de deduplicación.

**Criterio de terminado:** un mensaje de prueba crea una solicitud sin duplicados.

---

## Recursos recomendados

- Tutorial oficial de Django: https://docs.djangoproject.com/en/5.2/intro/tutorial01/
- Documentación de Django: https://docs.djangoproject.com/en/5.2/
- Documentación de HTMX: https://htmx.org/docs/
- MDN — HTTP: https://developer.mozilla.org/es/docs/Web/HTTP
- Documento maestro de requisitos del proyecto (``TECNILAN_Documento_Maestro_Analisis_Requisitos_v0_1.docx``)

## Regla de oro

Una fase a la vez. Si una prueba falla, primero se entiende por qué; después se arregla.
