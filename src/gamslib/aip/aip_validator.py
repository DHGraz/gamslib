"""Validation layer for Invenio AIP packages.

This module keeps the validation orchestration separate from the concrete
AIP model classes. The main entry point is ``AIPValidator``; it defers the
actual checks to small validator objects and uses a registry/factory pattern to
choose default validation profiles without hard-coding every validator into the
constructor.
"""

from __future__ import annotations

from contextlib import contextmanager
import tempfile
import zipfile
from dataclasses import dataclass, field
from pathlib import Path

from bagit_utils import BagItProfileValidator, Bag, BagValidator
import json

import requests

from gamslib.aip import allowed_formats
from gamslib.aip.invenio_aip import PROFILE_URL, InvenioAIP
from gamslib.formatdetect import detect_format
from gamslib.validation import validate


class BagitProfileCache:
    """A simple cache for the BagIt profile used in validation.

    This avoids repeatedly downloading the profile from the remote URL.
    As the number of profiles is small and the profile is small, we do not need to
    worry about memory usage or eviction policies.
    The cache is shared across all instances of the validator.
    """

    def __init__(self):
        self._cache: dict[str, dict] = {}

    def get_profile(self, profile_url: str) -> dict:
        """Return the cached profile for the given URL, downloading it if necessary."""
        if profile_url not in self._cache:
            profile = requests.get(profile_url, timeout=10).json()
            self._cache[profile_url] = profile
        return self._cache[profile_url]


# provide a module-level default cache that can be used by all validators
default_bagit_profile_cache = BagitProfileCache()


@dataclass
class ValidationIssue:
    """A single validation issue produced by one validator."""

    validator: str
    message: str
    level: str = "error"

    def __str__(self) -> str:
        return f"[{self.level.upper()}] {self.validator}: {self.message}"


@dataclass
class ValidationReport:
    """Collected validation results for one AIP validation run."""

    issues: list[ValidationIssue] = field(default_factory=list)

    def add_issue(self, validator: str, message: str, level: str = "error") -> None:
        """Add a validation issue to the report."""
        self.issues.append(
            ValidationIssue(validator=validator, message=message, level=level)
        )

    def add_warning(self, validator: str, message: str) -> None:
        """Add a warning-level validation issue to the report."""
        self.add_issue(validator, message, level="warning")

    @property
    def is_valid(self) -> bool:
        """Return True if the report has no errors, False otherwise."""
        return not any(issue.level == "error" for issue in self.issues)

    def raise_for_errors(self) -> None:
        """Raise a ValueError if the report contains any errors."""
        if not self.is_valid:
            raise ValueError(self.summary())

    def summary(self) -> str:
        """Return a summary of the validation report."""
        if not self.issues:
            return "Validation succeeded."
        details = "\n".join(str(issue) for issue in self.issues)
        return f"Validation failed:\n{details}"


class BaseValidator:
    """Common interface for AIP validators."""

    name = "base"

    def validate(self, package_root: Path, report: ValidationReport) -> None:
        """Validate the given AIP and add any issues to the report."""
        raise NotImplementedError


class BagitProfileValidator(BaseValidator):
    """Use the bagit-utils Validator to check against the registered profile."""

    name = "bagit_profile"

    def __init__(self, profile_cache: BagitProfileCache | None = None):
        self.profile_cache = profile_cache or default_bagit_profile_cache

    def validate(self, package_root: Path, report: ValidationReport) -> None:
        """Validate that the AIP package conforms to the expected profile."""
        profile_json = self._load_bagit_profile(package_root, report)
        if not profile_json:
            report.add_issue(
                self.name,
                "Could not load BagIt profile for validation.",
            )
            return
        # validate the package against the loaded profile
        bag = Bag(package_root)
        utils_report = BagValidator.validate_once(bag, profile=profile_json)
        if not utils_report.valid:
            for issue in utils_report.issues:
                report.add_issue(
                    self.name,
                    f"{issue.level}: {issue.message} (origin: {issue.origin})",
                    level=issue.level,
                )

    def _load_bagit_profile(
        self, package_root: Path, report: ValidationReport
    ) -> dict | None:
        """Return the profile dict for the AIP package.

        The profile can be stored in the package or retrieved from an external URL.
        If the profile cannot be loaded, add an issue to the report and return None.
        """
        # if the profile is stored in the package, load it from there
        stored_profile_path = package_root / "metadata" / "profile" / "profile.json"
        if stored_profile_path.is_file():
            try:
                with stored_profile_path.open("r", encoding="utf-8") as f:
                    profile = json.load(f)
                return profile
            except Exception as e:
                report.add_issue(
                    self.name,
                    f"Failed to load BagIt profile from {stored_profile_path}: {e}",
                )
                return None
        # if the profile is not stored in the package, try to load it from the URL
        # specified in the bag-info.txt
        bag_info_path = package_root / "bag-info.txt"
        if bag_info_path.is_file():
            try:
                with bag_info_path.open("r", encoding="utf-8") as f:
                    for line in f:
                        if line.startswith("BagIt-Profile-Identifier:"):
                            profile_url = line.split(":", 1)[1].strip()
                            return self.profile_cache.get_profile(profile_url)
            except Exception as e:
                report.add_issue(
                    self.name,
                    f"Failed to load BagIt profile from {bag_info_path}: {e}",
                )
                return None
        return None


