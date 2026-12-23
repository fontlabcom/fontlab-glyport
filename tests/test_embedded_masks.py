# this_file: tests/test_embedded_masks.py
"""Backgrounds that FontLab 9.2 stores inside their layer (Issue 280).

The doubles repeat what FontLab 9.2.9835 did in a live run: ``getMaskLayer``
gives a view with the owner's id, name, anchors, guides, lib and metrics keys,
writes to those reach the owner, ``removeLayer(view)`` does nothing, and an
empty new view is not found again by ``getMaskLayer(False)``.
"""

from copy import copy
from types import SimpleNamespace as NS

import pytest
from test_layer_copy_append import _NATIVE_SERIAL, native_copy  # noqa: F401

from fontlab_glyport.errors import UnsupportedCapability
from fontlab_glyport.model import GSAnchor
from fontlab_glyport.model.backend import AnchorInfo, GuideInfo, HintInfo


class View:
    """The mask of ``owner``: only the shapes are its own."""

    isGeometryView = isMaskLayer = isService = True
    hasEmbeddedMask = hasLegacyMask = isMasterLayer = autoLayer = False

    def __init__(self, owner):
        object.__setattr__(self, "ownerLayer", owner)

    def __getattr__(self, name):
        return getattr(self.ownerLayer, name)

    def __setattr__(self, name, value):
        if name not in {"advanceWidth", "isVisible", "isService"}:
            setattr(self.ownerLayer, name, value)

    def __eq__(self, other):
        return getattr(other, "id", None) == self.ownerLayer.id

    __hash__ = None

    @property
    def shapes(self):
        return list(self.ownerLayer.embedded)

    def addShape(self, shape):
        self.ownerLayer.embedded.append(shape)

    def addShapes(self, shapes):
        self.ownerLayer.embedded.extend(shapes)

    def removeAllShapes(self):
        self.ownerLayer.embedded.clear()

    def takeShapes(self, kind):
        shapes, self.ownerLayer.embedded = self.ownerLayer.embedded, []
        return shapes

    def clearAnchors(self):
        self.ownerLayer.anchors = []

    def addAnchor(self, anchor):
        self.ownerLayer.anchors.append(anchor)

    def appendGuidelines(self, guides):
        self.ownerLayer.guidelines.extend(guides)

    def getMaskLayer(self, create):
        return self.ownerLayer

    def clearMask(self):
        pass

    def clone(self):
        return self.ownerLayer.clone()


def embedding(base, glyph):
    """A layer type that stores a new mask inside the layer."""

    class Embedding(base):
        isGeometryView = False
        embedded = ()

        @property
        def ownerLayer(self):
            return self

        @property
        def hasEmbeddedMask(self):
            return bool(self.embedded)

        @property
        def hasLegacyMask(self):
            return not self.isMaskLayer and self.mask is not None

        @property
        def glyph(self):
            return glyph

        @glyph.setter
        def glyph(self, value):
            assert value is glyph

        def getMaskLayer(self, create):
            if self.isMaskLayer:
                name = self.name.removeprefix("mask.")
                return next((x for x in glyph.layers if x.name == name), None)
            if not self.embedded and (self.mask is not None or not create):
                return self.mask
            if not self.embedded:
                self.embedded = []
            return View(self)

        def clearMask(self):
            if self.embedded:
                self.embedded = []
            elif self.mask is not None:
                glyph.removeLayer(self.mask)

        def clone(self):
            made = super().clone()
            for shape in made.embedded:
                shape.id = next(_NATIVE_SERIAL)
                shape.active, shape.shapeData.name = False, ""
            return made

        def addAnchor(self, anchor):
            self.anchors.append(anchor)

        def clearAnchors(self):
            self.anchors = []

        def addShapes(self, shapes):
            self.shapes.extend(shapes)

        def removeAllShapes(self):
            self.shapes = []

        def appendGuidelines(self, guides):
            self.guidelines.extend(guides)

    return Embedding


