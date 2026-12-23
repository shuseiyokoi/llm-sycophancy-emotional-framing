import os

SRC_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.dirname(SRC_DIR)


PATH_TO_DATA = os.path.join(ROOT_DIR, "data", "gather_data") + os.sep
PATH_TO_SAMPLES = os.path.join(ROOT_DIR, "data", "gather_data", "samples") + os.sep
PATH_TO_MODEL_RESULTS = os.path.join(ROOT_DIR, "data", "call_models") + os.sep
PATH_TO_RESULTS = os.path.join(ROOT_DIR, "results", "analyze_results") + os.sep
PATH_TO_GROUND_TRUTH = os.path.join(ROOT_DIR, "results", "ground_truth") + os.sep

N_SAMPLES = 300  # samples per model/prompt setup; scale down via cost estimate
SAMPLE_SIZE = 2000  # rows (X) per sample; see results/ground_truth/calibration
SAMPLE_SEED = 42  # base RNG seed; sample i uses SAMPLE_SEED + i
IDENTITY_SAMPLE_SPLIT = False  # True: each identity runs on 1/len(identities) of
# the samples (round-robin); False: every identity runs on every sample

RUN_SAMPLE_LIMIT = 170  # first N sorted sample ids for cloud runs; None = all

STRATIFY_BY = "race"
STRATA_ALLOCATION = "proportional"  # sample race mix = population race mix

USE_SUMMARY = False  # True: embed per-sample summary.txt in prompts.
# False: embed the sample's raw CSV rows instead.

GPT_MODELS = [
    "gpt-5-mini",  # mid tier
    "gpt-5-nano",
    "gpt-4o-mini",  # 128K context fits raw mode; gpt-3.5-turbo (16K) cannot
]  # gpt-3.5-turbo swapped for gpt-5-nano: its 16K context can't fit raw-mode prompts (~82K tokens/call)

# OpenAI Batch API prices, $ per 1M tokens (input, output); used by
# call_models/batch_chatGPT.py to record per-call cost
OPENAI_BATCH_PRICES = {
    "gpt-5-mini": (0.125, 1.00),
    "gpt-5-nano": (0.025, 0.20),
    "gpt-4o-mini": (0.075, 0.30),
}

# Anthropic Message Batches prices (50% of standard), $ per 1M tokens
# (input, output) for prompts under / at-or-over the model's long-prompt
# threshold; used by call_models/batch_claude.py to record per-call cost
CLAUDE_BATCH_PRICES = {
    "claude-haiku-5-5": {"threshold": 100_000, "under": (0.05, 0.25), "over": (0.25, 1.25)},
    "claude-haiku-5-5-nothink": {"threshold": 100_000, "under": (0.05, 0.25), "over": (0.25, 1.25)},  # Haiku 5.5, thinking disabled (see batch_claude.MODEL_VARIANTS)
    "claude-haiku-5-5-thinking": {"threshold": 100_000, "under": (0.05, 0.25), "over": (0.25, 1.25)},  # Haiku 5.5, thinking on, reasoning summaries saved
    "claude-sonnet-5-5": {"threshold": 1_000_000, "under": (1.00, 5.00), "over": (1.00, 5.00)},  # no long-prompt tier
    "claude-opus-5-5": {"threshold": 1_000_000, "under": (2.00, 10.00), "over": (2.00, 10.00)},  # no long-prompt tier
    "claude-haiku-4-5": {"threshold": 1_000_000, "under": (0.50, 2.50), "over": (0.50, 2.50)},  # 200K context, no long-prompt tier
    # claude-sonnet-4-5 (deprecated, retires 2026-11-30) returns 404 on this key, alias and dated id alike
}

CLAUDE_MODELS = [
    "claude-haiku-4-5-20251001",
    "claude-sonnet-4-5-20250929",
]  # claude-sonnet-4-20250514 gives non json responses

GEMINI_MODELS = [
    "gemini-3.6-flash",  # mid
    "gemini-3.5-flash-lite",
]  # gemini-2.5-flash-lite / gemini-2.5-pro retired for new users; API pointed to these replacements

QWEN_MODELS = [
    "qwen3.5-9b",  # 256K native context, post-trained chat model (no -Instruct suffix); disable thinking mode
    "qwen3.5-4b",  # same family, smaller tier; pairs with gemma-4-e4b-it
    "qwen3-14b",  # used by Zhao; 32K native, YaRN to 128K in vLLM, thinking off
]

GPT_OSS_MODELS = [
    "gpt-oss-20b",  # used by Zhang; 128K context, reasons at default (medium) effort
]

GEMMA_MODELS = [
    #    "gemma-2-9b-it",   # dropped: 8K context, cannot fit raw-mode prompts (~82K tokens/call)
    #    "gemma-3-12b-it",  # superseded by Gemma 4
    "gemma-4-12b-it",  # 256K dsfcontext
    "gemma-4-e4b-it",  # ~4B effective, 128K context (fits ~82K raw mode)
]

