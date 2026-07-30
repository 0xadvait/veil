"""The model catalog Veil advertises.

This mirrors the catalog the OpenGradient Chat app ships (`lib/constants/models.ts`),
so an agent pointed at Veil can reach the same lineup a browser user sees. Ids
here are the **bare** wire names -- the gateway is sent `claude-opus-5`, not
`anthropic/claude-opus-5` -- which is what the SDK sends (`model.split("/")[1]`)
and what the Chat app sends (`modelToGatewayModel`). The provider lives in its
own field, for grouping and for `owned_by` on `/v1/models`.

Why a hand-maintained list rather than deriving everything from the SDK's
``TEE_LLM`` enum, as this used to: the enum ships on the SDK's release cadence
and lags the network. As of `opengradient` 1.1.3 it is missing ten models the
gateway already serves and the Chat app already offers -- the GPT-5.6 trio,
Claude Sonnet 5 / Opus 5 / Fable 5, Gemini 3.6 Flash and 3.5 Flash Lite, and
Grok 4.5 / 4.3 -- so an agent probing `/v1/models` never learned they existed.

The enum is still folded in (see :func:`known_model_ids`) so anything it adds
later shows up without an edit here, and nothing that used to be listed can
regress. Neither list is a gate: the gateway is the source of truth for what is
routable, and Veil forwards whatever `model` the agent sends. This catalog is a
listing, so it can be generous.
"""

from __future__ import annotations

from dataclasses import dataclass

#: Text models, reached through ``/v1/chat/completions``.
CHAT = "chat"
#: Image-output models. Also reached through ``/v1/chat/completions`` (the
#: gateway returns the images on the final frame, alongside the signed text
#: content), which is how the Chat app's Image Studio calls them.
IMAGE = "image"


@dataclass(frozen=True)
class Model:
    """One model as Veil advertises it."""

    #: Bare wire name, sent verbatim in the request's ``model`` field.
    id: str
    #: Display name, matching the Chat app's label for the same model.
    name: str
    #: Upstream provider, used for grouping and ``owned_by``.
    provider: str
    description: str
    kind: str = CHAT
    #: Superseded by a newer model but still routable, and still valid on
    #: existing agent configs. Mirrors the Chat app's `hidden` flag: kept out of
    #: `og-veil models` unless `--all`, always present on `/v1/models`.
    legacy: bool = False


#: Human-readable heading per provider, in the order `og-veil models` prints
#: them. Keyed by the provider prefix the Chat app's model ids carry.
PROVIDER_LABELS: dict[str, str] = {
    "anthropic": "Anthropic",
    "openai": "OpenAI",
    "google": "Google",
    "x-ai": "xAI",
    "deepseek": "DeepSeek",
    "bytedance": "ByteDance",
    "nous": "Nous Research",
    "zai": "Z.ai",
}


