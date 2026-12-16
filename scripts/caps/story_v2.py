"""Story structure v2 (2026-12-16 user): seven-step suspense loop.

Opt-in via job.story_structure == "v2_20261216". Old jobs unchanged.
Seven steps: result_slice -> suspense_question -> character_gap ->
dilemma -> key_action -> reveal -> emotional_landing. Info layers
release gradually per info_layer_variant (2026-12-16 user-approved
alternation: why=what/why/meaning, how=what/how/meaning,
four=what/why/how/meaning); identity reveal timing is a written
decision, not a default.
"""
from .common import fail

V2_ROLES = ["result_slice", "suspense_question", "character_gap",
            "dilemma", "key_action", "reveal", "emotional_landing"]


def _roles(b):
    r = b.get("role")
    return [r] if isinstance(r, str) else r if isinstance(r, list) else []


def _need(obj, keys, label):
    if not isinstance(obj, dict):
        fail(f"story v2: {label} missing — required object {keys}")
    for k in keys:
        if not str(obj.get(k) or "").strip():
            fail(f"story v2: {label}.{k} empty")


def check_story_v2(job, beats, regret_zh, regret_en, core_zh, core_en):
    first_at = {}
    for i, b in enumerate(beats):
        roles = _roles(b)
        if not roles:
            fail(f"story v2: beat {i} has no role {V2_ROLES}")
        for r in roles:
            if r not in V2_ROLES:
                fail(f"story v2: beat {i} role {r!r} not in {V2_ROLES}")
            first_at.setdefault(r, i)
    missing = [r for r in V2_ROLES if r not in first_at]
    if missing:
        fail(f"story v2: missing step(s) {missing} — seven steps "
             "result_slice/suspense_question/character_gap/dilemma/"
             "key_action/reveal/emotional_landing all required")
    order = [first_at[r] for r in V2_ROLES]
    if order != sorted(order):
        fail("story v2: steps out of order — information releases "
             "gradually, emotion accumulates gradually")
    if first_at["result_slice"] != 0:
        fail("story v2: opening beat must be result_slice — an "
             "incomplete answer first, not name/biography")
    def text(roles, lang):
        sep = "" if lang == "zh" else " "
        return sep.join(b[lang] for b in beats
                        if set(_roles(b)) & set(roles))
    if regret_zh not in text(["character_gap", "dilemma"], "zh") or \
            regret_en not in text(["character_gap", "dilemma"], "en"):
        fail("story v2: regret_line must sit in character_gap/"
             "dilemma beat (人物缺口/现实困境)")
    if core_zh not in text(["reveal", "emotional_landing"], "zh") or \
            core_en not in text(["reveal", "emotional_landing"], "en"):
        fail("story v2: core_line must sit in reveal/"
             "emotional_landing beat (答案揭晓/情感落点)")
    # Content core: related to user, useful, speaks the unsaid.
    _need(job.get("user_value"),
          ["relevance", "usefulness", "unsaid_line"], "user_value")
    if not str(job.get("human_root") or "").strip():
        fail("story v2: human_root empty — name the bottom human "
             "drive (greatest good/evil/flaw it touches)")
    roots = job.get("six_roots")
    if not isinstance(roots, list) or not [r for r in roots
                                           if str(r).strip()]:
        fail("story v2: six_roots must list the sense-connections "
             "carrying the story (眼耳鼻舌身意中实际用到的)")
    _need(job.get("sensory"), ["visual", "gaze", "voice"], "sensory")
    # Info-layer variant gate: the alternation experiment is only
    # readable if each version actually carries its layers. The
    # off-track layer may be a one-line sketch (cron wording), so
    # it is allowed but not required; the on-track layers must be
    # written out. Without this, a how-version job missing `how`
    # passed on why/meaning alone and the comparison was void.
    variant = job.get("info_layer_variant")
    layers_by_variant = {
        "why": ["what", "why", "meaning"],
        "how": ["what", "how", "meaning"],
        "four": ["what", "why", "how", "meaning"],
    }
    if variant not in layers_by_variant:
        fail("story v2: info_layer_variant must be why|how|four "
             f"(got {variant!r}) — 12-17 why / 12-18 how / "
             "12-19 four, unpublished version carries over")
    _need(job.get("info_layers"), layers_by_variant[variant],
          f"info_layers[{variant}]")
    _need(job.get("suspense"),
          ["incomplete_answer", "question", "reveal"], "suspense")
    ident = job.get("identity_reveal")
    _need(ident, ["timing", "reason"], "identity_reveal")
    if ident["timing"] not in ("early", "late"):
        fail("story v2: identity_reveal.timing must be early|late "
             "— early if identity is the biggest contrast, late if "
             "reveal reinterprets earlier behaviour")
