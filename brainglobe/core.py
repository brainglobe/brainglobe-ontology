from .utils import open_json
from pathlib import Path


class Atlas:
    def __init__(self, path):
        self.root = Path(path)
        self.metadata = open_json(self.root / "atlas_metadata.json")

        for attr in ["name", "shape", "resolution"]:
            self.__setattr__(attr, self.metadata[attr])

        self.structures = open_json(self.root / "structures.json")

        self._reference = None
        self._annotated = None
        self._hemispheres = None
