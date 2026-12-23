# this_file: tests/test_component_forms.py
"""FontLab writes a component directly in the element or inside elementData."""

import pytest

from fontlab_glyport.model.creation import required

BASE = {"glyphName": "A"}
MOVE = {"xOffset": 20}
DIRECT = {"component": BASE, "transform": MOVE, "locked": True}
NESTED = {"elementData": {"component": BASE}, "transform": MOVE}
OUTLINE = {"elementData": {"contours": []}}


def layers(*elements):
    layer = {"name": "Regular", "advanceWidth": 600, "elements": list(elements)}
    return {"layers": [layer]}


@pytest.mark.parametrize("element", [DIRECT, NESTED], ids=["direct", "nested"])
def test_required_when_component_in_either_form_then_same_result(element):
    assert required(layers(OUTLINE, element), {"Regular"}) == {
        "Regular": ([(1, BASE, MOVE)], 600)
    }


@pytest.mark.parametrize("element", [DIRECT, NESTED], ids=["direct", "nested"])
def test_required_when_component_changed_or_lost_then_differs(element):
    before = required(layers(element), {"Regular"})
    moved = {**element, "transform": {"xOffset": 21}}
    assert required(layers(moved), {"Regular"}) != before
    assert required(layers(OUTLINE), {"Regular"}) != before


def test_required_when_element_data_is_a_reference_then_no_component():
    shared = {"elementData": "component.2"}
    assert required(layers(shared), {"Regular"}) == {"Regular": ([], 600)}
