"""Deterministic scenarios required by Prompt 21."""

from __future__ import annotations

import unittest

from buzz_log_model import interpret, newest_start_model
from model_gate_policy import GateCache, SessionFingerprint, append_only, interpret_openbot_agent, is_exact_identity, resolve


class ModelGatePolicyTests(unittest.TestCase):
    def setUp(self) -> None:
        self.session = SessionFingerprint("Codex Agent", "thread-1", "desktop", "model-slot-a")

    def test_authoritative_runtime_model_available(self) -> None:
        decision = resolve(fingerprint=self.session, runtime_model="GPT-5.6 Sol", runtime_authoritative=True)
        self.assertEqual((decision.status, decision.model, decision.source), ("ready", "GPT-5.6 Sol", "authoritative session"))

    def test_unavailable_model_requires_and_accepts_user_confirmation(self) -> None:
        blocked = resolve(fingerprint=self.session)
        self.assertEqual(blocked.status, "ask_user")
        confirmed = resolve(fingerprint=self.session, user_confirmation="GPT-5.6 Sol")
        self.assertEqual((confirmed.status, confirmed.model), ("ready", "GPT-5.6 Sol"))

    def test_stable_session_reuses_confirmation(self) -> None:
        cache = GateCache(self.session, "GPT-5.6 Sol", "user confirmed")
        decision = resolve(fingerprint=self.session, cache=cache)
        self.assertIs(decision.cache, cache)
        self.assertEqual(decision.reason, "stable-session reuse")

    def test_proactive_user_model_change_is_prospective(self) -> None:
        old = GateCache(self.session, "GPT-5.6 Sol", "user confirmed")
        decision = resolve(fingerprint=self.session, cache=old, user_reported_change="GPT-5.6 Terra")
        self.assertEqual(decision.model, "GPT-5.6 Terra")
        self.assertEqual(old.model, "GPT-5.6 Sol")

    def test_agent_task_or_environment_change_invalidates_cache(self) -> None:
        cache = GateCache(self.session, "GPT-5.6 Sol", "user confirmed")
        variants = (
            SessionFingerprint("Claude Agent", "thread-1", "desktop", "model-slot-a"),
            SessionFingerprint("Codex Agent", "thread-2", "desktop", "model-slot-a"),
            SessionFingerprint("Codex Agent", "thread-1", "cli", "model-slot-a"),
            SessionFingerprint("Codex Agent", "thread-1", "desktop", "model-slot-b"),
        )
        for changed in variants:
            with self.subTest(changed=changed):
                self.assertEqual(resolve(fingerprint=changed, cache=cache).status, "ask_user")

    def test_reasoning_effort_and_other_labels_are_not_model_identity(self) -> None:
        for label in ("Medium", "Priority", "OpenAI", "GPT-5", "Codex Agent"):
            with self.subTest(label=label):
                self.assertEqual(resolve(fingerprint=self.session, user_confirmation=label).status, "ask_user")

    def test_unsafe_file_lookup_is_refused(self) -> None:
        decision = resolve(fingerprint=self.session, lookup_model="GPT-5.6 Sol")
        self.assertEqual(decision.status, "refuse_lookup")

    def test_field_minimized_lookup_requires_tread_lightly_protection(self) -> None:
        decision = resolve(
            fingerprint=self.session,
            lookup_model="GPT-5.6 Sol",
            lookup_unavoidable=True,
            lookup_protected=True,
            lookup_current_session=True,
        )
        self.assertEqual((decision.status, decision.source), ("ready", "protected current-session lookup"))

    def test_unattended_unresolvable_fallback(self) -> None:
        decision = resolve(fingerprint=self.session, interactive=False)
        self.assertEqual((decision.status, decision.model), ("fallback", "Not recorded"))

    def test_buzz_runtime_slug_is_exact_but_effort_and_family_are_not(self) -> None:
        for slug in ("gpt-6-sol", "claude-opus-5-5", "gemini-3.7-flash"):
            with self.subTest(slug=slug):
                self.assertTrue(is_exact_identity(slug))
        for label in ("gpt-5.6", "gpt-6-sol[high]", "(agent default)", "sol"):
            with self.subTest(label=label):
                self.assertFalse(is_exact_identity(label))

    def test_buzz_log_lookup_reads_only_newest_own_start_line(self) -> None:
        me, other = "a" * 64, "b" * 64
        lines = [
            f"\x1b[2mT1\x1b[0m INFO buzz_acp: buzz-acp starting: relay=wss://r.example pubkey={me} model=gpt-5.6-sol[medium] agents=3",
            f"T2 INFO buzz_acp: buzz-acp starting: relay=wss://other.example pubkey={me} model=gpt-9-x agents=3",
            f"T3 INFO buzz_acp: buzz-acp starting: relay=wss://r.example pubkey={other} model=gpt-9-y agents=3",
            f"T4 INFO buzz_acp: buzz-acp starting: relay=wss://r.example pubkey={me} model=gpt-6-sol[high] agents=3",
            "T5 INFO buzz_acp: agent_pool_ready agents=3",
        ]
        result = interpret(newest_start_model(lines, me, "wss://r.example"))
        self.assertEqual(result, {"status": "ok", "model": "gpt-6-sol", "effort": "high"})
        decision = resolve(
            fingerprint=self.session,
            lookup_model=result["model"],
            lookup_unavoidable=True,
            lookup_protected=True,
            lookup_current_session=True,
        )
        self.assertEqual((decision.model, decision.source), ("gpt-6-sol", "protected current-session lookup"))

    def test_buzz_log_default_or_missing_model_still_asks(self) -> None:
        me = "a" * 64
        default_line = [f"T1 buzz-acp starting: relay=wss://r.example pubkey={me} model=(agent default) agents=3"]
        self.assertEqual(interpret(newest_start_model(default_line, me, None))["status"], "default")
        self.assertEqual(interpret(newest_start_model([], me, None))["status"], "missing")
        self.assertEqual(resolve(fingerprint=self.session).status, "ask_user")

    def test_openbot_own_record_gives_exact_model_without_effort(self) -> None:
        record = {"provider": "claude", "model": "claude-opus-5-5", "reasoningEffort": "high",
                  "usageLimitReturn": None, "description": "never copied", "mcpServers": [{"name": "x"}]}
        result = interpret_openbot_agent(record)
        self.assertEqual(result, {"status": "ok", "model": "claude-opus-5-5", "effort": "high"})
        decision = resolve(
            fingerprint=self.session,
            lookup_model=result["model"],
            lookup_unavoidable=True,
            lookup_protected=True,
            lookup_current_session=True,
        )
        self.assertEqual((decision.model, decision.source), ("claude-opus-5-5", "protected current-session lookup"))

    def test_openbot_backup_missing_or_family_only_still_asks(self) -> None:
        backup = {"model": "claude-opus-5-5", "reasoningEffort": "high", "usageLimitReturn": {"model": "claude-opus-5-5"}}
        self.assertEqual(interpret_openbot_agent(backup)["status"], "backup")
        self.assertEqual(interpret_openbot_agent({"model": None})["status"], "missing")
        self.assertEqual(interpret_openbot_agent({"model": "claude"})["status"], "missing")
        self.assertEqual(interpret_openbot_agent({"model": "gpt-6-sol[high]"})["status"], "missing")
        self.assertEqual(interpret_openbot_agent("not a record")["status"], "missing")
        self.assertEqual(resolve(fingerprint=self.session).status, "ask_user")

    def test_history_is_append_only(self) -> None:
        history = ("historical row",)
        updated = append_only(history, "current row")
        self.assertEqual(history, ("historical row",))
        self.assertEqual(updated, ("historical row", "current row"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
