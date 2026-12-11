"""Shared immutable Pydantic v2 models for GoSmart Dictionary Service REST contracts."""

from enum import StrEnum
from typing import Any

from pydantic import ConfigDict, Field, field_validator

from models import GoSmartModel


class ModuleUsage(GoSmartModel):
    """DICOM PS3.3 Module/Macro usage or PS3.5 Data Element requirement type metadata."""

    model_config = ConfigDict(frozen=True)

    spec: str
    desc: str | None = None
    is_required: bool = Field(default=False)
    is_need_value: bool = Field(default=False)
    is_conditional: bool = Field(default=False)
    is_optional: bool = Field(default=False)


module_usage: dict[str, ModuleUsage] = {
    "M": ModuleUsage(spec="M", desc="Mandatory Module", is_required=True),
    "C": ModuleUsage(spec="C", desc="Conditional Module", is_conditional=True),
    "U": ModuleUsage(spec="U", desc="Optional Module", is_optional=True),
    "1": ModuleUsage(
        spec="1",
        desc="Required to be present with a non-empty value.",
        is_required=True,
        is_need_value=True,
    ),
    "1C": ModuleUsage(
        spec="1C",
        desc="Conditionally required; if condition is met, must be present with a non-empty value.",
        is_need_value=True,
        is_conditional=True,
    ),
    "2": ModuleUsage(
        spec="2",
        desc="Required to be present; empty (zero-length) value allowed if unknown.",
        is_required=True,
    ),
    "2C": ModuleUsage(
        spec="2C",
        desc="Conditionally required; if condition is met, must be present; empty (zero-length) value allowed.",
        is_conditional=True,
    ),
    "3": ModuleUsage(
        spec="3",
        desc="Optional; presence and value are optional.",
        is_optional=True,
    ),
    "None": ModuleUsage(
        spec="None",
        desc="No requirement type specified.",
    ),
}


def resolve_module_usage(
    raw_usage: str | ModuleUsage | None,
    *,
    default: str = "U",
) -> ModuleUsage:
    """Resolve a DICOM PS3.3 usage code or PS3.5 requirement type to a ``ModuleUsage`` model."""
    if isinstance(raw_usage, ModuleUsage):
        return raw_usage
    if raw_usage is None:
        return module_usage.get(default, ModuleUsage(spec=default))
    cleaned = str(raw_usage).strip()
    if not cleaned:
        return module_usage.get(default, ModuleUsage(spec=default))
    if cleaned in module_usage:
        return module_usage[cleaned]
    upper = cleaned.upper()
    if upper in module_usage:
        return module_usage[upper]
    if upper == "NONE":
        return module_usage["None"]
    return ModuleUsage(spec=upper)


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
    conditional_statement: str | None = None  # M:Mandatory, C:Conditional, U:User Option


class FuncGroupMacroSpec(GoSmartModel):
    """Normative Multi-frame or Current Frame Functional Group Macro specification."""

    model_config = ConfigDict(frozen=True)

    macro_id: str
    macro_name: str
    usage: ModuleUsage
    scope: str = Field(default="SHARED_OR_PER_FRAME")
    structured_condition: ConditionExpr | None = None
    conditional_statement: str | None = None  # M:Mandatory, C:Conditional, U:User Option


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
    requirement_type: ModuleUsage
    keyword: str | None = None
    element_name: str | None = None
    description: str | None = None
    structured_condition: ConditionExpr | None = None
    conditional_statement: str | None = None  # 1, 1C, 2, 2C and 3
    nested_macros: tuple[MacroIncludeSpec, ...] = ()
    standard_url: str | None = None
    external_reference_urls: tuple[str, ...] = ()

    @field_validator("requirement_type", mode="before")
    @classmethod
    def _coerce_requirement_type(cls, value: Any) -> Any:
        if isinstance(value, (ModuleUsage, dict)):
            return value
        if value is None or isinstance(value, str):
            return resolve_module_usage(value, default="None")
        return value


class ConfidentialityProfileSpec(GoSmartModel):
    """Normative DICOM PS3.15 Table E.1-1 Confidentiality Profile action codes."""

    model_config = ConfigDict(frozen=True)

    attribute_id: str
    tag: str
    name: str
    std_comp_iod: bool = False
    basic_profile: str
    clean_desc_opt: str | None = None
    clean_graph_opt: str | None = None
    clean_struct_cont_opt: str | None = None
    rtn_dev_id_opt: str | None = None
    rtn_inst_id_opt: str | None = None
    rtn_long_full_dates_opt: str | None = None
    rtn_long_modif_dates_opt: str | None = None
    rtn_pat_chars_opt: str | None = None
    rtn_safe_priv_opt: str | None = None
    rtn_uids_opt: str | None = None


class DefiningModuleRef(GoSmartModel):
    """Reference to a DICOM PS3.3 Module that defines a Data Element."""

    model_config = ConfigDict(frozen=True)

    module_id: str
    module_name: str
    is_retired: bool = False


class ElementDictionaryEntry(GoSmartModel):
    """Normative PS3.6 Data Element dictionary entry and PS3.15 confidentiality metadata."""

    model_config = ConfigDict(frozen=True)

    tag: str
    formatted_tag: str | None = None
    keyword: str
    name: str | None = None
    allowed_vrs: tuple[str, ...]
    vm_spec: str
    is_retired: bool = False
    description: str | None = None
    enumerated_values: tuple[str, ...] = ()
    defined_terms: tuple[str, ...] = ()
    cid: str | None = None
    ps315_confidentiality_basic: bool = False
    confidentiality_profile: ConfidentialityProfileSpec | None = None
    defining_modules: tuple[DefiningModuleRef, ...] = ()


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
    "ConfidentialityProfileSpec",
    "ContextGroupSpecification",
    "DefiningModuleRef",
    "DictionaryServiceStatus",
    "ElementDictionaryEntry",
    "ElementRequirementSpec",
    "FuncGroupMacroSpec",
    "MacroIncludeSpec",
    "ModuleUsage",
    "ModuleUsageSpec",
    "module_usage",
    "resolve_module_usage",
]
