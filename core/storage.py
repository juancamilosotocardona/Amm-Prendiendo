from pathlib import PurePosixPath

from cloudinary_storage.storage import MediaCloudinaryStorage


class AmmMediaCloudinaryStorage(MediaCloudinaryStorage):
    def _get_resource_type(self, name):
        if PurePosixPath(name).suffix.lower() in {'.pdf', '.docx', '.pptx'}:
            return 'raw'
        return 'image'
