"""Provides a JSON validator for validating JSON files against JSON schemas."""

from pathlib import Path
from typing import Optional

from gamslib.validation.schemainfo import SchemaInfo
from gamslib.validation.validationresult import ValidationResult, ValidationSubResult
from gamslib.validation.validator import Validator, ValidatorFactory


@ValidatorFactory.register("application/json")
@ValidatorFactory.register("application/ld+json")
class JSONValidator(Validator):
    """Validator for JSON files."""

    def validate(
        self, file_path: Path, schemata: Optional[list[SchemaInfo]] = None
    ) -> ValidationResult:
        """Validate a JSON file against a JSON schema.

        # TODO: Implement JSON schema validation logic here.
        """
        subresult = ValidationSubResult(
            is_valid=False,
            validator_name=self.__class__.__name__,
            errors=[],
            warnings=["The JSON Schema validator for this is not yet implemented."],
            message=f"Did not validate file '{file_path}', because I do not know how.",
        )
        result = ValidationResult(file_path, skipped=True)
        result.add_subresult(subresult)
        return result
