from pathlib import Path, PurePosixPath

from django.conf import settings
from django.core.files import File
from django.core.management.base import BaseCommand, CommandError

from core.models import Post


class Command(BaseCommand):
    help = 'Copia a Cloudinary los archivos locales asociados a publicaciones.'

    def add_arguments(self, parser):
        parser.add_argument('--source', required=True, help='Carpeta media local que contiene los archivos.')

    def handle(self, *args, **options):
        if not settings.CLOUDINARY_URL:
            raise CommandError('Configura CLOUDINARY_URL antes de copiar archivos.')

        source_root = Path(options['source']).resolve()
        if not source_root.is_dir():
            raise CommandError(f'No existe la carpeta de archivos: {source_root}')

        storage = Post._meta.get_field('attachment').storage
        migrated_count = 0

        for post in Post.objects.all().iterator():
            updated_fields = []
            for field_name in ('cover_image', 'attachment'):
                field_file = getattr(post, field_name)
                if not field_file:
                    continue

                relative_path = PurePosixPath(field_file.name)
                if relative_path.is_absolute() or '..' in relative_path.parts:
                    raise CommandError(f'Ruta de archivo no válida en publicación {post.pk}: {field_file.name}')

                source_file = (source_root / Path(*relative_path.parts)).resolve()
                if source_root not in source_file.parents:
                    raise CommandError(f'Ruta de archivo fuera de la carpeta de origen: {field_file.name}')

                if storage.exists(field_file.name):
                    continue

                if not source_file.is_file():
                    raise CommandError(f'No se encontró el archivo de la publicación {post.pk}: {source_file}')

                with source_file.open('rb') as uploaded_file:
                    stored_name = storage.save(field_file.name, File(uploaded_file))

                setattr(post, field_name, stored_name)
                updated_fields.append(field_name)
                migrated_count += 1

            if updated_fields:
                post.save(update_fields=[*updated_fields, 'updated_at'])

        self.stdout.write(self.style.SUCCESS(f'Archivos copiados a Cloudinary: {migrated_count}'))