class QuickFormatValidator(BaseValidator):
    """Quickly validate the format of the AIP content files.

    This validator only checks if the format of the file is an allowed format.
    It does not really run a content check, but relies on the format information
    provided in the sip.json file, the mime type and the extension.

    Use the FullFormatValidator to actually check the content of the files
    for their format.
    """

    name = "quick_format_check"

    def validate(self, package_root: Path, report: ValidationReport) -> None:
        """Validate the Format of the datastreams."""
        for bagpath, content_file_info in self._get_content_file_info(package_root, report).items():
            puid = content_file_info.get("puid")
            mime_type = content_file_info.get("mimetype")
            extension = Path(bagpath).suffix.lower()
            if not allowed_formats.is_allowed_format(puid=puid, mime_type=mime_type, extension=extension):
                report.add_issue(
                    self.name,
                    f"{bagpath} is not an allowed format for the GAMS repository.",
                )


    def _get_content_file_info(
        self, package_root: Path, report: ValidationReport
    ) -> dict[str, dict]:
        """Return a dictionary of content file info dicts from the metadata/file-inventory.json file.
        
        Key for each entry is the bagpath of the content file. 
        """
        file_inventory_data = self._load_file_inventory_json(package_root, report)
        if not file_inventory_data:
            return {}
        return file_inventory_data

    def _load_file_inventory_json(
        self, package_root: Path, report: ValidationReport
    ) -> dict:
        """Load the file-inventory.json file from the AIP package and return its contents as a dict.

        If the file is missing or cannot be parsed, add an issue to the
        report and return an empty dict.
        """
        file_inventory_path = package_root / "metadata" / "file-inventory.json"
        if file_inventory_path.is_file():
            try:
                file_inventory_data = json.loads(
                    file_inventory_path.read_text(encoding="utf-8")
                )
            except json.JSONDecodeError as e:
                report.add_issue(
                    self.name,
                    f"Failed to parse file-inventory.json: {e}",
                )
                file_inventory_data = {}
        else:
            file_inventory_data = {}
            report.add_issue(
                self.name,
                f"Missing file-inventory.json file in expected location: {file_inventory_path}",
            )
        return file_inventory_data


class FullFormatValidator(QuickFormatValidator):
    """Validate the format of the AIP content files."""

    name = "full_format_check"

    def validate(self, package_root: Path, report: ValidationReport) -> None:
        """Validate that the AIP format is one of the supported formats."""
        #file_inventory_data = self._load_file_inventory_json(package_root, report)
        data_path = package_root / "data"
        for content_file in data_path.rglob("*"):
            if content_file.is_file():
                bagpath = str(content_file.relative_to(package_root))
                # detected format is a formatdetect.FormatInfo object
                detected_format = detect_format(content_file)
                if not allowed_formats.is_allowed_format(detected_format.pronom_id, detected_format.mimetype, 
                                               content_file.suffix.lower()):
                    report.add_issue(
                       self.name,
                       f"{bagpath} is not an allowed format for the GAMS repository.",
                    )
                validation_result = validate(content_file)
                if not validation_result.is_valid:
                    for subresult in validation_result.get_subresults():
                        for error in subresult.errors:
                            report.add_issue(
                                self.name,
                                f"{bagpath}: {error}",
                            )

           


        # for content_file_info in self._get_content_file_info(package_root, report):
        #     bagpath = content_file_info.get("key") or content_file_info.get("bagpath")
        #     formatinfo = detect_format(bagpath)
        #     # # TODO: Currently, we rely on the quick format check to determine if the format is allowed.
        #     # # Alternatively we could use the format detection library to check the 
        #     # # actual content of the file.
        #     # if not self._is_allowed_format(content_file_info, bagpath):
        #     #     report.add_issue(
        #     #         self.name,
        #     #         f"{bagpath} is not an allowed format for the GAMS repository.",
        #     #     )
        #     # We also might want a final format validation here?



