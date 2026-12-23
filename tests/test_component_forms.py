# this_file: tests/test_component_forms.py
"""FontLab writes a component directly in the element or inside elementData."""

import pytest

from fontlab_glyport.errors import UnsupportedCapability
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


SHARED = {"id": "part.1", "component": BASE}
OUTLINES = {"id": "outline.1", "contours": []}


@pytest.mark.parametrize(
    "element",
    [
        {"elementData": "part.1", "transform": MOVE},
        {"elementData": {"href": "part.1"}, "transform": MOVE},
        {"href": "shape.1", "transform": MOVE},
    ],
    ids=["data-label", "data-href", "element-href"],
)
def test_required_when_shared_in_same_glyph_then_component_found(element):
    first = {"id": "shape.1", "elementData": SHARED, "transform": {"xOffset": 5}}
    data = layers(element)
    data["layers"].append({"name": "Bold", "elements": [first]})
    assert required(data, {"Regular"}) == {"Regular": ([(0, BASE, MOVE)], 600)}


def test_required_when_bare_label_then_shared_transform_kept():
    first = {"id": "shape.1", "component": BASE, "transform": MOVE}
    data = layers("shape.1")
    data["layers"].append({"name": "Bold", "mask": {"elements": [first]}})
    assert required(data, {"Regular"}) == {"Regular": ([(0, BASE, MOVE)], 600)}


def test_required_when_shared_data_is_an_outline_then_no_component():
    data = layers({"elementData": OUTLINES}, {"elementData": "outline.1"})
    assert required(data, {"Regular"}) == {"Regular": ([], 600)}


@pytest.mark.parametrize(
    "element",
    ["gone", {"elementData": "gone"}, {"href": "gone"}, {"href": "loop"}, 7],
)
def test_required_when_reference_unresolvable_then_refused(element):
    data = layers(element, {"id": "loop", "elementData": "loop"})
    with pytest.raises(UnsupportedCapability, match=r"gone|loop|7"):
        required(data, {"Regular"})


def test_required_when_other_layer_unresolvable_then_ignored():
    data = layers(DIRECT)
    data["layers"].append({"name": "Bold", "elements": ["gone"]})
    assert required(data, {"Regular"}) == {"Regular": ([(0, BASE, MOVE)], 600)}
