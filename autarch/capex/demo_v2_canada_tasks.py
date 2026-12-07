"""Evidence-based Canadian catalog routing with a disclosed POC assumption."""
from __future__ import annotations

import re

from .demo_v2_contracts import CanadianCatalogSelection
from .demo_v2_normalization import NormalizedInvoicePackage


CANADIAN_CATALOG_SHEETS = {"MACS": "Task Type - MACS", "CTI": "Task Type - CTI"}
_EC_PROJECT = re.compile(r"^(?:[0-9]{2})?EC[0-9]+$", re.IGNORECASE)
_PRINTED_PROJECT = re.compile(r"^[0-9]{2}(?:EC|CE)[0-9]+$", re.IGNORECASE)
_PROJECT_FIELDS = {"project", "projectnumber", "projectid", "afenumber", "afe", "afeprojectid"}
_CATALOG_FIELDS = {"sourcesystem", "systemname", "taskcatalog"}
_UNKNOWN_PROJECTS = {"UNKNOWN", "NONE", "NULL", "TBD", "NA", "N-A"}


def is_canadian_invoice(package: NormalizedInvoicePackage) -> bool:
    return package.country_region.strip().casefold() in {"ca", "can", "canada"}


def select_canadian_catalog(package: NormalizedInvoicePackage) -> CanadianCatalogSelection:
    evidence = dict(package.source_references)
    projects = set()
    systems = set()
    for field, value in package.source_references.items():
        name = re.sub(r"[^a-z0-9]", "", field.rsplit(":", 1)[-1].casefold())
        if name in _PROJECT_FIELDS:
            projects.add(value.strip().upper())
        elif name in _CATALOG_FIELDS:
            systems.add(value.strip().upper())
        elif name in {"customerpo", "customerponumber", "ponumber", "purchaseordernumber"} \
                and _PRINTED_PROJECT.fullmatch(value.strip()):
            projects.add(value.strip().upper())
    systems.add(package.source.source_system.strip().upper())
    evidence["sourceSystem"] = package.source.source_system
    for line in package.lines:
        if line.source_po_system:
            systems.add(line.source_po_system.strip().upper())
            evidence[f"line:{line.line_id}:sourcePoSystem"] = line.source_po_system
        po = line.source_purchase_order or package.po_number
        if po and _PRINTED_PROJECT.fullmatch(po.strip()):
            projects.add(po.strip().upper())
            evidence[f"line:{line.line_id}:printedProject"] = po
    catalogs = {
        value.split(":", 1)[0] for value in systems
        if re.fullmatch(r"(?:MACS|CTI)(?::[0-9]+)?", value)
    }
    valid_projects = {
        value for value in projects if value not in _UNKNOWN_PROJECTS
        and not value.startswith("DEMO-")
        and re.fullmatch(r"[A-Z0-9][A-Z0-9._-]*", value)
        and any(char.isdigit() for char in value)
    }
    ec_projects = {value for value in valid_projects if _EC_PROJECT.fullmatch(value)}
    ambiguous_ec = {value for value in valid_projects if "EC" in value and value not in ec_projects}
    if len(catalogs) > 1 or len(projects) > 1 or ambiguous_ec \
            or ("MACS" in catalogs and ec_projects):
        return CanadianCatalogSelection(
            reason="Conflicting or ambiguous Canadian project/source evidence; compare MACS and CTI candidates. Review required.",
            evidence=evidence,
        )
    if catalogs:
        selected = "MACS" if "MACS" in catalogs else "CTI"
        return CanadianCatalogSelection(
            selected_catalog=selected,
            reason=f"Authoritative source context identifies {selected}; no cross-catalog task fallback.",
            evidence=evidence,
        )
    if ec_projects:
        return CanadianCatalogSelection(
            selected_catalog="CTI",
            reason="EC project convention identifies CTI; no MACS or US task fallback.",
            evidence=evidence,
        )
    if valid_projects:
        return CanadianCatalogSelection(
            selected_catalog="MACS", temporary_assumption=True,
            reason="Temporary user-approved POC assumption: a non-EC project uses MACS. Analyst review required; not a confirmed production routing rule.",
            evidence=evidence,
        )
    return CanadianCatalogSelection(
        reason="No trustworthy project convention or MACS/CTI source context; show catalog-labelled candidates. Review required.",
        evidence=evidence,
    )
