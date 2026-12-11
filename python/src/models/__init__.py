"""Shared Pydantic models for GoSmart."""

from pydantic import BaseModel, ConfigDict


class GoSmartModel(BaseModel):
    """Base Pydantic model with shared configuration for GoSmart models."""

    model_config = ConfigDict(
        populate_by_name=True,
        str_strip_whitespace=True,
    )


from models.dictionary import (  # noqa: E402
    CiodSpecification,
    CodedConcept,
    ConditionExpr,
    ConditionOperator,
    ConfidentialityProfileSpec,
    ContextGroupSpecification,
    DefiningModuleRef,
    DictionaryServiceStatus,
    ElementDictionaryEntry,
    ElementRequirementSpec,
    FuncGroupMacroSpec,
    MacroIncludeSpec,
    ModuleUsage,
    ModuleUsageSpec,
    module_usage,
    resolve_module_usage,
)
from models.result import (  # noqa: E402
    STATUS_BAD_REQUEST,
    STATUS_INTERNAL_ERROR,
    STATUS_NOT_FOUND,
    STATUS_OK,
    Result,
)

__all__ = [
    "CiodSpecification",
    "CodedConcept",
    "ConditionExpr",
    "ConditionOperator",
    "ConfidentialityProfileSpec",
    "ContextGroupSpecification",
    "DefiningModuleRef",
    "DictionaryServiceStatus",
    "ElementDictionaryEntry",
    "ElementRequirementSpec",
    "FuncGroupMacroSpec",
    "GoSmartModel",
    "MacroIncludeSpec",
    "ModuleUsage",
    "ModuleUsageSpec",
    "Result",
    "STATUS_BAD_REQUEST",
    "STATUS_INTERNAL_ERROR",
    "STATUS_NOT_FOUND",
    "STATUS_OK",
    "module_usage",
    "resolve_module_usage",
]