@pytest.fixture
def scene(native_copy):  # noqa: F811
    """``native_copy`` whose Regular layer has an embedded mask of three shapes."""
    n = native_copy
    layer = n.layer
    kind = embedding(type(layer), n.glyph)
    shapes = layer.mask.shapes
    layer.mask, layer.__class__ = None, kind
    layer.embedded = list(shapes)
    layer.isMaskLayer = layer.isService = False
    layer.anchors = [NS(id=901, isValid=True, name="top", point=point(5, 6))]
    layer.metricsLeft, layer.mark = "H", 40
    n.shapes = shapes

    def made_layer():
        made = kind(next(_NATIVE_SERIAL))
        made.lib, made.mark, made.unprojected = {}, 0, {}
        made.isMaskLayer = made.isService = False
        return made

    def add(made, back):
        made.isMaskLayer = made.isService = made.name.startswith("mask.")
        for body in n.glyph.layers:
            if body.name.casefold() == made.name.casefold():
                # FontLab's addLayer renames and hides the previous layer.
                body.name += " 1"
                body.isVisible = False
            if made.name == f"mask.{body.name}":
                body.mask = made
        n.glyph.layers.append(made)

    def remove(gone):
        if getattr(gone, "isGeometryView", False):
            return
        n.glyph.layers.remove(gone)
        for body in n.glyph.layers:
            if body.mask is gone:
                body.mask = None

    n.module.flLayer = made_layer
    n.glyph.addLayer, n.glyph.removeLayer = add, remove
    n.state = lambda: (
        layer.id,
        layer.name,
        [a.name for a in layer.anchors],
        list(layer.guidelines),
        dict(layer.lib),
        layer.metricsLeft,
        layer.mark,
        layer.advanceWidth,
        [s.id for s in layer.shapes],
    )
    n.before = n.state()
    return n


def point(x, y):
    return NS(x=lambda: x, y=lambda: y)


def test_background_shows_its_shapes_and_nothing_of_the_layer(scene):
    b = scene.backend
    info = b.background_layer(scene.lid)
    assert info.id != scene.lid
    assert len(info.paths) == 2 and len(info.components) == 1
    assert info.anchors == () and info.guides == ()
    assert b.lib(info.id) == {} and b.mark(info.id) == 0 and b.hints(info.id) == ()
    assert b.layer_metrics_key(info.id, "left") is None
    assert b.lib(scene.lid) and b.mark(scene.lid) == 40
    assert b.layer_metrics_key(scene.lid, "left")


def test_clear_empties_the_background_and_keeps_the_layer(scene):
    b = scene.backend
    token = b.background_layer(scene.lid).id
    b.begin_undo("Clear")
    b.clear_background_layer(scene.lid)
    assert scene.layer in scene.glyph.layers and scene.state() == scene.before
    assert scene.layer.getMaskLayer(False) is None
    assert not b.is_valid(token) and b.is_valid(scene.lid)
    assert ("layer", scene.layer.id) in b._changed, "the layer stores the change"
    b.end_undo()
    published = scene.calls[-1][1]
    assert any(item is scene.layer for item in published)
    assert not any(isinstance(item, View) for item in published)


def test_clear_also_removes_a_separate_mask_hidden_by_the_embedded_one(scene):
    old = scene.module.flLayer()
    old.name = "mask.Regular"
    scene.glyph.addLayer(old, False)
    scene.backend.clear_background_layer(scene.lid)
    assert scene.layer.getMaskLayer(False) is None
    assert not any(x is old for x in scene.glyph.layers)
    assert scene.state() == scene.before


def test_new_background_keeps_its_token_before_it_holds_a_shape(scene):
    b = scene.backend
    scene.layer.embedded = []
    token = b.background_layer(scene.lid).id
    b._writable_layer(token)
    assert b.background_layer(scene.lid).id == token
    assert isinstance(b._object(token), View)
    b._object(token).addShape(scene.shapes[0])
    assert len(b.background_layer(scene.lid).paths) == 1
    assert scene.state() == scene.before


def write_anchor(b, token):
    b._build_anchor = lambda a: NS(id=950, isValid=True, name=a.name, point=point(1, 2))
    b.add_anchor(token, AnchorInfo("", "top", 1, 2))


def write_guide(b, token):
    b._new_guide = lambda g: NS(
        id=951,
        isValid=True,
        isHint=False,
        centerPoint=point(1, 2),
        angle=0,
        name=g.name,
    )
    b.append_guide(token, GuideInfo("", 1, 2, 0, "g"))


WRITES = {
    "anchor": write_anchor,
    "guide": write_guide,
    "lib": lambda b, token: b.set_lib(token, {"own": 1}),
    "mark": lambda b, token: b.set_mark(token, 120),
    "width": lambda b, token: b.set_layer_width(token, 321),
    "metrics key": lambda b, token: b.set_layer_metrics_key(token, "left", "=O"),
}


