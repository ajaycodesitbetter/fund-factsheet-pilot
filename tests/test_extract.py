"""Tests on tiny synthetic strings shaped like the real text layers, so they run without the PDFs."""
import sys
sys.path.insert(0, 'src')
from extract import fix_spaces, iso, _parse, backward_parse

def test_split_digits_are_joined():
    # CHAT splits digits with spaces
    assert fix_spaces('As Of 0 9/30/2026') == 'As Of 09/30/2026'
    assert fix_spaces('99. 53%') == '99.53%'

def test_date_to_iso():
    assert iso('09/30/2026') == '2026-09-30'

def test_top10_after_heading():
    txt = 'Nvidia Corp\n6.92%\nAlphabet Inc\n5.45%\n'
    assert _parse(txt) == [('Nvidia Corp', 6.92), ('Alphabet Inc', 5.45)]

def test_wrapped_name_known_failure():
    # WTAI: a name wrapped over two lines keeps only the last line. This documents the bug, it does not endorse it.
    txt = 'Taiwan Semiconductor\nManufacturer ADR\n3.12%\n'
    assert _parse(txt) == [('Manufacturer ADR', 3.12)]

def test_table_before_heading_fallback():
    # AIEQ: ticker, company, weight, repeated, after a double header
    txt = 'TICKER COMPANY\n% WT.\nTICKER COMPANY\n% WT.\nTEL\nTE Connectivity PLC\n6.38%\nAFL\nAflac Inc\n4.33%\n'
    assert backward_parse(txt) == [('TE Connectivity PLC', 6.38), ('Aflac Inc', 4.33)]
