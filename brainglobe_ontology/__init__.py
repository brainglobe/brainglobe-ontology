from importlib.metadata import PackageNotFoundError, metadata

try:
    __version__ = metadata("brainglobe-ontology")["Version"]
    __author__ = metadata("brainglobe-ontology")["Author-email"]
    del metadata
except PackageNotFoundError:
    # package is not installed
    pass
