"""Shared formulas must keep the same text Excel would adjust, and must not eat defined names."""
import os
import sys

sys.path.insert(0, os.path.dirname(__file__))
from share import round_constants, share_sheet, shift_formula, strip_value_styles


def test_relative_row_moves_and_absolute_row_stays():
    src = "('Layer 1 Attention'!C901-$IZ8)*$JA8*INDEX(Layer1_ln2_gain,1,1)"
    got = shift_formula(src, 1)
    assert got == "('Layer 1 Attention'!C902-$IZ9)*$JA9*INDEX(Layer1_ln2_gain,1,1)"


def test_defined_name_is_not_a_cell():
    assert shift_formula('INDEX(Layer1_ln2_gain,1,1)', 3) == 'INDEX(Layer1_ln2_gain,1,1)'
    assert shift_formula('INDEX(Layer1,1)', 3) == 'INDEX(Layer1,1)'


def test_quoted_text_is_left_alone():
    assert shift_formula('IF(A1="A1",B2,0)', 1) == 'IF(A2="A1",B3,0)'


def test_growing_window_is_not_shared():
    # Position t sums a longer range than position t-1. A shared formula cannot say that.
    row8 = b'<c r="C8" s="1"><f>EXP(C8-MAX($C8:$C8))</f><v /></c>'
    row9 = b'<c r="C9" s="1"><f>EXP(C9-MAX($C8:$C9))</f><v /></c>'
    xml, folded = share_sheet(b'<sheetData>' + row8 + row9 + b'</sheetData>')
    assert folded == 0
    assert b't="shared"' not in xml


def test_absolute_row_that_changes_is_not_shared():
    # $I$9 and $I$10 are both absolute. A shared formula would keep $I$9 on every row.
    row8 = b'<c r="B8" s="1"><f>Tokens!$I$9</f><v /></c>'
    row9 = b'<c r="B9" s="1"><f>Tokens!$I$10</f><v /></c>'
    xml, folded = share_sheet(b'<sheetData>' + row8 + row9 + b'</sheetData>')
    assert folded == 0
    assert b't="shared"' not in xml


def test_same_shift_becomes_one_master():
    row8 = b'<c r="C8" s="1"><f>(\'Layer 1 Attention\'!C901-$IZ8)*$JA8*INDEX(Layer1_ln2_gain,1,1)</f><v /></c>'
    row9 = b'<c r="C9" s="1"><f>(\'Layer 1 Attention\'!C902-$IZ9)*$JA9*INDEX(Layer1_ln2_gain,1,1)</f><v /></c>'
    xml, folded = share_sheet(b'<sheetData>' + row8 + row9 + b'</sheetData>')
    assert folded == 1
    assert b'ref="C8:C9"' in xml
    assert b'<f t="shared" si="0"/>' in xml


def test_weight_digits_shrink_and_formulas_stay():
    xml = b'<c r="C8" s="1"><v>0.01628217101097107</v></c><c r="D8" s="1"><f>C8+1</f><v>0.01628217101097107</v></c>'
    out = round_constants(xml)
    assert b'0.01628217' in out
    assert b'<f>C8+1</f><v>0.01628217101097107</v>' in out


def test_number_cells_lose_style_and_formulas_keep_it():
    xml = b'<c r="C8" s="29"><v>0.1</v></c><c r="D8" s="29"><f>C8+1</f><v /></c>'
    out = strip_value_styles(xml)
    assert b'<c r="C8"><v>0.1</v></c>' in out
    assert b'<c r="D8" s="29"><f>C8+1</f><v /></c>' in out


if __name__ == '__main__':
    test_relative_row_moves_and_absolute_row_stays()
    test_defined_name_is_not_a_cell()
    test_quoted_text_is_left_alone()
    test_growing_window_is_not_shared()
    test_absolute_row_that_changes_is_not_shared()
    test_same_shift_becomes_one_master()
    test_weight_digits_shrink_and_formulas_stay()
    test_number_cells_lose_style_and_formulas_keep_it()
    print('share ok')
