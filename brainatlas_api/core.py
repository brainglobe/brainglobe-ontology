from brainatlas_api.utils import open_json
from pathlib import Path
from brainatlas_api.structure_tree import StructureTree


class Atlas:
    def __init__(self, path):
        self.root = Path(path)
        self.metadata = open_json(self.root / "atlas_metadata.json")

        for attr in ["name", "shape", "resolution"]:
            self.__setattr__(attr, self.metadata[attr])

        structures_list = open_json(self.root / "structures.json")
        self.structures = StructureTree(structures_list)

        self._reference = None
        self._annotated = None
        self._hemispheres = None
        self.acronym_to_id_map = self.structures.get_id_acronym_map()

        self.id_to_acronym_map = {v: k for k, v in
                                  self.acronym_to_id_map.items()}

        self.region_meshes_dict = MeshDictionary(self.root / "meshes")
