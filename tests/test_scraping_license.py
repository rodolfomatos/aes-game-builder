"""Tests for scraping/license.py (T020 coverage)."""

from aes_game.scraping.license import (
    DEFAULT_ALLOWED,
    LICENSE_INFO,
    LicenseCheckResult,
    LicenseType,
    LicenseValidator,
    get_license_info,
    validate_license,
)


def test_license_type_values() -> None:
    assert LicenseType.CC0 == "CC0"
    assert LicenseType.CC_BY == "CC-BY"
    assert LicenseType.CC_BY_SA == "CC-BY-SA"
    assert LicenseType.MIT == "MIT"
    assert LicenseType.OGA_BY == "OGA-BY"
    assert LicenseType.GPL == "GPL"
    assert LicenseType.UNKNOWN == "UNKNOWN"


def test_license_info_structure() -> None:
    for _lic_type, info in LICENSE_INFO.items():
        assert "commercial" in info
        assert "modify" in info
        assert "attribution" in info
        assert "share_alike" in info
        assert "description" in info
        assert isinstance(info["commercial"], bool)
        assert isinstance(info["modify"], bool)
        assert isinstance(info["attribution"], bool)
        assert isinstance(info["share_alike"], bool)
        assert isinstance(info["description"], str)


def test_default_allowed_licenses() -> None:
    assert LicenseType.CC0 in DEFAULT_ALLOWED
    assert LicenseType.CC_BY in DEFAULT_ALLOWED
    assert LicenseType.MIT in DEFAULT_ALLOWED
    assert LicenseType.OGA_BY in DEFAULT_ALLOWED
    assert LicenseType.GPL not in DEFAULT_ALLOWED


def test_get_license_info() -> None:
    info = get_license_info(LicenseType.CC0)
    assert info["commercial"] is True
    assert info["modify"] is True
    assert info["attribution"] is False

    info = get_license_info(LicenseType.GPL)
    assert info["commercial"] is True
    assert info["modify"] is True
    assert info["attribution"] is True


def test_validate_license_allowed() -> None:
    result = validate_license("CC0")
    assert result.allowed is True
    assert result.license == LicenseType.CC0

    result = validate_license("CC-BY")
    assert result.allowed is True

    result = validate_license("MIT")
    assert result.allowed is True

    result = validate_license("OGA-BY")
    assert result.allowed is True


def test_validate_license_not_allowed() -> None:
    result = validate_license("GPL")
    assert result.allowed is False
    assert result.license == LicenseType.GPL

    result = validate_license("UNKNOWN")
    assert result.allowed is False
    assert result.license == LicenseType.UNKNOWN


def test_validate_license_with_custom_allowed() -> None:
    from aes_game.scraping.license import LicenseType

    result = validate_license("GPL", allowed={LicenseType.GPL})
    assert result.allowed is True

    result = validate_license("CC0", allowed={LicenseType.GPL})
    assert result.allowed is False


def test_license_validator_class() -> None:
    validator = LicenseValidator()
    result = validator.validate("CC0")
    assert result.allowed is True

    validator = LicenseValidator(allowed_licenses={LicenseType.GPL})
    result = validator.validate("GPL")
    assert result.allowed is True

    result = validator.validate("CC0")
    assert result.allowed is False


def test_license_check_result_fields() -> None:
    result = LicenseCheckResult(
        license=LicenseType.CC0,
        allowed=True,
        commercial_ok=True,
        requires_attribution=False,
        share_alike=False,
        warnings=[],
        attribution_text=None,
    )
    assert result.license == LicenseType.CC0
    assert result.allowed is True
    assert result.commercial_ok is True
    assert result.requires_attribution is False
    assert result.share_alike is False
    assert result.warnings == []
    assert result.attribution_text is None
