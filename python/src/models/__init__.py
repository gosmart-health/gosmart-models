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
    ContextGroupSpecification,
    DictionaryServiceStatus,
    ElementDictionaryEntry,
    ElementRequirementSpec,
    FuncGroupMacroSpec,
    MacroIncludeSpec,
    ModuleUsage,
    ModuleUsageSpec,
)

__all__ = [
    "CiodSpecification",
    "CodedConcept",
    "ConditionExpr",
    "ConditionOperator",
    "ContextGroupSpecification",
    "DictionaryServiceStatus",
    "ElementDictionaryEntry",
    "ElementRequirementSpec",
    "FuncGroupMacroSpec",
    "GoSmartModel",
    "MacroIncludeSpec",
    "ModuleUsage",
    "ModuleUsageSpec",
]