@pytest.mark.parametrize("name", WRITES)
def test_background_data_goes_to_a_separate_mask_never_to_the_layer(scene, name):
    b = scene.backend
    token = b.background_layer(scene.lid).id
    b.begin_undo("Write")
    WRITES[name](b, token)
    b.end_undo()
    assert len(scene.calls) == 2, "no checkpoint that already has the new layer"
    assert len(scene.calls[0][1]) == 2
    assert scene.state() == scene.before
    mask = scene.layer.getMaskLayer(False)
    assert mask is b._object(token) and mask.name == "mask.Regular"
    assert mask in scene.glyph.layers and not scene.layer.embedded
    assert [s.id for s in mask.shapes] == [s.id for s in scene.shapes]
    assert scene.glyph.activeLayer is scene.bold
    assert b.background_layer(scene.lid).id == token
    written = {
        "anchor": [a.name for a in mask.anchors] == ["top"],
        "guide": len(mask.guidelines) == 1,
        "lib": mask.lib == {"own": 1},
        "mark": mask.mark == 120,
        "width": mask.advanceWidth == 321,
        "metrics key": mask.metricsLeft == "O",
    }
    assert [k for k, done in written.items() if done] == [name]


@pytest.mark.parametrize("late", [False, True])
def test_failed_move_to_a_separate_mask_restores_the_embedded_one(scene, late):
    b = scene.backend
    token = b.background_layer(scene.lid).id
    layers, add = list(scene.glyph.layers), scene.glyph.addLayer

    def fail(made, back):
        if late:
            add(made, back)
        raise RuntimeError("injected")

    scene.glyph.addLayer = fail
    with pytest.raises(RuntimeError, match="injected"):
        b.set_lib(token, {"own": 1})
    assert [x.id for x in scene.glyph.layers] == [x.id for x in layers]
    assert [s.id for s in scene.layer.embedded] == [s.id for s in scene.shapes]
    assert scene.state() == scene.before


def test_empty_writes_leave_the_embedded_mask_in_place(scene):
    b = scene.backend
    token = b.background_layer(scene.lid).id
    b.set_lib(token, {})
    b.set_layer_metrics_key(token, "left", None)
    b.set_layer_width(token, scene.layer.advanceWidth)
    assert scene.layer.embedded and scene.layer.mask is None
    assert scene.state() == scene.before and not scene.calls


def test_collection_rollback_restores_shapes_and_leaves_the_layer_alone(scene):
    b = scene.backend
    token = b.background_layer(scene.lid).id
    state = b.snapshot_collection(token)
    scene.layer.embedded = []
    b.restore_collection(token, state)
    assert [s.id for s in scene.layer.embedded] == [s.id for s in scene.shapes]
    assert scene.state() == scene.before


def assert_embedded(scene, token, *other_layers):
    b = scene.backend
    assert scene.glyph.layers == [scene.layer, scene.bold, *other_layers]
    assert scene.glyph.activeLayer is scene.bold
    assert scene.layer.embedded == scene.shapes
    if not other_layers:
        assert scene.layer.mask is None
    assert scene.state() == scene.before
    view = b._object(token)
    assert isinstance(view, View) and view.ownerLayer is scene.layer
    assert not b._changed and not b._prepared and not b._pending_layer_updates
    assert b._undo_name is None


def test_background_anchor_failure_restores_embedded_shapes_and_allows_retry(
    scene, monkeypatch
):
    b = scene.backend
    foreground = scene.proxy.layers[0]
    background = foreground.background
    anchors = [GSAnchor("a", (1, 2)), GSAnchor("b", (3, 4))]
    for shape in scene.shapes:
        shape.clone = lambda shape=shape: copy(shape)
    b._build_anchor = lambda a: NS(
        id=next(_NATIVE_SERIAL), isValid=True, name=a.name, point=point(a.x, a.y)
    )
    kind = type(scene.layer)
    add = kind.addAnchor

    def fail_second(mask, anchor):
        assert mask is scene.layer.mask and mask.shapes == scene.shapes
        if mask.anchors:
            assert mask.anchors[0].name == "a" and anchor.name == "b"
            raise RuntimeError("second anchor")
        add(mask, anchor)

    with monkeypatch.context() as patch:
        patch.setattr(kind, "addAnchor", fail_second)
        with pytest.raises(RuntimeError, match="second anchor"):
            background.anchors = anchors
    assert_embedded(scene, background.id)
    assert background.id not in b._moved_backgrounds.get(scene.gid, ())
    assert not list(background.anchors)
    for _, items, _ in scene.calls:
        assert all(item is scene.layer or item is scene.glyph for item in items)
    width = foreground.width
    foreground.width = width + 10
    assert scene.layer.advanceWidth == width + 10
    foreground.width = width
    assert_embedded(scene, background.id)
    background.anchors = anchors
    assert [a.name for a in background.anchors] == ["a", "b"]
    assert scene.layer.mask.shapes == scene.shapes
    assert scene.state() == scene.before
    # Undo returns the original shapes to their foreground.
    scene.glyph.removeLayer(scene.layer.mask)
    scene.layer.embedded = list(scene.shapes)
    scene.marker += 1
    assert not list(background.anchors)
    assert_embedded(scene, background.id)


