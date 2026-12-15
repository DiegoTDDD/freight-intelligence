"""Validate ANP daily gas-point reports without mixing receipts and deliveries."""

import calendar
import csv
import hashlib
import io
import re
from collections import defaultdict
from decimal import Decimal
from typing import Any

MAX_BYTES = 8 * 1024 * 1024
LEGACY_UNITS_SHA256 = "c885e815d1c00048d41e5aecb299bb7ffe44f03bffeb6543fababaf2223ac67e"
LEGACY_UNITS_URL = ("https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/arquivos/"
                    "arquivos-movimentacao-de-gas-natural-em-gasodutos-de-transporte/metadados-gn-sim.pdf")
LEGACY_UNITS_FILE = "anp_gas_units_2026_06.pdf"
POINT_TYPES = {"Ponto de Recebimento": "receipt", "Ponto de Entrega": "delivery"}
HEADERS = [
    "Código da Instalação de Transporte", "Nome da Instalação de Transporte",
    "Nome da Instalação de Gasoduto", "Código da Instalação de Gasoduto",
    "Tipo da instalação de Gasoduto", "Nome do Município da Instalação de Gasoduto",
    "Nome da UF da Instalação de Gasoduto", "Nome do Operador da instalação de Gasoduto",
    "Código do Operador da Instalação de Gasoduto",
    "Nome do Carregador que usa a Instalação de Gasoduto",
    "Código do Carregador que usa a Instalação de Gasoduto",
    "Nome do Contrato da Instalação de Gasoduto", "Nome da Variável",
]


def parse_number(value):
    text = value.strip()
    text = re.sub(r"^-\s+", "-", text)  # Legacy CSVs separate a negative sign with spaces.
    if len(text) > 32 or not re.fullmatch(
        r"-?(?:\d+|\d{1,3}(?:\.\d{3})+)(?:,\d+)?(?:[Ee][+-]?\d{1,2})?", text
    ):
        raise ValueError("Missing or invalid ANP realized volume")
    return Decimal(text.replace(".", "").replace(",", "."))


