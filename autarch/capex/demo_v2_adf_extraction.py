"""Fresh, audited PDF extraction from the exact pinned ADF archive bytes."""
from __future__ import annotations

import hashlib
import io
import json
import re
import zipfile
from dataclasses import dataclass
from time import monotonic
from typing import Callable, Sequence

from pydantic import ValidationError

from ..intelligence.base import ModelProvider
from ..intelligence.vision import ImageRef
from .demo_v2_intake import IntakeManifest, _join, _validate_archive
from .demo_v2_mvp import (
    SYSTEM, ExtractedInvoice, ExtractedLine, MvpDocument, PageReference,
    extraction_prompt, normalized_package, render_pdf, validate_extraction,
)
from .demo_v2_normalization import NormalizationDataQuality, NormalizationStatus, NormalizedInvoicePackage


ADF_EXTRACTION_PROMPT_VERSION = "adf-extraction-v9"


def normalize_extraction_response(
    raw: str, *, page_texts: Sequence[str] = (),
) -> tuple[object, list[dict]]:
    """Keep printed values auditable while normalizing unambiguous representation."""
    payload = json.loads(raw)
    changes: list[dict] = []
    if not isinstance(payload, dict):
        return payload, changes

    def number(record: dict, field: str, location: str) -> None:
        value = record.get(field)
        if isinstance(value, str) and re.fullmatch(r"-?\d+,\d{1,2}", value):
            canonical = value.replace(",", ".")
            record[field] = canonical
            changes.append({"field": location, "original": value, "canonical": canonical})

    for field in ("invoiceTotal", "subtotal", "tax", "freight", "discount"):
        number(payload, field, field)
    lines, references, notes = payload.get("lines"), payload.get("references"), payload.get("documentNotes", [])
    if not isinstance(lines, list) or not all(isinstance(line, dict) for line in lines):
        return payload, changes
    for index, line in enumerate(lines, 1):
        for field in ("quantity", "unitCost", "amount"):
            number(line, field, f"lines.{index}.{field}")
    if not isinstance(references, list) or not all(isinstance(ref, dict) for ref in references) \
            or not isinstance(notes, list) or not all(isinstance(note, str) for note in notes):
        return payload, changes
    numbers = [line.get("lineNumber") for line in lines]
    if any(not isinstance(number, int) for number in numbers) or numbers != list(range(1, len(lines) + 1)):
        return payload, changes
    for reference in references:
        PageReference.model_validate(reference)
    allowed_fields = set(ExtractedLine.model_json_schema(by_alias=True)["properties"])
    marker = re.compile(r"\b(?:verbaute teile|included component|built-in component)\b", re.IGNORECASE)
    kept, mapping, removed = [], {}, set()
    retained = []
    for line in lines:
        original_number = line.get("lineNumber")
        evidence = [ref for ref in references if ref.get("field") == f"lines.{original_number}"]
        cited = next((ref for ref in evidence if isinstance(ref.get("quote"), str)
                      and marker.search(ref["quote"])), None)
        description = line.get("description")
        if "amount" in line and "unitCost" in line and set(line) <= allowed_fields \
                and line.get("amount") is None and line.get("unitCost") is None \
                and isinstance(description, str) and marker.search(description) and cited is not None:
            note = (
                "Unpriced installed-component context (not a separate charge or zero-cost item): "
                + description + f" | quantity value: {line.get('quantity')} (original spelling in quoted evidence)."
            )
            note_indices = [index for index, existing in enumerate(notes)
                            if description in existing and not any(
                                ref["field"] == f"documentNotes.{index + 1}" for ref in references
                            )]
            if note_indices:
                for index in note_indices:
                    changes.append({"field": f"documentNotes.{index + 1}",
                                    "originalNote": notes[index], "canonicalNote": note,
                                    "evidenceSource": "CITED_UNPRICED_COMPONENT"})
                    notes[index] = note
            else:
                notes.append(note)
                note_indices = [len(notes) - 1]
            removed.add(original_number)
            retained.extend({**reference, "field": f"documentNotes.{index + 1}"}
                            for index in note_indices for reference in references
                            if reference["field"] == f"lines.{original_number}"
                            or reference["field"].startswith(f"lines.{original_number}."))
            changes.append({"unpricedComponent": dict(line), "evidence": dict(cited),
                            "retainedAs": f"documentNotes.{note_indices[0] + 1}", "financialAmountInvented": False})
        else:
            kept.append(line)
            if isinstance(original_number, int):
                mapping[original_number] = len(kept)
    if len(kept) != len(lines) and kept:
        rewritten = []
        for ref in references:
            field = ref.get("field")
            match = re.fullmatch(r"lines\.(\d+)(.*)", field) if isinstance(field, str) else None
            if match:
                original = int(match[1])
                if original in removed:
                    continue
                if original in mapping:
                    ref = {**ref, "field": f"lines.{mapping[original]}{match[2]}"}
            rewritten.append(ref)
        for index, line in enumerate(kept, 1):
            line["lineNumber"] = index
        payload.update(lines=kept, references=[*rewritten, *retained], documentNotes=notes)
    for index, note in enumerate(payload.get("documentNotes", []), 1):
        field = f"documentNotes.{index}"
        if any(ref["field"] == field for ref in payload["references"]):
            continue
        literals = [(note.strip("* \t\r\n"), False)]
        literals.extend((quote, True) for quote in re.findall(r'"([^"]+)"', note))
        for literal, excerpt in literals:
            if not literal.strip():
                continue
            pattern = re.compile(
                r"^[ \t]*" + r"\s+".join(re.escape(word) for word in literal.split()) + r"[ \t\r]*$",
                re.MULTILINE,
            )
            for page_number, text in enumerate(page_texts, 1):
                match = pattern.search(text)
                if match is not None:
                    reference = {"field": field, "page": page_number, "quote": match.group(0)}
                    payload["references"].append(reference)
                    change = {**reference, "evidenceSource": "EXACT_ORIGINAL_PDF_TEXT"}
                    if excerpt:
                        payload["documentNotes"][index - 1] = match.group(0).strip()
                        change.update(originalNote=note, canonicalNote=payload["documentNotes"][index - 1])
                    changes.append(change)
                    break
            if any(ref["field"] == field for ref in payload["references"]):
                break
    return payload, changes


