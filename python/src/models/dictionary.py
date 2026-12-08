"""Shared immutable Pydantic v2 models for GoSmart Dictionary Service REST contracts."""

from enum import StrEnum

from pydantic import ConfigDict, Field, BaseModel

from models import GoSmartModel


class ModuleUsage(BaseModel):
    spec: str
    desc: str | None = None
    is_required: bool = Field(default=False)
    is_need_value: bool = Field(default=False)
    is_optional: bool = Field(default=False)

module_usage = {
    "M": ModuleUsage(spec="M", desc="Mandatory Module", is_required=True),
    "C": ModuleUsage(spec="C", desc="Conditional Module"),
    "U": ModuleUsage(spec="U", desc="Optional Module", is_optional=True),
    "1": ModuleUsage(spec="1", desc="Presence and valued element required.", is_need_value=True),
    "1C": ModuleUsage(spec="1C", desc="Presence required. Empty OK", is_required=True),
    "2": ModuleUsage(spec="2", desc="If Present, requires a value", is_required=True, is_need_value=True),
    "2C": ModuleUsage(spec="2C", desc="Present optionally. Empty OK."),
    "3": ModuleUsage(spec="3", desc="Entirely optional", is_optional=True, is_need_value=False),
}


class ConditionOperator(StrEnum):
    """Structured predicate operators for machine-readable DICOM condition expressions."""

    TAG_EQUALS = "TAG_EQUALS"
    TAG_IN = "TAG_IN"
    TAG_PRESENT = "TAG_PRESENT"
    AND = "AND"
    OR = "OR"
    NOT = "NOT"


class ConditionExpr(GoSmartModel):
    """Machine-readable structured condition AST node returned by GoSmart Dictionary Service."""

    model_config = ConfigDict(frozen=True)

    operator: ConditionOperator
    tag: str | None = None
    value: str | None = None
    values: tuple[str, ...] = ()
    children: tuple["ConditionExpr", ...] = ()


class DictionaryServiceStatus(GoSmartModel):
    """Health and active DICOM edition metadata returned by GoSmart Dictionary Service."""

    model_config = ConfigDict(frozen=True)

    available: bool
    dictionary_version: str = Field(default="unknown")
    detail: str | None = None


class ModuleUsageSpec(GoSmartModel):
    """Normative CIOD Module usage specification."""

    model_config = ConfigDict(frozen=True)

    module_id: str
    module_name: str
    information_entity: str
    usage: ModuleUsage
    structured_condition: ConditionExpr | None = None
    conditional_statement: str | None = None # M:Mandatory, C:Conditional, U:User Option


class FuncGroupMacroSpec(GoSmartModel):
    """Normative Multi-frame or Current Frame Functional Group Macro specification."""

    model_config = ConfigDict(frozen=True)

    macro_id: str
    macro_name: str
    usage: ModuleUsage
    scope: str = Field(default="SHARED_OR_PER_FRAME")
    structured_condition: ConditionExpr | None = None
    conditional_statement: str | None = None # M:Mandatory, C:Conditional, U:User Option


class MacroIncludeSpec(GoSmartModel):
    """Reference to an Attribute Macro included inside a Module or parent Macro."""

    model_config = ConfigDict(frozen=True)

    macro_id: str
    macro_name: str
    usage: ModuleUsage = module_usage["M"]
    structured_condition: ConditionExpr | None = None
    conditional_statement: str | None = None


class CiodSpecification(GoSmartModel):
    """Composite IOD specification resolved from a SOP Class UID."""

    model_config = ConfigDict(frozen=True)

    sop_class_uid: str
    ciod_id: str
    ciod_name: str
    is_retired: bool = False
    modules: tuple[ModuleUsageSpec, ...] = ()
    func_group_macros: tuple[FuncGroupMacroSpec, ...] = ()


class ElementRequirementSpec(GoSmartModel):
    """Attribute requirement rule belonging to a DICOM Module or Macro."""

    model_config = ConfigDict(frozen=True)

    path: str
    tag: str
    requirement_type: str
    structured_condition: ConditionExpr | None = None
    conditional_statement: str | None  = None # 1, 1C, 2, 2C and 3
    nested_macros: tuple[MacroIncludeSpec, ...] = ()
    standard_url: str | None = None


class ElementDictionaryEntry(GoSmartModel):
    """Normative PS3.6 Data Element dictionary entry and PS3.15 confidentiality metadata."""

    model_config = ConfigDict(frozen=True)

    tag: str
    keyword: str
    allowed_vrs: tuple[str, ...]
    vm_spec: str
    is_retired: bool = False
    enumerated_values: tuple[str, ...] = ()
    defined_terms: tuple[str, ...] = ()
    cid: str | None = None
    ps315_confidentiality_basic: bool = False


class CodedConcept(GoSmartModel):
    """Single coded concept within a DICOM Context Group (CID)."""

    model_config = ConfigDict(frozen=True)

    coding_scheme_designator: str
    code_value: str
    code_meaning: str | None = None


class ContextGroupSpecification(GoSmartModel):
    """Normative DICOM PS3.16 Context Group (CID) specification."""

    model_config = ConfigDict(frozen=True)

    cid: str
    name: str
    is_extensible: bool = True
    concepts: frozenset[tuple[str, str]] = frozenset()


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
    "MacroIncludeSpec",
    "ModuleUsage",
    "module_usage",
    "ModuleUsageSpec",
]
