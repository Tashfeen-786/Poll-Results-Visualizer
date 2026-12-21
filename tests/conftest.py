"""Shared Pytest fixtures for Poll Results Visualizer tests."""

from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.data_generation.generator import build_question_catalog, _generate_clean_base_df, _inject_controlled_imperfections
from src.preprocessing.cleaner import clean_survey_dataframe


@pytest.fixture(scope="session")
def catalog_df():
    return build_question_catalog()


@pytest.fixture(scope="session")
def raw_sample_df():
    base = _generate_clean_base_df(n_respondents=120, seed=123)
    return _inject_controlled_imperfections(base, seed=223)


@pytest.fixture(scope="session")
def cleaned_sample_pair(raw_sample_df, catalog_df):
    return clean_survey_dataframe(raw_sample_df, catalog_df)
