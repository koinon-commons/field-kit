"""Tests for offline HTML form generation."""

import json
import re
from pathlib import Path

from koinon_schema import Building

from field_kit.form_gen import generate_form_html, schema_field_names, write_form


def test_form_contains_no_external_urls() -> None:
    html_text = generate_form_html()
    assert not re.search(r"https?://", html_text, re.IGNORECASE)


def test_form_schema_fields_match_building_model() -> None:
    form_path = write_form()
    text = form_path.read_text(encoding="utf-8")
    m = re.search(r"const SCHEMA_FIELDS = (\[.*?\]);", text)
    assert m is not None
    embedded = json.loads(m.group(1))
    expected = [f for f in Building.model_fields if f not in {"field_provenance", "field_history"}]
    assert embedded == expected
    assert embedded == schema_field_names()
    assert Path(form_path).exists()
