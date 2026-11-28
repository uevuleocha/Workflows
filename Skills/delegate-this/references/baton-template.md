# Baton Template

Use these seven fields. Replace placeholders; retain inapplicable fields with reasons. Outside Buzz use the host transport and a transcript/artifact anchor, without inventing a mention or delivery.

```text
@<recipient> -- handing off (delegate-this: <mode>, <stage>/<selected stages>).
Task: <objective, selected route, owner, dispatcher, final reporter>
Cold start: read from <topic-start event + timestamp / transcript or artifact anchor> before acting; fetch missing history
Resources: <workspace, contract, artifact/feedback destination, owned files; acquire/release write ownership>
Expected state: <HEAD/hashes or n/a; evidence; failed correction loops: 0/3>
Done when: <criteria, required review/test checks, explicit stage omissions>
Hard limits: <scope, approvals, sync/publication limits, one editor per file>
Next baton: <PASS recipient and transport>; correction -> <builder>; third failed correction -> <owner>; blockers -> <owner>
```

On completion append artifact feedback and a change-log row when applicable, then publish Stage, Result, Evidence, Failed correction loops and Next baton. In Buzz use `buzz messages send` with the current channel/reply destination and notifying identities; verify acceptance. Harness final text alone is not delivery. Do not replace the cold-start anchor with the current reply ID.