@pytest.mark.parametrize("check", ["_tool_font", "_resolve_tool"])
def test_hint_preflight_refusal_leaves_embedded_background_in_place(scene, check):
    b = scene.backend
    token = b.background_layer(scene.lid).id

    def refuse(*args):
        raise UnsupportedCapability("refused hint edit")

    b._tool_font = lambda *args: scene.fid
    setattr(b, check, refuse)
    with pytest.raises(UnsupportedCapability, match="refused hint edit"):
        b.add_hint(token, HintInfo(True, 10, 20))
    assert_embedded(scene, token)
    assert not scene.calls


@pytest.mark.parametrize("master_index", [0, 2])
def test_hint_refuses_auxiliary_mask_named_like_pending_master_before_move(
    scene, master_index
):
    b = scene.backend
    scene.package.masters = ["Regular", "Bold"]
    scene.package.masters.insert(master_index, "mask.Aux")
    aux = scene.module.flLayer()
    aux.name = "Aux"
    aux.embedded, scene.layer.embedded = scene.layer.embedded, []
    scene.glyph.layers.append(aux)
    token = scene.proxy.layers[3].background.id
    edits = []
    b._tool_font = lambda *args: scene.package.fgId
    b._resolve_tool = lambda *args: lambda **fields: edits.append(fields)
    with pytest.raises(UnsupportedCapability):
        b.add_hint(token, HintInfo(True, 10, 20))
    assert aux.embedded == scene.shapes and aux.mask is None
    assert scene.glyph.layers == [scene.layer, scene.bold, aux]
    assert scene.glyph.activeLayer is scene.bold and scene.state() == scene.before
    assert isinstance(b._object(token), View) and b._object(token).ownerLayer is aux
    assert not edits and not scene.calls
    assert not b._changed and not b._prepared and not b._pending_layer_updates


def test_hint_tool_edits_the_new_mask_by_name(scene):
    b = scene.backend
    token = b.background_layer(scene.lid).id
    edits = []
    b._tool_font = lambda *args: scene.package.fgId
    b._resolve_tool = lambda *args: lambda **fields: edits.append(fields)
    b.add_hint(token, HintInfo(True, 10, 20))
    assert [edit["layer_name"] for edit in edits] == ["mask.Regular"]
    assert scene.layer.mask is b._object(token)
    assert scene.layer.mask.shapes == scene.shapes and not scene.layer.embedded
    assert scene.state() == scene.before and len(scene.calls) == 2


def test_auto_foreground_refuses_embedded_background_write_before_history(scene):
    scene.layer.autoLayer = True
    b = scene.backend
    token = b.background_layer(scene.lid).id
    with pytest.raises(UnsupportedCapability, match="auto layer"):
        b.set_lib(token, {"own": 1})
    assert_embedded(scene, token)
    assert not scene.calls


@pytest.mark.parametrize("name", ["mask.Regular", "mask.REGULAR"])
def test_background_move_refuses_a_name_collision_before_changing_either_mask(
    scene, name
):
    old = scene.module.flLayer()
    old.name = name
    old.isVisible = True
    old.lib = {"old": 1}
    original = type(scene.shapes[0])()
    old.shapes = [original]
    scene.glyph.addLayer(old, False)
    mask = scene.layer.mask
    b = scene.backend
    token = b.background_layer(scene.lid).id
    with pytest.raises(UnsupportedCapability):
        b.set_lib(token, {"own": 1})
    assert_embedded(scene, token, old)
    assert scene.layer.mask is mask and old.shapes == [original]
    assert old.name == name and old.isVisible and old.lib == {"old": 1}
    assert not scene.calls


