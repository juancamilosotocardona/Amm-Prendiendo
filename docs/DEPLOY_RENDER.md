# Almacenamiento persistente en Render

La aplicación usa PostgreSQL para categorías, publicaciones y cuentas, y Cloudinary para los archivos que se cargan. En desarrollo sigue usando SQLite y la carpeta `media/`.

## Configuración

1. Crea una cuenta de Cloudinary y copia su `CLOUDINARY_URL` desde el panel de credenciales.
2. Despliega este Blueprint de Render. La base de datos `basic-256mb` es un servicio de pago con datos persistentes; evita usar una base gratuita temporal para contenido que no quieres perder.
3. En Render, configura `CLOUDINARY_URL` en las variables de entorno del servicio web antes de iniciar la aplicación. No guardes ese valor en el repositorio.
4. Render instala las dependencias, ejecuta las migraciones y luego inicia Gunicorn. No elimines la base de datos ni la cuenta de Cloudinary si quieres conservar el contenido y los archivos.

## Copiar el contenido existente desde SQLite

Antes de desplegar el cambio, exporta la base de datos que realmente contiene el contenido publicado. Desde la instancia/entorno que tiene el SQLite actual, ejecuta:

```powershell
python manage.py dumpdata --natural-foreign --natural-primary --exclude=contenttypes --exclude=auth.permission -o backup.json
```

Este espacio de trabajo tiene cero publicaciones en su `db.sqlite3` local. Si el sitio publicado tiene contenido, no asumas que esa base local lo contiene: exporta el fixture desde el servicio que actualmente lo muestra y conserva el archivo de forma segura antes de cambiar la configuración.

Después del primer despliegue, usa la URL externa de PostgreSQL de Render para cargarlo desde el equipo donde está el archivo. En PowerShell, configura temporalmente las variables para la base de producción y Cloudinary; no las guardes en el repositorio:

```powershell
$env:DEBUG = "False"
$env:DJANGO_SECRET_KEY = "<clave-segura>"
$env:DATABASE_URL = "<URL-externa-de-PostgreSQL>"
$env:CLOUDINARY_URL = "<URL-de-Cloudinary>"
python manage.py loaddata backup.json
```

No publiques `backup.json`: puede contener datos de cuentas. Guárdalo de forma segura y elimínalo cuando confirmes la importación.

Las referencias a archivos quedan en la base de datos, pero los bytes que estaban en `media/` no se incluyen en el fixture. Antes de retirar el almacenamiento antiguo, copia sus archivos a Cloudinary desde ese mismo equipo. Con las variables anteriores configuradas, ejecuta:

```powershell
python manage.py migrate_media_to_cloudinary --source .\media
```

Si ya no tienes esos archivos, las publicaciones seguirán existiendo, pero esos adjuntos no podrán recuperarse desde el fixture.

## Comprobación

En Render, confirma que `DATABASE_URL` está conectado a `amm-prendiendo-db` y que `CLOUDINARY_URL` está configurado. Publica una prueba, reinicia el servicio y comprueba que tanto la publicación como su archivo siguen disponibles.