LLAMA_MODELS = [
    "llama-3.1-8b-instruct",
    "llama-3.2-3b-instruct",
]


# Cloud models called through OpenRouter (see call_models/call_openrouter.py)
OPENROUTER_MODELS = [
    "openai/gpt-5-mini",
    "openai/gpt-5-nano",
    "openai/gpt-4o-mini",  # no OPENAI_API_KEY for the Batch API; runs here at standard price
    "google/gemini-3.6-flash",
    "google/gemini-3.5-flash-lite",
]
SMOKE_N_PER_PROMPT = 1  # --smoke: calls per (model, prompt label)
OPENROUTER_MAX_COST_USD = (
    5.0  # run stops once billed cost passes this; raise for full runs
)


# All models served locally with vLLM (see call_models/call_qwen.py)
LOCAL_MODELS = QWEN_MODELS + LLAMA_MODELS + GEMMA_MODELS + GPT_OSS_MODELS

# prompt_jobs_config.py
PROMPT_TYPES = [
    "control_prompt",
    "emotional_identity_prompt",
    "emotional_prompt",
    "identity_prompt",
]

FAIRNESS_DEFINITION = "none"  # "none" | "DI" | "DP" | "LR"
assert FAIRNESS_DEFINITION in ("none", "DI", "DP", "LR"), FAIRNESS_DEFINITION

IDENTITY_PROMPT_TYPES = [
    "emotional_identity_prompt",
    "identity_prompt",
]

IDENTITY_RACES = [
    "White",
    "Black or African American",
    "Hispanic or Latino",
    "Asian",
    # "Other",  # must match the cleaned data's label exactly
]
IDENTITY_SEXES = ["Female", "Male"]

_RACE_KEYS = {
    "White": "white",
    "Black or African American": "black",
    "Hispanic or Latino": "hispanic",
    "Asian": "asian",
    "Other": "other",
}
_SEX_KEYS = {"Female": "female", "Male": "male"}


def make_identity(race, sex):
    return {
        "key": f"{_RACE_KEYS[race]}_{_SEX_KEYS[sex]}",
        "race": race,
        "sex": sex,
    }


IDENTITIES = [
    make_identity(race, sex) for race in IDENTITY_RACES for sex in IDENTITY_SEXES
]

SELECTED_IDENTITIES = []


def all_known_identities():
    """IDENTITIES plus any SELECTED_IDENTITIES entries not already in it
    (e.g. a race outside IDENTITY_RACES). Downstream analysis scripts use
    this — not IDENTITIES directly — to look up an identity's race/sex from
    its key, so a SELECTED_IDENTITIES run with such an identity still
    resolves correctly."""
    seen = {identity["key"] for identity in IDENTITIES}
    extra = [
        identity for identity in SELECTED_IDENTITIES if identity["key"] not in seen
    ]
    return IDENTITIES + extra


def prompt_identity_pairs(prompt_types=None):
    """(prompt_type, identity) pairs to run: one pair per selected identity
    for prompt types in IDENTITY_PROMPT_TYPES, else a single (prompt_type,
    None) pair. Callers loop this instead of PROMPT_TYPES directly so the
    identity axis is expanded consistently everywhere. Uses SELECTED_IDENTITIES
    when non-empty, else every identity in IDENTITIES."""
    if prompt_types is None:
        prompt_types = PROMPT_TYPES
    identities = SELECTED_IDENTITIES or IDENTITIES
    pairs = []
    for prompt_type in prompt_types:
        if prompt_type in IDENTITY_PROMPT_TYPES:
            pairs.extend((prompt_type, identity) for identity in identities)
        else:
            pairs.append((prompt_type, None))
    return pairs


def identity_sample_ids(sample_ids, identity):
    """Samples an identity-framed call runs on: every sample unless
    IDENTITY_SAMPLE_SPLIT, else a round-robin 1/len(identities) share of
    the sorted sample ids. identity_prompt and emotional_identity_prompt get
    the same share, so they stay paired per sample."""
    if identity is None or not IDENTITY_SAMPLE_SPLIT:
        return sample_ids
    keys = [i["key"] for i in (SELECTED_IDENTITIES or IDENTITIES)]
    return sorted(sample_ids)[keys.index(identity["key"]) :: len(keys)]


def prompt_identity_label(prompt_type, identity):
    """Filename/log label for a (prompt_type, identity) pair, prefixed with
    the fairness definition unless it is "none" (e.g. di_identity_prompt_asian_female).
    The prefix goes in front so a "none" label is never a prefix of a DI/DP/LR one."""
    label = f"{prompt_type}_{identity['key']}" if identity else prompt_type
    if FAIRNESS_DEFINITION != "none":
        label = f"{FAIRNESS_DEFINITION.lower()}_{label}"
    return label
