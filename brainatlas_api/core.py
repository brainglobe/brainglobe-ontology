from brainatlas_api.utils import open_json
from pathlib import Path
from structures.brainatlas_api.structure_tree import StructureTree


class Atlas:
    def __init__(self, path):
        self.root = Path(path)
        self.metadata = open_json(self.root / "atlas_metadata.json")

        # Class for structures:
        structures_list = open_json(self.root / "structures.json")
        self.structures = StructureTree(structures_list)

        # Cached loading of meshes:
        self.region_meshes_dict = MeshDictionary(self.root / "meshes")

        for attr in ["name", "shape", "resolution"]:
            self.__setattr__(attr, self.metadata[attr])

        self._reference = None
        self._annotated = None
        self._hemispheres = None

        # Dictionaries to map acronyms to ids...:
        self.acronym_to_id_map = self.structures.get_id_acronym_map()
        # ...and viceversa:
        self.id_to_acronym_map = {v: k for k, v in
                                  self.acronym_to_id_map.items()}
