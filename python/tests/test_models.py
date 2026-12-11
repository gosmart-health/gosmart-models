"""Unit tests for shared GoSmart Pydantic models."""

import pytest
from pydantic import ValidationError

import models
from models import (
    STATUS_BAD_REQUEST,
    STATUS_INTERNAL_ERROR,
    STATUS_NOT_FOUND,
    STATUS_OK,
    CiodSpecification,
    ConditionExpr,
    ConditionOperator,
    ConfidentialityProfileSpec,
    DefiningModuleRef,
    ElementDictionaryEntry,
    ElementRequirementSpec,
    FuncGroupMacroSpec,
    MacroIncludeSpec,
    ModuleUsage,
    ModuleUsageSpec,
    Result,
    module_usage,
    resolve_module_usage,
)
from models import dictionary as dictionary_mod
from models import result as result_mod


def test_result_status_constants_and_generic_envelope() -> None:
    assert STATUS_OK == 200
    assert STATUS_BAD_REQUEST == 400
    assert STATUS_NOT_FOUND == 404
    assert STATUS_INTERNAL_ERROR == 500

    entry = ElementDictionaryEntry(
        tag="00180050",
        keyword="SliceThickness",
        allowed_vrs=("DS",),
        vm_spec="1",
    )
    envelope = Result[ElementDictionaryEntry | None](
        status=STATUS_OK,
        message="Resolved Data Element '00180050'.",
        value_type="ElementDictionaryEntry",
        value=entry,
    )
    restored = Result[ElementDictionaryEntry | None].model_validate_json(envelope.model_dump_json())
    assert restored == envelope
    assert restored.value == entry

    not_found = Result[list[ElementRequirementSpec] | None](
        status=STATUS_NOT_FOUND,
        message="Container 'unknown' not found.",
        value_type="None",
        value=None,
    )
    assert not_found.status == 404
    assert not_found.value is None


@pytest.mark.parametrize(
    ("code", "expected_required", "expected_need_value", "expected_conditional", "expected_optional"),
    [
        ("M", True, False, False, False),
        ("C", False, False, True, False),
        ("U", False, False, False, True),
        ("1", True, True, False, False),
        ("1C", False, True, True, False),
        ("2", True, False, False, False),
        ("2C", False, False, True, False),
        ("3", False, False, False, True),
        ("None", False, False, False, False),
    ],
)
def test_module_usage_table_matches_dicom_ps33_and_ps35_semantics(
    code: str,
    expected_required: bool,
    expected_need_value: bool,
    expected_conditional: bool,
    expected_optional: bool,
) -> None:
    usage = module_usage[code]
    assert usage.spec == code
    assert usage.desc
    assert usage.is_required is expected_required
    assert usage.is_need_value is expected_need_value
    assert usage.is_conditional is expected_conditional
    assert usage.is_optional is expected_optional

    # ModuleUsage must be frozen and hashable
    assert hash(usage) == hash(ModuleUsage.model_validate(usage.model_dump()))
    with pytest.raises(ValidationError):
        usage.is_required = not usage.is_required  # type: ignore[misc]


def test_resolve_module_usage_normalization_and_defaults() -> None:
    assert resolve_module_usage(module_usage["1"]) is module_usage["1"]
    assert resolve_module_usage("m") is module_usage["M"]
    assert resolve_module_usage(" 1c ") is module_usage["1C"]
    assert resolve_module_usage("2C") is module_usage["2C"]
    assert resolve_module_usage("none") is module_usage["None"]
    assert resolve_module_usage("None") is module_usage["None"]
    assert resolve_module_usage(None) is module_usage["U"]
    assert resolve_module_usage("", default="None") is module_usage["None"]
    assert resolve_module_usage(None, default="None") is module_usage["None"]

    custom = resolve_module_usage("custom")
    assert custom == ModuleUsage(spec="CUSTOM")


def test_element_requirement_spec_coercion_enrichment_and_roundtrip() -> None:
    # Backward-compatible construction using string requirement_type
    minimal = ElementRequirementSpec(
        path="00180050",
        tag="00180050",
        requirement_type="2",  # type: ignore[arg-type]
    )
    assert minimal.requirement_type == module_usage["2"]
    assert minimal.requirement_type.is_required is True
    assert minimal.requirement_type.is_need_value is False
    assert minimal.keyword is None
    assert minimal.element_name is None
    assert minimal.description is None
    assert minimal.external_reference_urls == ()

    # Case-insensitive and None coercion
    assert (
        ElementRequirementSpec(path="p:1", tag="00080100", requirement_type="1c").requirement_type  # type: ignore[arg-type]
        == module_usage["1C"]
    )
    assert (
        ElementRequirementSpec(path="p:2", tag="00080100", requirement_type="None").requirement_type  # type: ignore[arg-type]
        == module_usage["None"]
    )
    assert (
        ElementRequirementSpec(path="p:3", tag="00080100", requirement_type=None).requirement_type  # type: ignore[arg-type]
        == module_usage["None"]
    )

    with pytest.raises(ValidationError):
        ElementRequirementSpec(path="p:4", tag="00080100", requirement_type=123)  # type: ignore[arg-type]

    # Enriched specification matching Neo4j USES_ELEMENT + DicomElement projection
    enriched = ElementRequirementSpec(
        path="acquisition-context:00400555:00081199",
        tag="00081199",
        requirement_type=module_usage["1C"],
        keyword="ReferencedSOPSequence",
        element_name="Referenced SOP Sequence",
        description="Composite SOP Instance Reference value for this name-value Item.",
        structured_condition=ConditionExpr(
            operator=ConditionOperator.TAG_IN,
            tag="0040A040",
            values=("COMPOSITE", "IMAGE", "WAVEFORM"),
        ),
        conditional_statement="Required if Value Type (0040,A040) is COMPOSITE or IMAGE or WAVEFORM.",
        nested_macros=(MacroIncludeSpec(macro_id="sop-instance-reference", macro_name="SOP Instance Reference"),),
        standard_url="http://dicom.nema.org/medical/dicom/current/output/chtml/part03/sect_C.7.6.14.html#table_C.7.6.14-1",
        external_reference_urls=("http://dicom.nema.org/medical/dicom/current/output/chtml/part03/sect_10.8.html",),
    )

    # Immutable and hashable
    assert len({enriched, minimal}) == 2
    with pytest.raises(ValidationError):
        enriched.tag = "00100010"  # type: ignore[misc]

    # JSON serialization round-trip
    restored = ElementRequirementSpec.model_validate_json(enriched.model_dump_json())
    assert restored == enriched
    assert restored.requirement_type == module_usage["1C"]


