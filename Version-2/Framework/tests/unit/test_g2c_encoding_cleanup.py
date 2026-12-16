# Regression tests for g2c.clean_dataframe_encoding and export_to_csv (issue #54).
# Synthetic in-memory data and pytest tmp_path only; no real spreadsheets or images.
import csv

import numpy as np
import pandas as pd
import pytest

import g2c

# Mojibake built from code points so the file stays pure ASCII.
MOJIBAKE = 'Ni' + chr(0xC3) + chr(0xB1) + 'os'
CLEAN = 'Ni' + chr(0xF1) + 'os'

PANDAS_MAJOR = int(pd.__version__.split('.')[0])
# Text dtypes are constructed explicitly so the result does not depend on the
# default dtype of the installed pandas major version.
TEXT_DTYPES = ['object', pd.StringDtype()]
if PANDAS_MAJOR >= 3:
    TEXT_DTYPES.append('str')


def _dtype_id(dtype):
    return str(dtype)


def _read_rows(path):
    with open(path, newline='', encoding='utf-8') as handle:
        return list(csv.reader(handle))


@pytest.mark.parametrize('dtype', TEXT_DTYPES, ids=_dtype_id)
def test_missing_cell_stays_missing_and_mojibake_is_cleaned(dtype):
    df = pd.DataFrame({'text': pd.Series(['x', np.nan, MOJIBAKE], dtype=dtype)})

    result = g2c.clean_dataframe_encoding(df)

    assert result['text'].iloc[0] == 'x'
    assert pd.isna(result['text'].iloc[1])
    assert result['text'].iloc[2] == CLEAN


@pytest.mark.parametrize('dtype', TEXT_DTYPES, ids=_dtype_id)
def test_input_frame_is_not_mutated(dtype):
    df = pd.DataFrame(
        {'text': pd.Series(['x', np.nan, MOJIBAKE], dtype=dtype), 'count': [1, 2, 3]}
    )
    before = df.copy(deep=True)

    g2c.clean_dataframe_encoding(df)

    pd.testing.assert_frame_equal(df, before)
    assert df['text'].iloc[2] == MOJIBAKE


def test_numeric_columns_are_unchanged():
    df = pd.DataFrame({'i': [1, 2, 3], 'f': [1.5, np.nan, 3.0], 't': ['a', 'b', 'c']})

    result = g2c.clean_dataframe_encoding(df)

    pd.testing.assert_series_equal(result['i'], df['i'])
    pd.testing.assert_series_equal(result['f'], df['f'])


def test_non_missing_non_string_values_in_object_column_still_become_text():
    df = pd.DataFrame({'mixed': pd.Series([1, 'a', 2.5, np.nan], dtype='object')})

    result = g2c.clean_dataframe_encoding(df)

    assert list(result['mixed'].iloc[:3]) == ['1', 'a', '2.5']


@pytest.mark.parametrize('dtype', TEXT_DTYPES, ids=_dtype_id)
def test_export_writes_blank_not_nan_and_cleans_mojibake(tmp_path, dtype):
    df = pd.DataFrame(
        {
            'A': pd.Series(['HST - DRUPAL FIELDS', 'r1', 'r2'], dtype=dtype),
            'B': pd.Series(['Title', MOJIBAKE, 'Plain'], dtype=dtype),
            'C': pd.Series(['Related Collection', np.nan, 'Coll'], dtype=dtype),
            'D': pd.Series(['Accession Number', 'ACC-1', 'ACC-2'], dtype=dtype),
        }
    )
    output = tmp_path / 'export.csv'

    result = g2c.export_to_csv(df, str(output))

    assert result.success
    rows = _read_rows(output)
    header = rows[0]
    source = header.index('Source')
    headline = header.index('Headline')
    # rows[1] is the mapping row itself; rows[2] and rows[3] are data rows.
    assert rows[2][source] == ''
    assert rows[2][headline] == CLEAN
    assert rows[3][source] == 'Coll'
    assert all(cell != 'nan' for row in rows for cell in row)


@pytest.mark.parametrize('dtype', TEXT_DTYPES, ids=_dtype_id)
def test_date_created_for_blank_and_nan_like_components(tmp_path, dtype):
    nan = np.nan
    columns = {
        'A': ['HST - DRUPAL FIELDS', 'r1', 'r2', 'r3', 'r4', 'r5'],
        'B': ['Accession Number', 'ACC-1', 'ACC-2', 'ACC-3', 'ACC-4', 'ACC-5'],
        'productionDateMonth': ['', nan, 'nan', nan, '6', nan],
        'productionDateDay': ['', nan, 'nan', nan, '4', nan],
        'productionDateYear': ['', nan, 'nan', '1942', '1942.0', nan],
        'coverageStartDateMonth': ['', nan, nan, nan, nan, '3'],
        'coverageStartDateDay': ['', nan, nan, nan, nan, '15'],
        'coverageStartDateYear': ['', nan, nan, nan, nan, '1975'],
    }
    df = pd.DataFrame(
        {name: pd.Series(values, dtype=dtype) for name, values in columns.items()}
    )
    output = tmp_path / 'export.csv'

    result = g2c.export_to_csv(df, str(output))

    assert result.success
    assert result.production_count == 2
    assert result.coverage_count == 1
    rows = _read_rows(output)
    date_col = rows[0].index('DateCreated')
    # rows[1] is the mapping row; rows[2:] are the five data rows.
    assert [row[date_col] for row in rows[2:]] == [
        '0000-00-00',
        '0000-00-00',
        '1942-00-00',
        '1942-06-04',
        '1975-03-15',
    ]