def test_tools_that_find_layers_by_name_refuse_an_embedded_background(scene):
    b = scene.backend
    with pytest.raises(UnsupportedCapability):
        b._layer_name(b.background_layer(scene.lid).id)


def test_layer_copy_carries_its_embedded_mask_and_adds_one_layer(scene):
    b = scene.backend
    count = len(scene.glyph.layers)
    token = b.append_layer(scene.gid, scene.mid, "Copy", b.snapshot_layer(scene.lid))
    added = b._object(token)
    assert len(scene.glyph.layers) == count + 1
    assert added.name == "Copy" and added.mask is None
    assert [s.isComponent for s in added.embedded] == [False, True, False]
    assert all(s.active and s.shapeData.name == "owned data" for s in added.embedded)
    assert {s.id for s in added.embedded}.isdisjoint(s.id for s in scene.shapes)
    assert scene.state() == scene.before
    assert [s.id for s in scene.layer.embedded] == [s.id for s in scene.shapes]


def test_layer_copy_refuses_a_missing_reference_in_the_embedded_mask(scene):
    b = scene.backend
    snapshot = b.snapshot_layer(scene.lid)
    snapshot.foreground.embedded[1].shapeData.componentLayer = "Missing"
    before = len(scene.glyph.layers)
    with pytest.raises((ValueError, UnsupportedCapability)):
        b.append_layer(scene.gid, scene.mid, "Copy", snapshot)
    assert len(scene.glyph.layers) == before


def test_history_uses_the_layer_token_for_its_embedded_background(scene):
    from fontlab_glyport.model.history_scope import _entry_token

    b = scene.backend
    b.background_layer(scene.lid)
    assert _entry_token(b, "layer", scene.layer) == scene.lid
    assert _entry_token(b, "layer", View(scene.layer)) == scene.lid


def test_layer_transform_leaves_the_embedded_background_in_place(scene, monkeypatch):
    from fontlab_glyport.model import fontlab_backend

    b, layer = scene.backend, scene.layer
    moved = []

    def apply(self, transform):  # FontLab 9.2 moves the stored mask too
        moved.append(transform)
        for shape in self.embedded:
            shape.transform = "moved"

    monkeypatch.setattr(type(layer), "applyTransform", apply, raising=False)
    monkeypatch.setattr(
        fontlab_backend, "_import_qtgui", lambda: NS(QTransform=lambda *v: v)
    )
    monkeypatch.setattr(b, "_stage_shapes", lambda lid: ())
    before = [shape.transform for shape in layer.embedded]
    b.transform_layer(scene.lid, (1, 0, 0, 1, 7, 0))
    assert moved == [(1, 0, 0, 1, 7, 0)]
    assert [shape.transform for shape in layer.embedded] == before


def test_ungrouped_write_is_published_once_with_the_new_mask_layer(scene):
    b = scene.backend
    token = b.background_layer(scene.lid).id
    b.set_lib(token, {"own": 1})
    assert len(scene.calls) == 2, "one checkpoint, one change"
    mask = scene.layer.mask
    assert [any(x is y for y in scene.calls[1][1]) for x in (scene.layer, mask)] == [
        True,
        True,
    ]
    assert not b._changed and not b._prepared


def test_held_background_follows_undo_and_never_becomes_the_layer(scene):
    b, layer = scene.backend, scene.layer
    token = b.background_layer(scene.lid).id

    def held():
        found = b._object(token)
        assert found is not b._object(scene.lid)
        return found

    # Undo gives a new wrapper of the same layer.
    fresh = copy(layer)
    fresh.embedded = list(layer.embedded)
    scene.glyph.layers[scene.glyph.layers.index(layer)] = fresh
    layer.isValid = False
    scene.marker += 1
    assert isinstance(held(), View) and held().ownerLayer is fresh
    assert b._object(scene.lid) is fresh
    # A write makes a separate mask; Undo removes it, Redo brings it back.
    b.set_lib(token, {"own": 1})
    made = held()
    assert made is fresh.mask
    scene.glyph.removeLayer(made)  # the marker returns to the last value read
    fresh.embedded = list(scene.shapes)
    assert isinstance(held(), View) and held().ownerLayer is fresh
    fresh.embedded = []
    scene.glyph.addLayer(made, False)
    scene.marker += 1
    assert held() is made and made.lib == {"own": 1}
