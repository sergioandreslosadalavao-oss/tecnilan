# Tecnilan

Sistema web interno para la gestión de clientes, solicitudes, agenda y servicios técnicos de Tecnilan.

## Stack

- Python 3.13 + Django 5.2
- Base de datos: SQLite en desarrollo; PostgreSQL (Neon, plan gratuito) en producción
- HTMX para interacciones parciales (pendiente, se agrega con el frontend)
- Sin framework de estilos por ahora (HTML plano; estilos/frontend es el siguiente trabajo)

## Puesta en marcha

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
cp .env.example .env   # opcional en desarrollo; editar credenciales reales
python manage.py runserver
```

Rutas principales (desarrollo en `http://127.0.0.1:8000`):

| Ruta | Quién entra | Uso |
|------|-------------|-----|
| `/` | personal con sesión | panel (admin ve todo; técnico solo sus citas) |
| `/login/` | rol **admin** | entrada de administradores → redirige a `/` |
| `/login/tecnico/` | rol **técnico** | entrada de técnicos → redirige a `/agenda/` |
| `/admin/` | staff/superusuario | admin de Django (usuarios, configuración, datos) |
| `/solicitud/` | público | formulario de solicitud sin login (consentimiento Ley 1581) |
| `/contacto/` | público | contactos de la empresa y aviso de datos |
| `/politica-de-privacidad/` | público | política de tratamiento de datos (Ley 1581 de 2012) |
| `/terminos/` | público | términos de uso del sitio |
| `/mi-servicio/<token>/` | cliente con su enlace privado | citas, lista de compras y comentarios de ese cliente |
| `/agenda/` | personal con sesión | agenda (admin: todo; técnico: solo sus citas) |

**Roles:** se crean desde `/admin/` → *Accounts → Usuarios* (campo *Rol*: `Administrador` o `Técnico`; los técnicos no necesitan *Staff status*). El rol se guarda en la base; cada vista lo valida en el servidor. El login separado por rol rechaza al rol equivocado sin iniciar sesión.

## Pruebas

```bash
.venv/bin/python manage.py test
```

## Estructura

- `accounts/` — usuario del personal (`admin` / `technician`), login y panel inicial
- `clients/` — `Client`, `Equipment`
- `service_requests/` — `ServiceRequest` (solicitud)
- `appointments/` — `Appointment` (cita), `Comment`, `PurchaseItem`
- `config/` — configuración del proyecto (settings, URLs)
- `templates/` — plantillas HTML
- `docs/` — documentación del proyecto
- `odd/tasks/` — seguimiento de especificaciones y tareas

## Documentación

- `docs/PLAN_DE_TRABAJO.md` — plan de aprendizaje y fases del proyecto
- `odd/tasks/tecnilan-mvp.md` — especificaciones, tareas y bitácora del MVP
- `TECNILAN_Documento_Maestro_Analisis_Requisitos_v0_1.docx` — documento de requisitos original (v0.1)

## Configuración y seguridad

- Variables de entorno (ver `.env.example`): `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS` y las del correo (`DJANGO_EMAIL_*`, `DJANGO_DEFAULT_FROM_EMAIL`).
- El archivo `.env` de la raíz se carga automáticamente al iniciar (`settings.py:_load_dotenv`), sin sobrescribir variables reales del entorno; está ignorado por git y se recomienda `chmod 600 .env`. Tras editarlo hay que reiniciar el servidor. En producción se pueden usar variables del hosting en lugar del archivo.
- Con `DJANGO_DEBUG=0` la app exige un `DJANGO_SECRET_KEY` propio (falla si queda la clave de desarrollo) y activa redirección HTTPS, cookies seguras, HSTS y cabecera `X-Forwarded-Proto` para el proxy de Render.
- El portal del cliente (`/mi-servicio/<token>/`) no se cachea y cada token es regenerable desde el detalle del cliente (admin).
- Contacto y aviso de tratamiento de datos (Ley 1581 de 2012) en `/contacto/`; política completa en `/politica-de-privacidad/` y términos en `/terminos/`.

## Respaldos

```bash
# Exporta toda la base a backups/tecnilan-AAAAMMDD-HHMMSS.json (ignorado por git)
python manage.py backup_data
# Restaurar sobre una base migrada
python manage.py loaddata backups/tecnilan-AAAAMMDD-HHMMSS.json
```

En producción (Neon) usar además las ramas/restauración del panel de Neon; el comando `backup_data` sirve como respaldo lógico portable.

## Correo de confirmación

Al agendar una cita (`/agenda/nueva/` o desde una solicitud) se envía un correo al cliente **si tiene email**, con fecha, hora, técnico, dirección y su link privado (`/mi-servicio/<token>/`). Si el cliente no tiene email no se envía nada; si el envío falla, la cita se guarda igual y el error queda en el log. En desarrollo, sin `.env`, el backend de consola imprime el correo en la terminal.

Configuración actual: **Gmail SMTP** con contraseña de aplicación, probado con la cuenta personal como cuenta de la empresa (`L23`). Las variables están en `.env` (raíz, ignorado por git) y `.env.example` las documenta:

```
DJANGO_EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
DJANGO_EMAIL_HOST=smtp.gmail.com
DJANGO_EMAIL_PORT=587
DJANGO_EMAIL_USE_TLS=1
DJANGO_EMAIL_HOST_USER=jlosadaruiz@gmail.com
DJANGO_EMAIL_HOST_PASSWORD=contraseña-de-aplicacion
DJANGO_DEFAULT_FROM_EMAIL=Tecnilan <jlosadaruiz@gmail.com>
```

### Pasar a la cuenta de la empresa

1. En la cuenta de Google (`jlosadaruiz@gmail.com`) activar la verificación en dos pasos.
2. Cuenta de Google → Seguridad → Contraseñas de aplicaciones → crear una (ej. "Tecnilan web") y copiar los 16 caracteres.
3. En `.env` cambiar solo `DJANGO_EMAIL_HOST_USER`, `DJANGO_EMAIL_HOST_PASSWORD` y `DJANGO_DEFAULT_FROM_EMAIL` por los de la empresa.
4. Reiniciar el servidor y probar:

```bash
.venv/bin/python manage.py send_test_email jlosadaruiz@gmail.com
```

Alternativas gratuitas al SMTP de Gmail: Brevo o Resend (verificar remitente).

## Próximos pasos

- **Frontend/estilos** (HTML plano + HTMX): es lo inmediato tras la actualización de documentación.
- **Pendientes funcionales**: catálogo de servicios/tipos de electrodoméstico (T7), pantalla de *Trabajadores* en el panel, correos de reprogramación/cancelación, dirección comercial del responsable en la política de privacidad.
- **T9** despliegue sin costo (Neon + Render) y **T10** WhatsApp Cloud API (opcional). Ver `odd/tasks/tecnilan-mvp.md`.

## Páginas legales

- `/politica-de-privacidad/` — Política de tratamiento de datos personales (Ley 1581 de 2012; contenido mínimo del Decreto 1074 de 2015). Falta completar dirección comercial del responsable antes de publicar.
- `/terminos/` — Términos y condiciones de uso del sitio.

## Ramas

- `main` — base estable (producción).
- `develop` — integración de funcionalidades terminadas.
- `qa` — rama de pruebas/QA creada desde `develop`.
- `feature/<nombre>` — una rama por funcionalidad o corrección, creada desde `develop`, con sus tests; se integra a `develop` y luego se valida en `qa`.

Repositorio: https://github.com/sergioandreslosadalavao-oss/tecnilan
