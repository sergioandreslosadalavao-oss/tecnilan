# Tecnilan MVP — sistema web interno

Objective: construir el sistema web interno de Tecnilan (clientes, equipos, solicitudes, citas y trabajo técnico) con costo de infraestructura $0, con Django + HTMX y PostgreSQL.
Branch: `feature/tecnilan-mvp` | Test runner: `.venv/bin/python manage.py test` | Delivery: local work-unit commits (ask-on-risk).

## Specs

- **S1 — Roles del personal.** Hay dos trabajadores: Jesús (dueño, líder y técnico) y un segundo técnico. "jesus tiene que tener los permisos tanto e admin como de tecnico"; "por ahora dejemos a jesus tambien con el rol de administrador". Roles: `admin` (Jesús, único por ahora) y `technician`. El admin puede hacer todo lo del técnico. El admin ve la lista de trabajadores.
- **S2 — Acceso del cliente.** El cliente es un "usuario común" que puede pedir cita, ver sus citas, comentar y ver lo que se pidió. "no, la cita no queda agendada al instante, el admin tiene que agendar y confirmar la cita." Acceso sin contraseña: formulario público de solicitud + link privado con token por cliente (recomendación aceptada). El cliente no edita agenda ni cancela.
- **S3 — Cliente y equipo en la base.** `Cliente`: nombre (obligatorio), teléfono (obligatorio, identificador para reutilizar el registro), teléfono alternativo, email, dirección, ciudad/barrio, canal preferido, notas internas, `access_token`, activo, fechas. `Equipo` como ficha aparte con historial propio: "suena bien, si hagamsolo". Datos del equipo: tipo, marca, modelo, serial (opcionales). Consentimiento de tratamiento de datos (Ley 1581 de 2012) en el formulario público.
- **S4 — Modelo simplificado de solicitud y cita.** "diria que se ve major el modelo simplificado". `Solicitud`: `pending_review` → `confirmed` (se convirtió en cita) o `discarded`. `Cita`: `waiting` → `in_progress` → `done`, o `cancelled`. El trabajo (diagnóstico, comentarios, duración real, lista de compras) cuelga de la cita; sin orden de servicio aparte. Conserva canal de origen (web/llamada/WhatsApp).
- **S5 — Agenda y permisos.** Solo el admin agenda, confirma, reprograma y cancela: "solo el admin, ya que el admin recibe las llamadas de las personas que no puedan navegarse bien por la web". El técnico ve solo sus citas, marca el estado y "el tecnico no puede modificar las agendas ya establecidas por el administrador".
- **S6 — Cierre del servicio.** Al terminar, el técnico registra diagnóstico, trabajo realizado, recomendaciones y duración real, y deja la lista de lo que se necesitó comprar: "dejan una lista de lo que se se nescesito comprar".
- **S7 — Lista de compras visible por el cliente.** El cliente mira la lista y comprueba que lo que pidió se añadió a su servicio; no la edita. "si, alcanza con lo que vea".
- **S8 — Comentarios.** Se pueden añadir comentarios al servicio y "si, los pueden ver todo el mundo" (admin, técnico y cliente).
- **S9 — Agenda configurable.** Horario de atención definido: lunes a viernes 07:00–12:00 y 14:00–18:00; sábados 08:00–13:00; domingo cerrado (hora Colombia, `America/Bogota`). Se implementa como configuración editable por el admin. Duraciones y márgenes siguen pendientes. Siguen diferidos: catálogo de servicios y tipos de electrodoméstico, modalidad de WhatsApp y reportes. "eso lo podriamos dejar para despues? es lo unico que me falta por preguntar".
- **S10 — Costo $0 y stack.** Infraestructura gratis: "como este es un proyecto nescesito que planteemos soluciones que no cuesten dinero". Stack: Django 5.2 + HTMX + PostgreSQL (Neon free) en Render free. Sin Tailwind: "los estilos mas adelante los modificamos, ya que nome convence el tailwind". HTML plano por ahora.
- **S11 — Aprendizaje.** El proyecto es para aprender: "nescesesito que me ayudes tambien generando el plan de trabajo mio para que yo aprenda tambien, ya que este proyecto es para aprender". Guía en `docs/PLAN_DE_TRABAJO.md`.

## Tasks

