"""License validation for assets."""

from dataclasses import dataclass
from enum import StrEnum
from typing import Any, NotRequired, TypedDict


class LicenseType(StrEnum):
    CC0 = "CC0"
    CC_BY = "CC-BY"
    CC_BY_SA = "CC-BY-SA"
    MIT = "MIT"
    OGA_BY = "OGA-BY"
    OFL = "OFL-1.1"
    GPL = "GPL"
    UNKNOWN = "UNKNOWN"


class LicenseInfo(TypedDict):
    """Compatibility metadata for a license."""

    commercial: bool
    modify: bool
    attribution: bool
    share_alike: bool
    description: str
    warning: NotRequired[str]


# License compatibility with Godot/commercial use
LICENSE_INFO: dict[LicenseType, LicenseInfo] = {
    LicenseType.CC0: {
        "commercial": True,
        "modify": True,
        "attribution": False,
        "share_alike": False,
        "description": "Public domain - no restrictions",
    },
    LicenseType.CC_BY: {
        "commercial": True,
        "modify": True,
        "attribution": True,
        "share_alike": False,
        "description": "Attribution required",
    },
    LicenseType.CC_BY_SA: {
        "commercial": True,
        "modify": True,
        "attribution": True,
        "share_alike": True,
        "description": "Attribution + ShareAlike (derivatives must use same license)",
    },
    LicenseType.MIT: {
        "commercial": True,
        "modify": True,
        "attribution": True,
        "share_alike": False,
        "description": "Include license copy",
    },
    LicenseType.OGA_BY: {
        "commercial": True,
        "modify": True,
        "attribution": True,
        "share_alike": False,
        "description": "OpenGameArt variant of CC-BY",
    },
    LicenseType.OFL: {
        "commercial": True,
        "modify": True,
        "attribution": True,
        "share_alike": False,
        "description": "SIL Open Font License 1.1 - fonts only",
    },
    LicenseType.GPL: {
        "commercial": True,
        "modify": True,
        "attribution": True,
        "share_alike": True,
        "description": "Viral copyleft - may require game to be GPL",
        "warning": "GPL assets may require entire game to be GPL licensed",
    },
    LicenseType.UNKNOWN: {
        "commercial": False,
        "modify": False,
        "attribution": False,
        "share_alike": False,
        "description": "Unknown license - cannot verify compliance",
    },
}

# Default allowed licenses for the project
DEFAULT_ALLOWED = {
    LicenseType.CC0,
    LicenseType.CC_BY,
    LicenseType.MIT,
    LicenseType.OGA_BY,
    LicenseType.OFL,
}


@dataclass
class LicenseCheckResult:
    """Result of license validation."""

    license: LicenseType
    allowed: bool
    commercial_ok: bool
    requires_attribution: bool
    share_alike: bool
    warnings: list[str]
    attribution_text: str | None = None


class LicenseValidator:
    """Validates asset licenses."""

    def __init__(self, allowed_licenses: set[LicenseType] | None = None) -> None:
        self.allowed_licenses = allowed_licenses or DEFAULT_ALLOWED

    def validate(self, license_str: str) -> LicenseCheckResult:
        """Validate a license string."""
        license_type = self._parse_license(license_str)
        info = LICENSE_INFO.get(license_type, LICENSE_INFO[LicenseType.UNKNOWN])

        allowed = license_type in self.allowed_licenses

        warnings: list[str] = []
        if license_type == LicenseType.GPL:
            warnings.append("GPL license may require entire game to be GPL")
        if license_type == LicenseType.CC_BY_SA:
            warnings.append("ShareAlike requires derivatives to use same license")
        if license_type == LicenseType.UNKNOWN:
            warnings.append("Unknown license - cannot verify compliance")

        attribution_text = None
        if info.get("attribution"):
            attribution_text = f"Asset licensed under {license_type.value}"

        return LicenseCheckResult(
            license=license_type,
            allowed=allowed,
            commercial_ok=info.get("commercial", False),
            requires_attribution=info.get("attribution", False),
            share_alike=info.get("share_alike", False),
            warnings=warnings,
            attribution_text=attribution_text,
        )

    def _parse_license(self, license_str: str) -> LicenseType:
        """Parse license string to LicenseType."""
        license_str = license_str.upper().strip()

        # Direct matches
        for lt in LicenseType:
            if lt.value == license_str:
                return lt

        # Fuzzy matches
        if "CC0" in license_str or "PUBLIC DOMAIN" in license_str:
            return LicenseType.CC0
        if "CC-BY" in license_str and "SA" not in license_str:
            return LicenseType.CC_BY
        if "CC-BY-SA" in license_str or "CC BY SA" in license_str:
            return LicenseType.CC_BY_SA
        if "MIT" in license_str:
            return LicenseType.MIT
        if "OGA" in license_str:
            return LicenseType.OGA_BY
        if "OFL" in license_str or "OPEN FONT LICENSE" in license_str or "SIL OPEN FONT" in license_str:
            return LicenseType.OFL
        if "GPL" in license_str:
            return LicenseType.GPL

        return LicenseType.UNKNOWN

    def validate_manifest(self, manifest: dict[str, Any]) -> dict[str, LicenseCheckResult]:
        """Validate all assets in a manifest."""
        results: dict[str, LicenseCheckResult] = {}
        for asset in manifest.get("assets", []):
            license_str = asset.get("license", "UNKNOWN")
            results[asset.get("id", "unknown")] = self.validate(license_str)
        return results

    def generate_attribution_manifest(self, manifest: dict[str, Any]) -> str:
        """Generate attribution manifest for CC-BY assets."""
        lines = ["# Asset Attributions\n"]

        for asset in manifest.get("assets", []):
            result = self.validate(asset.get("license", "UNKNOWN"))
            if result.requires_attribution and result.attribution_text:
                lines.append(f"## {asset.get('title', 'Unknown Asset')}")
                lines.append(f"- **Author**: {asset.get('author', 'Unknown')}")
                lines.append(f"- **License**: {asset.get('license', 'Unknown')}")
                lines.append(f"- **Source**: {asset.get('source', 'Unknown')}")
                if asset.get("url"):
                    lines.append(f"- **URL**: {asset['url']}")
                lines.append("")

        return "\n".join(lines)


def validate_license(license_str: str, allowed: set[LicenseType] | None = None) -> LicenseCheckResult:
    """Convenience function to validate a license."""
    validator = LicenseValidator(allowed)
    return validator.validate(license_str)


def get_license_info(license_type: LicenseType) -> LicenseInfo:
    """Get license information."""
    return LICENSE_INFO.get(license_type, LICENSE_INFO[LicenseType.UNKNOWN])