class AIPValidator:
    """Validate an AIP by running a list of validator objects."""

    def __init__(self, validators=None, *, raise_on_error: bool = True):
        self.validators = (
            list(validators)
            if validators is not None
            else list(ValidatorRegistry.get("default"))
        )
        self.raise_on_error = raise_on_error

    @staticmethod
    @contextmanager
    def _package_root(aip: InvenioAIP):
        """A context manager that yields the root path of the AIP package.
        This abstracts away the difference between a directory-backed AIP
        and a zip-backed AIP, whether it's a directory or a zip file."""
        if aip.package_format == "dir":
            yield Path(aip.package_path)
            return

        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            with zipfile.ZipFile(aip.package_path, "r") as zf:
                zf.extractall(tmp)

            # some zips contain a single top-level folder
            candidates = [p for p in tmp.iterdir() if p.is_dir()]
            if len(candidates) == 1 and (candidates[0] / "bagit.txt").exists():
                yield candidates[0]
            else:
                yield tmp

    def validate(self, aip: InvenioAIP) -> ValidationReport:
        """Validate the given AIP and return a ValidationReport."""
        report = ValidationReport()

        with self._package_root(aip) as package_root:
            data_path = package_root / "data"
            for validator in self.validators:
                validator.validate(package_root, report)

        if self.raise_on_error:
            report.raise_for_errors()
        return report


class ValidatorRegistry:
    """Registry of named validation profiles."""

    _profiles: dict[str, list[BaseValidator]] = {}

    @classmethod
    def register(
        cls, name: str, validators: list[BaseValidator] | tuple[BaseValidator, ...]
    ) -> None:
        """Register a named validation profile with a list of validators."""
        cls._profiles[name] = list(validators)

    @classmethod
    def get(cls, name: str) -> list[BaseValidator]:
        """Return the list of validators for the given profile name."""
        try:
            return list(cls._profiles[name])
        except KeyError as exc:
            raise KeyError(f"Unknown validator profile: {name}") from exc

    @classmethod
    def default(cls) -> list[BaseValidator]:
        """Return the default list of validators for the 'default' profile."""
        return cls.get("default")


class ValidatorFactory:
    """Factory for creating AIP validators from named profiles."""

    @staticmethod
    def create(
        profile: str = "default",
        *,
        extra_validators: list[BaseValidator] | None = None,
        raise_on_error: bool = True,
    ) -> AIPValidator:
        """Create an AIPValidator instance for the given profile name."""
        validators = list(ValidatorRegistry.get(profile))
        if extra_validators:
            validators.extend(extra_validators)
        return AIPValidator(validators=validators, raise_on_error=raise_on_error)

    @staticmethod
    def get_validator(profile: str = "default") -> AIPValidator:
        """Return an AIPValidator instance for the given profile name."""
        return ValidatorFactory.create(profile=profile)


ValidatorRegistry.register(
    "fast",
    [
        BagitProfileValidator(),
        QuickFormatValidator(),
    ],
)

ValidatorRegistry.register(
    "default",
    [
        BagitProfileValidator(),
        FullFormatValidator(),
        # Add more validators as needed
    ],
)


# TODO: Update __all__ when th module is finalized and ready for public use
__all__ = [
    "AIPValidator",
    #    "BagitProfileValidator",
    "BaseValidator",
    "BagitProfileCache",
    "FormatValidator",
    #    "InvenioAIPValidator",
    #    "ManifestValidator",
    #    "MetadataValidator",
    #    "PackageStructureValidator",
    "ValidationIssue",
    "ValidationReport",
    "ValidatorFactory",
    "ValidatorRegistry",
]
