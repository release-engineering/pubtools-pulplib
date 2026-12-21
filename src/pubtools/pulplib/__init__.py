# Expose __version__ so tools such as pidiff can detect the installed version
# when this package is installed in editable mode (pip install -e .), where
# importlib.metadata file-matching is unreliable.
# importlib.metadata is stdlib from Python 3.8+; use the backport on older versions.
try:
    from importlib.metadata import version as _version
except ImportError:  # pragma: no cover
    from importlib_metadata import version as _version  # type: ignore

__version__ = _version("pubtools-pulplib")

from ._impl.client import Client, PulpException, TaskFailedException, CopyOptions
from ._impl.client_pulp3 import Pulp3Client, Pulp3Exception, Pulp3TaskException
from ._impl.criteria import Criteria, Matcher
from ._impl.page import Page
from ._impl.model import (
    PulpObject,
    DetachedException,
    InvalidDataException,
    Repository,
    YumRepository,
    FileRepository,
    ContainerImageRepository,
    Unit,
    FileUnit,
    RpmUnit,
    RpmDependency,
    ErratumUnit,
    ErratumReference,
    ErratumPackageCollection,
    ErratumPackage,
    ErratumModule,
    ModulemdUnit,
    ModulemdDependency,
    ModulemdDefaultsUnit,
    YumRepoMetadataFileUnit,
    Distributor,
    PublishOptions,
    FileSyncOptions,
    ContainerSyncOptions,
    YumSyncOptions,
    SyncOptions,
    Task,
    MaintenanceReport,
    MaintenanceEntry,
    Importer,
    YumImporter,
    FileImporter,
)
from ._impl.fake import FakeController
