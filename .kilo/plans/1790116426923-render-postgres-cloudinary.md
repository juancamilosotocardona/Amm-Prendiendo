# Plan: Producción en Render (PostgreSQL + Cloudinary)

## Objetivo
Persistir datos y archivos en servicios externos gratuitos, sin cambiar diseño ni funcionalidades.

## Cambios propuestos

### 1. Dependencias (`requirements.txt`)
Agregar:
- `psycopg[binary]` (PostgreSQL)
- `dj-database-url` (leer `DATABASE_URL`)
- `django-cloudinary-storage` (almacenar `cover_image` y `attachment` en Cloudinary)

### 2. `config/settings.py`
- Reemplazar SQLite por PostgreSQL cuando exista `DATABASE_URL`; mantener SQLite local como fallback.
- Configurar `STORAGES['default']` con `MediaCloudinaryStorage` cuando existan `CLOUDINARY_URL`; mantener `FileSystemStorage` local.
- Añadir `MEDIA_URL` dinámico de Cloudinary en producción.
- No tocar plantillas, CSS ni JS.

### 3. `render.yaml`
- Agregar variable `DATABASE_URL` desde base de datos PostgreSQL administrada por Render.
- Agregar `CLOUDINARY_URL` (placeholder para configurar en el dashboard).
- Crear base PostgreSQL gratuita en el mismo blueprint.
- Mantener `collectstatic` y `migrate`.

### 4. Migración de datos actuales (SQLite -> PostgreSQL)
Documentar pasos:
1. Exportar local: `python manage.py dumpdata --natural-foreign --natural-primary -o backup.json`.
2. Subir `backup.json` al servicio o cargarlo por shell.
3. En Render: `python manage.py loaddata backup.json`.
4. No sobrescribir datos existentes; `loaddata` actualiza por PK.

### 5. Verificación
- `python manage.py check`
- `python manage.py migrate --plan`
- Pruebas locales con SQLite.
- Checklist de variables en Render.

## Riesgos / notas
- Cloudinary free tiene límites de ancho de banda; archivos grandes pueden agotar cuota.
- Render free suspende el servicio; PostgreSQL y Cloudinary sí persisten.
- `loaddata` requiere que el JSON corresponda al mismo esquema.
- No se modifica el diseño visual.

## Archivos a editar
- `requirements.txt`
- `config/settings.py`
- `render.yaml`
- Nuevo: `docs/DEPLOY_RENDER.md` (pasos de despliegue y migración)

## Preguntas pendientes
- Ya respondida: conservar datos actuales.