# The curated catalog, mirroring `CHAT_MODELS` and `IMAGE_GENERATION_MODELS` in
# the Chat app -- same models, same display names, same order within a provider.
# DeepSeek is served through ByteDance's ModelArk but is credited to DeepSeek,
# as the Chat app does (`getModelFamily`).
CATALOG: tuple[Model, ...] = (
    # ---- Anthropic / Claude ----
    Model(
        id="claude-haiku-4-5",
        name="Haiku 4.5",
        provider="anthropic",
        description="Fast, low-cost replies for everyday tasks",
    ),
    Model(
        id="claude-sonnet-5",
        name="Sonnet 5",
        provider="anthropic",
        description="Balanced all-rounder for writing and code",
    ),
    Model(
        id="claude-sonnet-4-6",
        name="Sonnet 4.6",
        provider="anthropic",
        description="Balanced all-rounder for writing and code",
        legacy=True,
    ),
    Model(
        id="claude-opus-5",
        name="Opus 5",
        provider="anthropic",
        description="Latest Opus -- top-tier reasoning for complex work",
    ),
    Model(
        id="claude-opus-4-8",
        name="Opus 4.8",
        provider="anthropic",
        description="Top-tier reasoning for complex work",
        legacy=True,
    ),
    Model(
        id="claude-fable-5",
        name="Fable 5",
        provider="anthropic",
        description="Anthropic's most capable model for demanding work",
    ),
    # ---- OpenAI / ChatGPT ----
    Model(
        id="gpt-4.1-nano",
        name="GPT-4.1 Nano",
        provider="openai",
        description="Cheapest option for simple tasks",
    ),
    Model(
        id="gpt-5-mini",
        name="GPT-5 Mini",
        provider="openai",
        description="Fast and affordable for daily use",
    ),
    Model(
        id="gpt-5",
        name="GPT-5",
        provider="openai",
        description="Powerful all-rounder, previous generation",
    ),
    Model(
        id="gpt-5.6-luna",
        name="GPT-5.6 Luna",
        provider="openai",
        description="Latest GPT model for fast everyday work",
    ),
    Model(
        id="gpt-5.6-terra",
        name="GPT-5.6 Terra",
        provider="openai",
        description="Latest GPT model with strong reasoning at balanced cost",
    ),
    Model(
        id="gpt-5.6-sol",
        name="GPT-5.6 Sol",
        provider="openai",
        description="Most capable latest GPT model",
    ),
    Model(
        id="gpt-5.5",
        name="GPT-5.5",
        provider="openai",
        description="Most capable for hard problems",
        legacy=True,
    ),
    # ---- Google / Gemini ----
    Model(
        id="gemini-3.6-flash",
        name="Gemini 3.6 Flash",
        provider="google",
        description="Latest Gemini for agentic and multimodal work",
    ),
    Model(
        id="gemini-3.5-flash-lite",
        name="Gemini 3.5 Flash Lite",
        provider="google",
        description="Low-cost Gemini for fast, high-volume tasks",
    ),
    Model(
        id="gemini-2.5-pro",
        name="Gemini 2.5 Pro",
        provider="google",
        description="Deep reasoning with a huge context window",
    ),
    Model(
        id="gemini-2.5-flash-lite",
        name="Gemini 2.5 Flash Lite",
        provider="google",
        description="Cheapest for high-volume tasks",
    ),
    Model(
        id="gemini-3.5-flash",
        name="Gemini 3.5 Flash",
        provider="google",
        description="Latest Gemini - fast and highly capable",
        legacy=True,
    ),
    # ---- xAI / Grok ----
    Model(
        id="grok-4.5",
        name="Grok 4.5",
        provider="x-ai",
        description="Latest Grok with strong reasoning and live web awareness",
    ),
    Model(
        id="grok-4.3",
        name="Grok 4.3",
        provider="x-ai",
        description="Top-tier reasoning with live web and X",
    ),
    Model(
        id="grok-4-fast",
        name="Grok 4 Fast",
        provider="x-ai",
        description="Quick answers at low cost",
    ),
    Model(
        id="grok-4",
        name="Grok 4",
        provider="x-ai",
        description="Solid all-around performance",
    ),
    # ---- DeepSeek (via ByteDance ModelArk) ----
    Model(
        id="deepseek-v4-flash",
        name="DeepSeek V4 Flash",
        provider="deepseek",
        description="Fast, low-cost DeepSeek model",
    ),
    Model(
        id="deepseek-v4-pro",
        name="DeepSeek V4 Pro",
        provider="deepseek",
        description="Deep reasoning model with a 1024K context window",
    ),
    # ---- ByteDance / Seed ----
    Model(
        id="seed-2.0-lite",
        name="Seed 2.0 Lite",
        provider="bytedance",
        description="Lightweight and budget-friendly",
    ),
    Model(
        id="seed-1.8",
        name="Seed 1.8",
        provider="bytedance",
        description="Most capable Seed model, strong multilingual",
    ),
    Model(
        id="seed-1.6",
        name="Seed 1.6",
        provider="bytedance",
        description="Balanced choice for everyday use",
    ),
    # ---- Nous Research / Hermes ----
    # Open-weight, neutrally-aligned models, served through the gateway's Nous
    # (OpenAI-compatible) provider.
    Model(
        id="hermes-4-405b",
        name="Hermes 4 405B",
        provider="nous",
        description="Flagship Hermes -- strong reasoning, steerable and uncensored",
    ),
    Model(
        id="hermes-4-70b",
        name="Hermes 4 70B",
        provider="nous",
        description="Fast, low-cost open-weight assistant",
    ),
    # ---- Z.ai / GLM ----
    Model(
        id="glm-5.2",
        name="GLM-5.2",
        provider="zai",
        description="Frontier-class reasoning at low cost",
    ),
    # ---- Image generation ----
    # Called like any other chat completion; the generated images come back on
    # the response (they sit outside the signed output hash, like the Chat app's
    # Image Studio path). Ids are already bare on the wire in the Chat app.
    Model(
        id="gemini-3.1-flash-image",
        name="Nano Banana 2",
        provider="google",
        description="Latest, highest quality",
        kind=IMAGE,
    ),
    Model(
        id="gemini-2.5-flash-image",
        name="Nano Banana",
        provider="google",
        description="Faster and lower cost",
        kind=IMAGE,
        legacy=True,
    ),
    Model(
        id="gpt-image-2",
        name="GPT Image 2",
        provider="openai",
        description="OpenAI's high-fidelity image model",
        kind=IMAGE,
    ),
    Model(
        id="seedream-5.0-lite",
        name="Seedream 5.0 Lite",
        provider="bytedance",
        description="Newest Seedream -- fast, high-resolution images",
        kind=IMAGE,
    ),
    # Wire id and display name genuinely differ here; kept as the Chat app has
    # them so the id an agent sends stays the one the gateway knows.
    Model(
        id="seedance-4.5",
        name="Seedream 4.5",
        provider="bytedance",
        description="High-resolution cinematic image generation",
        kind=IMAGE,
    ),
    Model(
        id="seedream-4.0",
        name="Seedream 4.0",
        provider="bytedance",
        description="Sharp, high-resolution images",
        kind=IMAGE,
        legacy=True,
    ),
    Model(
        id="glm-image",
        name="GLM-Image",
        provider="zai",
        description="Low-cost image generation",
        kind=IMAGE,
    ),
    Model(
        id="grok-2-image",
        name="Aurora",
        provider="x-ai",
        description="Photorealistic generation",
        kind=IMAGE,
        legacy=True,
    ),
)