def test_element_dictionary_entry_and_confidentiality_profile() -> None:
    # Minimal backward-compatible construction
    minimal = ElementDictionaryEntry(
        tag="00180050",
        keyword="SliceThickness",
        allowed_vrs=("DS",),
        vm_spec="1",
    )
    assert minimal.formatted_tag is None
    assert minimal.name is None
    assert minimal.description is None
    assert minimal.ps315_confidentiality_basic is False
    assert minimal.confidentiality_profile is None
    assert minimal.defining_modules == ()

    profile = ConfidentialityProfileSpec(
        attribute_id="00184000",
        tag="(0018,4000)",
        name="Acquisition Comments",
        std_comp_iod=False,
        basic_profile="X",
        clean_desc_opt="C",
    )
    active_mod = DefiningModuleRef(
        module_id="general-acquisition",
        module_name="General Acquisition",
    )
    retired_mod = DefiningModuleRef(
        module_id="overlay-plane",
        module_name="Overlay Plane",
        is_retired=True,
    )
    assert active_mod.is_retired is False
    assert retired_mod.is_retired is True

    enriched = ElementDictionaryEntry(
        tag="00184000",
        formatted_tag="(0018,4000)",
        keyword="AcquisitionComments",
        name="Acquisition Comments",
        allowed_vrs=("LT",),
        vm_spec="1",
        is_retired=False,
        description="User-defined comments about the acquisition.",
        ps315_confidentiality_basic=True,
        confidentiality_profile=profile,
        defining_modules=(active_mod, retired_mod),
    )

    # Immutable and hashable
    assert len({enriched, minimal}) == 2
    assert len({active_mod, retired_mod}) == 2
    with pytest.raises(ValidationError):
        active_mod.module_name = "Changed"  # type: ignore[misc]
    with pytest.raises(ValidationError):
        profile.basic_profile = "Z"  # type: ignore[misc]
    with pytest.raises(ValidationError):
        enriched.keyword = "Changed"  # type: ignore[misc]

    # JSON serialization round-trip
    restored = ElementDictionaryEntry.model_validate_json(enriched.model_dump_json())
    assert restored == enriched
    assert restored.confidentiality_profile == profile
    assert restored.defining_modules == (active_mod, retired_mod)


def test_ciod_specification_hashable_with_frozen_module_usage() -> None:
    ciod = CiodSpecification(
        sop_class_uid="1.2.840.10008.5.1.4.1.1.2",
        ciod_id="ct-image",
        ciod_name="CT Image",
        modules=(
            ModuleUsageSpec(
                module_id="patient",
                module_name="Patient",
                information_entity="Patient",
                usage=module_usage["M"],
            ),
        ),
        func_group_macros=(
            FuncGroupMacroSpec(
                macro_id="pixel-measures",
                macro_name="Pixel Measures",
                usage=module_usage["C"],
                conditional_statement="Required if multi-frame.",
            ),
        ),
    )
    assert hash(ciod) == hash(CiodSpecification.model_validate_json(ciod.model_dump_json()))


def test_public_exports_are_complete() -> None:
    for symbol in (
        "ConfidentialityProfileSpec",
        "DefiningModuleRef",
        "ElementDictionaryEntry",
        "ElementRequirementSpec",
        "ModuleUsage",
        "Result",
        "STATUS_BAD_REQUEST",
        "STATUS_INTERNAL_ERROR",
        "STATUS_NOT_FOUND",
        "STATUS_OK",
        "module_usage",
        "resolve_module_usage",
    ):
        assert symbol in models.__all__
        assert hasattr(models, symbol)

    assert "ConfidentialityProfileSpec" in dictionary_mod.__all__
    assert "DefiningModuleRef" in dictionary_mod.__all__
    assert "resolve_module_usage" in dictionary_mod.__all__
    assert "STATUS_NOT_FOUND" in result_mod.__all__
