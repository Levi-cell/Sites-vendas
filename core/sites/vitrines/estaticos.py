import os

from django.contrib.staticfiles.finders import FileSystemFinder


class ArquivosDoProjetoFinder(FileSystemFinder):
    def find_location(self, root, path, prefix=None):
        # Django compara prefixos com o separador do sistema; as URLs usam '/'.
        return super().find_location(root, os.fspath(path).replace("/", os.sep), prefix)