#: What `og-veil test` sends when no `--model` is given. Cheap and fast, so the
#: one-off smoke test costs next to nothing, and it is the Chat app's own
#: free-tier default (`FREE_TIER_DEFAULT_MODEL`) so every account can run it.
DEFAULT_MODEL = "claude-haiku-4-5"

_BY_ID: dict[str, Model] = {m.id: m for m in CATALOG}


def get(model_id: str) -> Model | None:
    """The catalog entry for a bare model id, or ``None`` if it isn't curated.

    ``None`` does not mean unroutable -- the gateway decides that, and ids from
    the SDK enum are routable without appearing here.
    """
    return _BY_ID.get(model_id)


def _sdk_model_ids() -> list[str]:
    """Bare model ids from the SDK's ``TEE_LLM`` enum.

    Each enum value is ``provider/model``; a value without a provider prefix is
    taken as-is rather than dropped.
    """
    from opengradient import TEE_LLM

    ids = []
    for member in TEE_LLM:
        _provider, _, name = member.value.partition("/")
        ids.append(name or member.value)
    return ids


def known_model_ids() -> list[str]:
    """Every model id Veil advertises: the catalog, then SDK-only extras.

    The catalog comes first in its curated order, followed by anything in the
    SDK's ``TEE_LLM`` enum that isn't in it (sorted) -- older generations the
    Chat app has retired from its UI, plus any model a future SDK adds before
    this catalog is updated. Union, never intersection: this list only ever
    grows relative to what either source knows.
    """
    extra = sorted(set(_sdk_model_ids()) - _BY_ID.keys())
    return [m.id for m in CATALOG] + extra


def owned_by(model_id: str) -> str:
    """The ``owned_by`` value for a model on ``/v1/models``.

    The upstream provider for a curated model. SDK-only ids keep the generic
    ``opengradient`` this endpoint has always reported, since the enum's
    provider prefix has already been stripped by the time we see the id.
    """
    model = _BY_ID.get(model_id)
    return model.provider if model else "opengradient"


def by_provider(*, include_legacy: bool = False, kind: str = CHAT) -> list[tuple[str, list[Model]]]:
    """Catalog models of one ``kind``, grouped for display.

    Returns ``(provider label, models)`` pairs in :data:`PROVIDER_LABELS` order,
    skipping providers that have nothing to show.
    """
    groups = []
    for provider, label in PROVIDER_LABELS.items():
        models = [
            m
            for m in CATALOG
            if m.provider == provider and m.kind == kind and (include_legacy or not m.legacy)
        ]
        if models:
            groups.append((label, models))
    return groups
