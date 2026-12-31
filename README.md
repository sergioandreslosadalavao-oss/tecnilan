# Tecnilan

Sistema web interno para la gestión de clientes, solicitudes, agenda y servicios técnicos de Tecnilan.

## Stack

- Python 3.13 + Django 5.2
- Base de datos: SQLite en desarrollo; PostgreSQL (Neon, plan gratuito) en producción
- HTMX para interacciones parciales (se agrega en la siguiente fase)
- Sin framework de estilos por ahora (HTML plano)

## Puesta en marcha

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

- Panel: http://127.0.0.1:8000/
- Admin de Django: http://127.0.0.1:8000/admin/
- Login del personal: http://127.0.0.1:8000/login/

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

- Variables de entorno (ver `.env.example`): `DJANGO_SECRET_KEY`, `DJANGO_DEBUG`, `DJANGO_ALLOWED_HOSTS`.
- Con `DJANGO_DEBUG=0` la app exige un `DJANGO_SECRET_KEY` propio (falla si queda la clave de desarrollo) y activa redirección HTTPS, cookies seguras, HSTS y cabecera `X-Forwarded-Proto` para el proxy de Render.
- El portal del cliente (`/mi-servicio/<token>/`) no se cachea y cada token es regenerable desde el detalle del cliente (admin).
- Contacto y aviso de tratamiento de datos (Ley 1581 de 2012) en `/contacto/`.

## Respaldos

```bash
# Exporta toda la base a backups/tecnilan-AAAAMMDD-HHMMSS.json (ignorado por git)
python manage.py backup_data
# Restaurar sobre una base migrada
python manage.py loaddata backups/tecnilan-AAAAMMDD-HHMMSS.json
```

En producción (Neon) usar además las ramas/restauración del panel de Neon; el comando `backup_data` sirve como respaldo lógico portable.

## Correo de confirmación

Al agendar una cita se envía un correo al cliente (si tiene email) con fecha, hora, técnico, dirección y su link privado. En desarrollo el backend de consola imprime el correo en la terminal; en producción configurar SMTP (variables en `.env.example`):

```
DJANGO_EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend
DJANGO_EMAIL_HOST=...
DJANGO_EMAIL_PORT=587
DJANGO_EMAIL_USE_TLS=1
DJANGO_EMAIL_HOST_USER=...
DJANGO_EMAIL_HOST_PASSWORD=...
DJANGO_DEFAULT_FROM_EMAIL=Tecnilan <no-reply@tudominio.com>
```

Opciones gratuitas típicas: Brevo o Resend (verificar remitente) o Gmail SMTP con contraseña de aplicación. Si el envío falla, la cita se guarda igual y el error queda en el log.

### Gmail (cuenta de la empresa)

1. En la cuenta de Google activar la verificación en dos pasos.
2. Ir a Cuenta de Google → Seguridad → Contraseñas de aplicaciones y crear una (por ejemplo "Tecnilan web").
3. Copiar los 16 caracteres y crear un archivo `.env` en la raíz del proyecto (ignorado por git) con:
   `DJANGO_EMAIL_BACKEND=django.core.mail.backends.smtp.EmailBackend`, `DJANGO_EMAIL_HOST=smtp.gmail.com`, `DJANGO_EMAIL_PORT=587`, `DJANGO_EMAIL_USE_TLS=1`, `DJANGO_EMAIL_HOST_USER`, `DJANGO_EMAIL_HOST_PASSWORD`, `DJANGO_DEFAULT_FROM_EMAIL`.
4. Reiniciar el servidor: `settings.py` carga `.env` automáticamente.

## Páginas legales

- `/politica-de-privacidad/` — Política de tratamiento de datos personales (Ley 1581 de 2012; contenido mínimo del Decreto 1074 de 2015). Falta completar dirección comercial del responsable antes de publicar.
- `/terminos/` — Términos y condiciones de uso del sitio.

## Ramas

- `main` — base estable (producción).
- `develop` — integración de funcionalidades terminadas.
- `qa` — rama de pruebas/QA creada desde `develop`.
- `feature/<nombre>` — una rama por funcionalidad o corrección, creada desde `develop`, con sus tests; se integra a `develop` y luego se valida en `qa`.