| ID | Specs | Route | Status | Commit / evidence |
|----|-------|-------|--------|-------------------|
| T1 — Esqueleto Django, modelos base (User, Client, Equipment, ServiceRequest, Appointment, Comment, PurchaseItem), login del personal, panel mínimo y tests | S1, S3, S4 | inline | done | 669df47 — 13 tests GREEN |
| T2 — CRUD de clientes y equipos en el panel (solo admin) | S1, S3 | inline | done | 5b60b72 — listado/búsqueda, detalle, alta/edición, baja lógica, equipos; 20 tests GREEN |
| T3 — Solicitudes: alta manual del admin + formulario público web + token | S2, S3, S4 | inline | pending | |
| T4 — Agenda: confirmar solicitud → cita, técnico, conflicto de horario, permisos, estados | S4, S5, S9 | inline | pending | |
| T5 — Cierre técnico: diagnóstico, trabajo, recomendaciones, duración real, lista de compras, comentarios | S6, S8 | inline | pending | |
| T6 — Vista del cliente con token (citas, comentarios, lista de compras solo lectura) | S2, S7 | inline | pending | |
| T7 — Configuración de agenda y catálogo | S9 | inline | partial | 58e4052 — horario de apertura (OpeningHours, seed, admin, is_within_opening_hours); faltan duraciones/márgenes y catálogo |
| T8 — Seguridad, permisos, consentimiento Ley 1581, respaldos | S1, S2, S3 | inline | pending | |
| T9 — Despliegue sin costo (Neon + Render) | S10 | inline | pending | |
| T10 — WhatsApp Cloud API (opcional) | S9, S10 | inline | pending | |

## Log

- L1 (2026-12-24): "nescesito que actues como si fueses un desarrollador de software senior full stack y me ayudes a desarrollar el proyecto, llevo todo este tiempo sacando documentacion de un proyecto llamado tecnilan, ahora, nesceiso que analises el archivo en esta carpeta"
- L2 (2026-12-24): "como este es un proyecto nescesito que planteemos soluciones que no cuesten dinero"
- L3 (2026-12-24): roles y permisos descritos: "el sistema claramente lo usaran los tecnicos de que hacen el mantenimiento donde JESUS que es de paso el lider y 1 de los 2 trabajadores de la empresa entonces jesus tiene que tener los permisos tanto e admin como de tecnico, el administrador puede recibir las citas, agendar su cita mirar sus horarios como si fuera un sistema de agendas puede declarar cuando el servicio, esta en espera, esta en proceso, se cancelo, o se termino, tambien que el servicio tiene comentarios se pueden añadir, al finalizar el servicio, el admin puede mirar la lista de trabajadores, los trabajadores pueden mirar la lista de citas que tienen y tambien pueden marcar ya por fin el estado de la cita, el tecnico no puede modificar las agendas ya establecidas por el administrador y cuando terminen su servicio, dejan una lista de lo que se se nescesito comprar, etc..., el usuario de el comun puede agendar sus citas, mirar cuantas citas tienen, pueden hacer comentarios de los servicios, pueden mirar las cosas que se pidieron, y asi pueden rectificar las cosas que se pidieron"
- L4 (2026-12-24): "no, la cita no queda agendada al instante, el admin tiene que agendar y confirmar la cita."
- L5 (2026-12-24): "suena bien, si hagamsolo" (ficha `Equipo` aparte); "por ahora dejemos a jesus tambien con el rol de administrador"; "diria que se ve major el modelo simplificado"; "solo el admin, ya que el admin recibe las llamadas de las personas que no puedan navegarse bien por la web,"; "si, alcanza con lo que vea"; "si, los pueden ver todo el mundo"; "eso lo podriamos dejar para despues? es lo unico que me falta por preguntar".
- L6 (2026-12-24): "si, claro, nescesesito que me ayudes tambien generando el plan de trabajo mio para que yo aprenda tambien, ya que este proyecto es para aprender". Implementado T1: proyecto Django 5.2.20, apps accounts/clients/service_requests/appointments, login de personal, admin, 13 pruebas en verde. Plan de aprendizaje en `docs/PLAN_DE_TRABAJO.md`.
- L7 (2026-12-29): "a otra cosa, antes de continuar, ya me pasaron los horarios, los horarios son De 7 a12 De 2 a 6,Lunes a viernes,Sábados de 8 a 1 pm". Horario confirmado: lun–vie 07:00–12:00 y 14:00–18:00; sáb 08:00–13:00; dom cerrado. Revisión del repo: T2 (CRUD clientes/equipos) implementado en el árbol de trabajo sin commitear, 20 tests en verde; 2 templates con HTML malformado (`client_list.html` línea 8, `client_detail.html` línea 5).
- L8 (2026-12-29): "si dale" → corregidos los dos templates malformados, limpiado contexto sin usar en `client_detail`, T2 commiteado (5b60b72). Implementado T7 parcial: modelo `OpeningHours`, migraciones 0002/0003 (seed lun–vie 07:00–12:00 y 14:00–18:00, sáb 08:00–13:00), admin y helper `is_within_opening_hours` (conversión a hora Colombia); commit 58e4052; 29 tests en verde.
