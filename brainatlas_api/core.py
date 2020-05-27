from pathlib import Path
from brainatlas_api.utils import open_json
from brainatlas_api.structures.structure_tree import StructureTree


class Atlas:
    def __init__(self, path):
        self.root_dir = Path(path)
        self.metadata = open_json(self.root_dir / "atlas_metadata.json")

        # Class for structures:
        structures_list = open_json(self.root_dir / "structures.json")
        self.structures = StructureTree(structures_list)

        # Cached loading of meshes:
        self.region_meshes_dict = MeshDictionary(self.root_dir / "meshes")

        for attr in ["name", "shape", "resolution", "symmetric"]:
            self.__setattr__(attr, self.metadata[attr])

        self._reference = None
        self._annotated = None
        self._hemispheres = None

        # Dictionaries to map acronyms to ids...:
        self.acronym_to_id_map = self.structures.get_id_acronym_map()
        # ...and viceversa:
        self.id_to_acronym_map = {v: k for k, v in
                                  self.acronym_to_id_map.items()}

        # Store a list of all acronyms and names
        self.structures_acronyms = [n['acronym'] for n in self.structures.nodes()]
        self.structures_names = [n['name'] for n in self.structures.nodes()]
        self.structures_ids = [n['name'] for n in self.structures.nodes()]

    def get_structure_ancestors(self, regions, ancestors=True,
                                descendants=False):
        pass

    def get_structure_descendants(self, regions):
        pass

    def get_structure_parent(self, acronyms):
        pass
