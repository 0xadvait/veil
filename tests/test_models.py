"""The advertised model catalog.

The point of these is that the listing can only ever grow: the catalog mirrors
what the Chat app offers, the SDK's ``TEE_LLM`` enum is folded in on top, and
neither source can silently drop a model an agent is already configured for.
"""

from __future__ import annotations

from opengradient import TEE_LLM

from veil import models


def test_catalog_ids_are_bare_wire_names():
    # The gateway is sent `claude-opus-5`, never `anthropic/claude-opus-5` --
    # both the SDK and the Chat app strip the provider prefix before the wire.
    for model in models.CATALOG:
        assert "/" not in model.id, model.id


def test_catalog_ids_are_unique():
    ids = [m.id for m in models.CATALOG]
    assert len(ids) == len(set(ids))


def test_every_provider_has_a_label():
    for model in models.CATALOG:
        assert model.provider in models.PROVIDER_LABELS, model.provider


def test_catalog_covers_the_models_the_chat_app_offers():
    # The ten the SDK enum lagged on, which is what this catalog exists to fix,
    # plus a couple of long-standing ones to catch a wholesale regression.
    expected = {
        "gpt-5.6-luna",
        "gpt-5.6-terra",
        "gpt-5.6-sol",
        "claude-sonnet-5",
        "claude-opus-5",
        "claude-fable-5",
        "gemini-3.6-flash",
        "gemini-3.5-flash-lite",
        "grok-4.5",
        "grok-4.3",
        "hermes-4-405b",
        "glm-5.2",
        "deepseek-v4-pro",
    }
    assert expected <= {m.id for m in models.CATALOG}


def test_known_models_is_a_superset_of_the_sdk_enum():
    # Folding the enum in is what keeps a model the Chat app has retired (but
    # the network still serves) listed, and picks up anything a future SDK adds.
    sdk_ids = {m.value.split("/", 1)[1] for m in TEE_LLM}
    assert sdk_ids <= set(models.known_model_ids())


def test_known_models_includes_the_whole_catalog_first():
    known = models.known_model_ids()
    assert known[: len(models.CATALOG)] == [m.id for m in models.CATALOG]
    assert len(known) == len(set(known))


def test_default_model_is_in_the_catalog():
    assert models.get(models.DEFAULT_MODEL) is not None


def test_owned_by_reports_the_provider_for_curated_models():
    assert models.owned_by("claude-opus-5") == "anthropic"
    assert models.owned_by("deepseek-v4-pro") == "deepseek"
    # An id we don't curate keeps the generic owner rather than guessing.
    assert models.owned_by("some-future-model") == "opengradient"


def test_by_provider_hides_superseded_models_by_default():
    visible = {m.id for _label, entries in models.by_provider() for m in entries}
    assert "claude-opus-5" in visible
    assert "claude-opus-4-8" not in visible

    everything = {
        m.id for _label, entries in models.by_provider(include_legacy=True) for m in entries
    }
    assert "claude-opus-4-8" in everything


def test_by_provider_separates_chat_from_image_models():
    chat = {m.id for _label, entries in models.by_provider() for m in entries}
    image = {m.id for _label, entries in models.by_provider(kind=models.IMAGE) for m in entries}
    assert "gpt-image-2" in image
    assert not chat & image
