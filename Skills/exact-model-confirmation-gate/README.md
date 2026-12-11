# Exact Model Confirmation Gate

Resolves the exact current model once before a first-party durable-artifact write, reuses it during an unchanged session, and safely re-resolves it when the model context changes. Durable-artifact skills call this gate; it does not write their artifacts or provenance itself.

On Buzz-managed agents, `scripts/buzz_log_model.py` reads the model from the agent's own runtime log after a session restart, so the gate does not need to ask the user again.

Inside OpenBot, the gate reads the agent's own record with `openbot.read_agent` (no agent ID) and keeps only its model. It still asks the user when the agent is on a backup model or the record names no exact model.

## Related skills

- `tread-lightly` is required only for the rare field-minimized sensitive lookup branch.
- `global-skills-creator` and `global-skills-creator-auto` enforce adoption by future model-writing skills.