def parse_month(raw, year, month, *, deduplicate_identical=False, legacy_unit_contract=None):
    if legacy_unit_contract is not None and (year != 2021 or legacy_unit_contract != LEGACY_UNITS_SHA256):
        raise ValueError("Unreviewed ANP legacy unit contract or reference year")
    if not raw or len(raw) > MAX_BYTES:
        raise ValueError("Empty or oversized ANP gas report")
    try:
        text = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        text = raw.decode("cp1252")
    reader = csv.reader(io.StringIO(text, newline=""), delimiter=";")
    header = next(reader)
    days = calendar.monthrange(year, month)[1]
    expected_dates = [f"{day:02}/{month:02}/{year}" for day in range(1, days + 1)]
    def historical_header(values):
        return [value.strip().casefold().replace(" do gasoduto", " de gasoduto") for value in values]

    header_matches = header[:13] == HEADERS or (
        year < 2025 and historical_header(header[:13]) == historical_header(HEADERS))
    if (not header_matches or header[13:13 + days] != expected_dates
            or any(value.strip() for value in header[13 + days:])):
        raise ValueError("ANP gas columns or full calendar month differ from the contract")
    totals: defaultdict[Any, Decimal] = defaultdict(Decimal)
    seen: dict[Any, Any] = {}
    operator_names: dict[str, str] = {}
    missing: defaultdict[Any, int] = defaultdict(int)
    observed: defaultdict[Any, int] = defaultdict(int)
    negatives: defaultdict[Any, int] = defaultdict(int)
    source_rows, selected_rows = 0, 0
    missing_cells = []
    exact_duplicates_excluded = 0
    missing_shipper_id_rows = 0
    realized_variables = {"Volume Realizado (mil m³)"}
    if year == 2022:
        realized_variables.add("Realizado (mil m³)")  # Reviewed explicit-unit legacy label.
    if year == 2021 and legacy_unit_contract == LEGACY_UNITS_SHA256:
        realized_variables.add("Volume Realizado")  # Official metadata page 2 defines thousand m³.
    for row in reader:
        if not row or all(not value.strip() for value in row):
            continue
        source_rows += 1
        if len(row) != len(header):
            raise ValueError("ANP gas report has malformed rows")
        if any(value.strip() for value in row[13 + days:]):
            raise ValueError("ANP gas report contains values outside calendar-day columns")
        if row[12].strip() not in realized_variables:
            continue
        point_type = POINT_TYPES.get(row[4].strip())
        if point_type is None:
            raise ValueError("Unknown ANP realized-volume point type")
        if any(not row[index].strip() for index in (0, 3, 7, 8)):
            raise ValueError("ANP realized volume lacks required identifiers")
        if not row[10].strip():
            if year >= 2025 or not row[9].strip():
                raise ValueError("ANP realized volume lacks required identifiers")
            missing_shipper_id_rows += 1
        key = tuple(row[index].strip() for index in (0, 3, 4, 8, 10, 11))
        if not row[10].strip():
            key = (*key, row[9].strip())  # Preserve named legacy shipper, never invent an ID.
        if key in seen:
            if deduplicate_identical and seen[key] == row:
                exact_duplicates_excluded += 1
                continue
            raise ValueError("Duplicate ANP point/operator/shipper/contract volume row")
        seen[key] = row
        operator_id, operator = row[8].strip(), row[7].strip()
        if operator_id in operator_names and operator_names[operator_id] != operator:
            raise ValueError("Conflicting ANP operator identities")
        operator_names[operator_id] = operator
        group = (operator_id, point_type)
        totals[group] += Decimal(0)
        for day, cell in enumerate(row[13:13 + days], 1):
            if not cell.strip():
                missing[group] += 1
                missing_cells.append({"date": f"{year:04}-{month:02}-{day:02}",
                                      "operator_id": operator_id, "point_id": row[3].strip(),
                                      "point_name": row[2].strip(), "point_type": point_type,
                                      "source_record": source_rows + 1,
                                      "reason": "Blank realized-volume source cell; no reported value"})
                continue  # Missing remains missing, never a zero-volume observation.
            value = parse_number(cell)
            totals[group] += value
            observed[group] += 1
            negatives[group] += int(value < 0)
        selected_rows += 1
    if not selected_rows or {key[1] for key in totals} != {"receipt", "delivery"}:
        raise ValueError("ANP month lacks realized receipts or deliveries")
    rows = [{"year": year, "month": month, "operator_id": operator_id,
             "operator": operator_names[operator_id], "point_type": point_type,
             "volume_thousand_m3": float(total), "calendar_days": days,
             "observed_daily_values": observed[(operator_id, point_type)],
             "missing_daily_values": missing[(operator_id, point_type)],
             "negative_daily_values": negatives[(operator_id, point_type)]}
            for (operator_id, point_type), total in sorted(totals.items())]
    return rows, {"year": year, "month": month, "sha256": hashlib.sha256(raw).hexdigest(),
                  "bytes": len(raw), "source_rows": source_rows,
                  "realized_volume_rows": selected_rows, "daily_values": selected_rows * days,
                  "missing_daily_values": sum(missing.values()),
                  "missing_cells": missing_cells,
                  "exact_duplicate_rows_excluded": exact_duplicates_excluded,
                  "missing_shipper_id_rows": missing_shipper_id_rows,
                  "negative_daily_values": sum(negatives.values()),
                  **({"legacy_unit_contract_sha256": legacy_unit_contract} if legacy_unit_contract else {})}


def annual_volumes(monthly):
    """Reject partial years; report gross point events, never receipts plus deliveries."""
    if not monthly:
        raise ValueError("No gas observations")
    year, = {row["year"] for row in monthly}
    if {row["month"] for row in monthly} != set(range(1, 13)):
        raise ValueError("A complete twelve-month gas year is required")
    seen: set[tuple[Any, ...]] = set()
    totals: defaultdict[str, Decimal] = defaultdict(Decimal)
    for row in monthly:
        key = (row["month"], row["operator_id"], row["point_type"])
        if key in seen or row["point_type"] not in {"receipt", "delivery"}:
            raise ValueError("Duplicate or invalid monthly gas aggregation")
        seen.add(key)
        if row["calendar_days"] != calendar.monthrange(year, row["month"])[1]:
            raise ValueError("Incorrect gas observation calendar")
        value = Decimal(str(row["volume_thousand_m3"]))
        if not value.is_finite() or value < 0:
            raise ValueError("Invalid aggregated gas volume")
        totals[row["point_type"]] += value
    for month in range(1, 13):
        if {row["point_type"] for row in monthly if row["month"] == month} != {"receipt", "delivery"}:
            raise ValueError("Missing gas point type in a calendar month")
    # Explicit conversion: source thousand m3 to million m3. No density conversion.
    return {"year": year, **{kind: float(value / 1000) for kind, value in totals.items()},
            "missing_daily_values": {
                kind: sum(row["missing_daily_values"] for row in monthly if row["point_type"] == kind)
                for kind in ("receipt", "delivery")
            },
            "negative_daily_values": sum(row["negative_daily_values"] for row in monthly)}