def pdf_page_texts(data: bytes) -> list[str]:
    import pypdfium2

    texts = []
    with pypdfium2.PdfDocument(data) as document:
        for index in range(len(document)):
            page = document[index]
            try:
                text_page = page.get_textpage()
                try:
                    texts.append(text_page.get_text_range())
                finally:
                    text_page.close()
            finally:
                page.close()
    return texts


@dataclass
class ExtractedBatch:
    packages: list[NormalizedInvoicePackage]
    documents: dict[str, dict]
    calls: list[dict]


def extract_adf_pdfs(
    *, packages: Sequence[NormalizedInvoicePackage], intake: IntakeManifest,
    provider: ModelProvider, run_uri: str, read: Callable[[str], bytes],
    write: Callable[[str, object], None],
    allow_provisional_recommendations: bool = False,
    corroborate_archive_currency: bool = False,
    render: Callable[[bytes], list[ImageRef]] = render_pdf,
    read_text: Callable[[bytes], Sequence[str]] = pdf_page_texts,
) -> ExtractedBatch:
    if not provider.supports_vision():
        raise ValueError("Fresh ADF PDF extraction requires a vision-capable provider.")
    source_by_package = {package_id: source for source in intake.sources for package_id in source.package_ids}
    output = ExtractedBatch([], {}, [])
    for package in packages:
        source = source_by_package[package.package_id]
        if source.format != "ABBYY_ZIP":
            output.packages.append(package)
            continue
        data = read(source.uri)
        if hashlib.sha256(data).hexdigest() != source.sha256:
            raise ValueError("Source archive changed between intake and PDF extraction.")
        _validate_archive(data, source.file_name)
        with zipfile.ZipFile(io.BytesIO(data)) as archive:
            members = [member for member in archive.namelist() if member.lower().endswith(".pdf")]
            if not members and source.original_members and not any(
                member.name.lower().endswith(".pdf") for member in source.original_members
            ):
                output.packages.append(package)
                continue
            if len(members) != 1:
                raise ValueError("Each selected ABBYY archive must contain exactly one original PDF.")
            member = members[0]
            pdf = archive.read(member)
        if not pdf.startswith(b"%PDF-"):
            raise ValueError("Archive PDF member does not contain PDF bytes.")
        digest = hashlib.sha256(pdf).hexdigest()
        started = monotonic()
        call = {
            "stage": "EXTRACTION", "packageId": package.package_id,
            "modelDeployment": "gpt-5.1", "promptVersion": ADF_EXTRACTION_PROMPT_VERSION,
            "sourceArchiveSha256": source.sha256, "pdfSha256": digest,
            "archiveMember": member, "pageCount": None,
            "systemPrompt": SYSTEM, "prompt": None, "response": None, "error": None,
        }
        try:
            images = render(pdf)
            if not images:
                raise ValueError("PDF rendering produced no pages.")
            payload = json.loads(extraction_prompt(len(images)))
            payload["promptVersion"] = ADF_EXTRACTION_PROMPT_VERSION
            payload["instructions"] += (
                " Inspect each page header for Date or Invoice Date, not Due Date. "
                "Return invoiceDate explicitly, with its printed quote and page reference; "
                "do not omit a clearly visible, unambiguous date. Return null if ambiguous. "
                "Do not replace missing service quantities, unit prices or header adjustments "
                "with invented values. Preserve each current-charge amount, not contract value "
                "or amounts billed previously. Serialize numeric fields as JSON numbers or "
                "decimal strings with a decimal POINT and no grouping separators; preserve "
                "the original localized number spelling in reference quotes. For example, "
                "a clearly printed decimal-comma 1573,00 is serialized as 1573.00, not 157300. "
                "A lines entry must represent a monetary charge with a readable amount. "
                "Keep non-charge continuation text in its charge description or documentNotes "
                "with page/quote evidence, not an additional line with a null or invented amount. "
                "Specifically, a product/component row with BOTH unit-price and total-price "
                "cells blank must be retained in documentNotes, including its printed quantity "
                "and product identifiers, rather than lines. This includes built-in software, "
                "installed/included components and product group headings. State that no "
                "separate price is printed; do not call it free or assign a zero amount. "
                "If an actual charge amount is unreadable, retain that uncertainty in a note "
                "and do not guess; arithmetic validation will require review. Renumber only "
                "the monetary charge lines consecutively. Product-Nr, Artikel-Nr, SKU and "
                "part numbers are vendor product identifiers, NOT sourceTaskCode. Copy a "
                "task code only when the source explicitly labels it as a task/job code."
            )
            payload["responseSchema"]["required"].append("invoiceDate")
            # The raw response may contain unpriced context; the financial model remains strict.
            payload["responseSchema"]["$defs"]["ExtractedLine"]["properties"]["amount"]["anyOf"].append(
                {"type": "null"}
            )
            payload["instructions"] += (
                " In this intermediate response, amount may be null ONLY when no charge amount "
                "is printed. Never replace that null with zero to satisfy a schema. The application "
                "retains explicitly cited unpriced installed components as nonfinancial context "
                "and rejects unresolved charge amounts. Every documentNotes entry must have its "
                "own documentNotes.N page/quote reference; omit unsupported guesses. "
                "Copy original PDF text verbatim for documentNotes, not narrated shipment, tax "
                "or approval interpretations. Do not duplicate an unpriced-component explanation "
                "in documentNotes when its cited null-price row is already returned."
            )
            attempt = 1
            while True:
                prompt = json.dumps(payload)
                call.update(pageCount=len(images), prompt=prompt, attempt=attempt)
                raw = provider.complete_vision(prompt, images, system=SYSTEM)
                call["response"] = raw
                call["sourceRepresentationNormalization"] = []
                try:
                    parsed, normalization = normalize_extraction_response(raw)
                    if isinstance(parsed, dict) and isinstance(parsed.get("documentNotes"), list) \
                            and isinstance(parsed.get("references"), list) \
                            and all(isinstance(ref, dict) for ref in parsed["references"]) and any(
                        not any(ref.get("field") == f"documentNotes.{index}" for ref in parsed["references"])
                        for index in range(1, len(parsed.get("documentNotes", [])) + 1)
                    ):
                        parsed, normalization = normalize_extraction_response(raw, page_texts=read_text(pdf))
                    call["sourceRepresentationNormalization"] = normalization
                    invoice = ExtractedInvoice.model_validate(parsed)
                except (ValidationError, json.JSONDecodeError) as exc:
                    if attempt == 2:
                        raise
                    feedback = exc.errors(include_input=False, include_context=False, include_url=False) \
                        if isinstance(exc, ValidationError) else [{"type": "json_invalid", "msg": str(exc)}]
                    call["validationError"] = json.dumps(feedback)
                    call["durationSeconds"] = monotonic() - started
                    write(_join(run_uri, "extraction", f"{package.package_id}.attempt-1.json"), call)
                    output.calls.append(call)
                    payload["instructions"] += (
                        " The previous response failed the supplied JSON schema: "
                        + json.dumps(feedback) + ". Reread the ORIGINAL PDF and return a schema-valid "
                        "response using the numeric and non-charge-row rules above. Do not guess "
                        "unreadable amounts or modify source facts to pass validation. Preserve "
                        "original printed spelling in quotes. Do not echo validation feedback."
                    )
                    call = {**call, "response": None, "validationError": None, "error": None}
                    started = monotonic()
                    attempt += 1
                    continue
                reasons = validate_extraction(invoice, len(images))
                if any("unpricedComponent" in change for change in normalization):
                    reasons.append("Cited unpriced installed component retained as context; no separate amount or financial assessment was invented.")
                blocking_reasons = validate_extraction(
                    invoice, len(images), allow_incomplete_details=allow_provisional_recommendations,
                    corroborated_currency=package.currency if corroborate_archive_currency else None,
                )
                call["validationError"] = "; ".join(blocking_reasons) if blocking_reasons else None
                if attempt == 2 or not corroborate_archive_currency or not blocking_reasons \
                        or "PDF currency conflicts with the pinned archive header." in blocking_reasons \
                        or any("credit/negative amounts require review" in reason for reason in blocking_reasons):
                    break
                call["durationSeconds"] = monotonic() - started
                write(_join(run_uri, "extraction", f"{package.package_id}.attempt-1.json"), call)
                output.calls.append(call)
                payload["instructions"] += (
                    " The previous extraction failed source/arithmetic validation: "
                    + "; ".join(blocking_reasons) + " "
                    "Reread the ORIGINAL PDF and distinguish current charges from contract values, "
                    "cumulative billings and previously billed amounts. Correct only what the "
                    "printed evidence supports. Do not invent or adjust values to make totals balance; "
                    "if the source itself is inconsistent, retain the inconsistency for review. "
                    "Resolve missing quote references and low-confidence rows only by rereading "
                    "the source. Never use zero for a blank/unreadable price. "
                    "Return ONLY fields from responseSchema. Validation feedback is input context, "
                    "not an invoice field; do not echo it or any prompt metadata in the response."
                )
                call = {**call, "response": None, "validationError": None, "error": None}
                started = monotonic()
                attempt += 1
        except Exception as exc:
            call["error"] = f"{type(exc).__name__}: {exc}"
            raise
        finally:
            call["durationSeconds"] = monotonic() - started
            write(_join(run_uri, "extraction", f"{package.package_id}.json"), call)
        output.calls.append(call)
        document = {
            "documentId": package.invoice_id, "uri": source.uri,
            "sha256": digest, "mediaType": "application/pdf",
            "archiveSha256": source.sha256, "archiveMember": member,
        }
        output.documents[package.package_id] = {
            "document": document, "extraction": invoice.model_dump(mode="json", by_alias=True),
            "reviewReasons": reasons,
            "blockingReviewReasons": blocking_reasons,
            "provisionalRecommendations": bool(reasons and not blocking_reasons),
        }
        output.documents[package.package_id]["extraction"]["recommendationEligibility"] = {
            "mode": "PROVISIONAL_DEMO" if allow_provisional_recommendations else "STRICT",
            "reviewReasons": reasons, "blockingReviewReasons": blocking_reasons,
            "requiresAnalystReview": True,
        }
        if corroborate_archive_currency:
            output.documents[package.package_id]["extraction"]["archiveCurrencyEvidence"] = {
                "value": package.currency, "source": "ABBYY invoice header Currency field",
                "archiveSha256": source.sha256, "pdfCurrency": invoice.currency,
                "notPdfPageEvidence": True,
            }
        if blocking_reasons:
            # Keep preprocessed facts only as source evidence; invalid extraction must not be assessed.
            quality = package.data_quality.model_copy(update={
                "review_reasons": [*package.data_quality.review_reasons, *reasons],
            })
            output.packages.append(package.model_copy(update={
                "normalization_status": NormalizationStatus.REVIEW_REQUIRED, "data_quality": quality,
            }))
            continue
        effective_invoice = invoice.model_copy(update={"currency": package.currency}) \
            if corroborate_archive_currency and invoice.currency is None else invoice
        if effective_invoice.currency is None:
            raise ValueError("Validated PDF extraction unexpectedly lacks currency.")
        extracted = normalized_package(
            MvpDocument(document_id=package.invoice_id, uri=source.uri,
                        sha256=digest, country_region=package.country_region),
            effective_invoice, package.run_id, package.created_at_utc,
        )
        output.packages.append(extracted.model_copy(update={
            "package_id": package.package_id, "source": package.source,
            "source_references": {
                **package.source_references,
                **({"original:PO Number": package.po_number} if package.po_number else {}),
                "extraction:documentNotes": json.dumps(invoice.document_notes),
                "extraction:pageReferences": json.dumps([
                    reference.model_dump(mode="json", by_alias=True) for reference in invoice.references
                ]),
            },
            "normalization_status": (
                NormalizationStatus.REVIEW_REQUIRED if reasons else NormalizationStatus.NORMALIZED
            ),
            "data_quality": NormalizationDataQuality(
                source_currencies=[effective_invoice.currency], review_reasons=reasons,
                missing_quantity_line_ids=[line.line_id for line in extracted.lines if line.quantity is None],
                missing_unit_cost_line_ids=[line.line_id for line in extracted.lines if line.unit_cost is None],
            ),
        }))
    return output
