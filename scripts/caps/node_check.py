"""Node-image workflow gate (jobs dated >= 2026-12-14): four-node
manifest, anatomy/physics/material specs, gate records.
Verbatim from caps.py main() (2026-12-13 split)."""
import json
import os
import re

from .common import fail


def check_nodes(job, job_dir, mode):
    # Node-image workflow hard gate (2026-12-13 user direction):
    # subsequent videos are built node-first （效果→痛点→解决方案→CTA),
    # so from 2026-12-14 the storyboard manifest is a structured
    # pre-generation field + gate record, not prose. Earlier jobs
    # (incl. the 2026-12-13 person-mode first day) are unaffected.
    job_date = str(job.get("date") or "")
    if job_date >= "2026-12-14":
        manifest_path = os.path.join(job_dir, "node-manifest.json")
        if not os.path.isfile(manifest_path):
            fail("node-image workflow: no node-manifest.json next to "
                 "the job — jobs from 2026-12-14 are built node-first "
                 "（效果→痛点→解决方案→CTA, 2026-12-13 user direction); "
                 "write the manifest skeleton before generation and "
                 "fill gate records as each node still passes")
        try:
            with open(manifest_path, encoding="utf-8") as f:
                manifest = json.load(f)
        except Exception as e:
            fail(f"node-manifest.json is not valid JSON: {e}")
        for field in ("job_slug", "goal", "mode", "anchor",
                      "restrictions", "acceptance_gates"):
            if not manifest.get(field):
                fail(f"node-manifest.json: missing prompt-pack field "
                     f"{field!r}")
        if manifest.get("mode") != mode:
            fail(f"node-manifest.json mode {manifest.get('mode')!r} "
                 f"does not match job mode {mode!r}")
        nodes = manifest.get("nodes") or []
        names = [n.get("node") if isinstance(n, dict) else None
                 for n in nodes]
        if names != ["effect", "pain", "solution", "cta"]:
            fail("node-manifest.json: nodes must be exactly "
                 "['effect', 'pain', 'solution', 'cta'] in story "
                 f"order （效果→痛点→解决方案→CTA), got {names}")
        for n in nodes:
            tag = n["node"]
            for field in ("maps_to", "image_prompt", "video_prompt",
                          "anatomy_spec"):
                if not str(n.get(field) or "").strip():
                    fail(f"node {tag}: missing {field} — node spec is "
                         "written before generation (anchor verbatim, "
                         "anatomy constraints: which hand / palm / "
                         "thumb / arm front-or-behind / mirror "
                         "occlusion, or explicit no-hands)")
            spec = str(n["anatomy_spec"]).lower()
            no_hands = ("no hand" in spec or "无手" in spec
                        or "hands not in frame" in spec)
            if not no_hands and not (
                    re.search(r"\b(left|right)\b|左手|右手", spec)
                    and re.search(r"palm|thumb|掌心|手背|拇指", spec)
                    and re.search(r"front|behind|身前|身后|背后", spec)):
                fail(f"node {tag}: anatomy_spec must state which hand "
                     "(left/right), palm/thumb direction, and arm in "
                     "front of or behind the body （身前/身后分区）, or "
                     "state explicitly that no hands are in frame — "
                     "a bare 'anatomically normal hands' is not "
                     "acceptable (2026-12-13 人体结构门）")
            # 探针后管线 v2 (2026-12-13): segment length + keyframe
            # pair. Only inside the >=2026-12-14 manifest gate, so
            # earlier jobs validate exactly as before.
            dur_s = n.get("segment_duration_s")
            if isinstance(dur_s, bool) or not isinstance(
                    dur_s, (int, float)) or not 2 <= dur_s <= 4:
                fail(f"node {tag}: segment_duration_s {dur_s!r} must "
                     "be a number in 2-4 — 一段一动作、段长 2-4 秒"
                     "（8 秒多 beat 已退役，探针后管线 v2 "
                     "2026-12-13); narration length is carried by "
                     "still micro-motion hold, not multi-beat action")
            kp = n.get("keyframe_pair")
            if not isinstance(kp, dict) or not all(
                    str(kp.get(k) or "").strip()
                    for k in ("first", "last")):
                fail(f"node {tag}: keyframe_pair{{first, last}} "
                     "required — 关键帧对（动作前/后状态图）替代单"
                     "节点图，图生视频只演中间过渡（探针后管线 v2)")
            for k in ("first", "last"):
                kp_path = kp[k] if os.path.isabs(kp[k]) else \
                    os.path.join(job_dir, kp[k])
                if not os.path.isfile(kp_path):
                    fail(f"node {tag}: keyframe_pair.{k} not found: "
                         f"{kp[k]}")
            physics = n.get("physics_spec")
            if not isinstance(physics, dict) or any(
                    not str(physics.get(f) or "").strip()
                    for f in ("light_source", "mirror",
                              "support_surface")):
                fail(f"node {tag}: physics_spec must state "
                     "light_source (direction/position/time), mirror "
                     "(position+angle, or explicit none/无镜） and "
                     "support_surface — 物理视觉规律五项（镜子/影子/"
                     "重力/空间/结构自然规律，2026-12-13） are judged "
                     "against this spec; prompts likewise state light "
                     "direction, mirror position (if any) and support "
                     "surface")
            if "material_transfer" not in n:
                fail(f"node {tag}: material_transfer field missing — "
                     "state the transfer chain (start -> end + "
                     "material state at each step, 物料行为细则） or "
                     "explicit null when the node has no transfer")
            transfer = n["material_transfer"]
            if transfer is not None:
                transfer = str(transfer).strip()
                if not transfer or ("->" not in transfer
                                    and "→" not in transfer):
                    fail(f"node {tag}: material_transfer must name "
                         "start -> end with the material state at "
                         "each step (e.g. 'pump press -> clear gel "
                         "blob on pad face -> pad to dry back'), or "
                         "be explicit null — end-state-only is not "
                         "acceptable (2026-12-13 物料行为细则）")
            image = str(n.get("image") or "").strip()
            if not image:
                fail(f"node {tag}: no node image recorded — node "
                     "stills are generated and gated before "
                     "image-to-video")
            image_path = image if os.path.isabs(image) else os.path.join(
                job_dir, image)
            if not os.path.isfile(image_path):
                fail(f"node {tag}: node image not found: {image}")
            gate = n.get("gate_record") or {}
            for g in ("anatomy", "commonsense", "gender_identity"):
                if gate.get(g) not in ("PASS", "N/A"):
                    fail(f"node {tag}: gate_record.{g} is "
                         f"{gate.get(g)!r}, must be PASS (N/A only "
                         "where genuinely not applicable) — a failed "
                         "node still is regenerated, never animated "
                         "in the hope motion hides it")
            if mode == "person" and gate.get("gender_identity") != "PASS":
                fail(f"node {tag}: person mode gate_record."
                     "gender_identity must be PASS, not N/A "
                     "(2026-12-12 性别硬门）")
            if not gate.get("evidence"):
                fail(f"node {tag}: gate_record has no evidence frames "
                     "— node stills are viewed enlarged and the "
                     "evidence is filed (hand segments at <=0.5s "
                     "density, 2026-12-13 手部加密帧检）")
