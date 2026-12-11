import datetime
import hashlib
import os
from pathlib import Path
import subprocess
import sys

prompt = Path('Archive/Live/Prompts/Skills/51.) Ecosystem Parameter Save Skill_pending.md')
tmp = Path('tmp/ecosystem-parameter-save-uristic-test')
aligner = Path('Skills/markdown-table-aligner/scripts/align_markdown_tables.py')
original = prompt.read_bytes()
assert hashlib.sha256(original).hexdigest().upper() == '8D72A5DDAE80A33155A905CF7556501384114A634EBD825291C04BEC2FA2708C'
text = original.decode('utf-8')
nl = '\r\n' if '\r\n' in text else '\n'
assert text.count('## Agent Change Log')==1 and '### Feedback 5' not in text
feedback = '''### Feedback 5 — 2026-12-06 — Uristic Agent (copycat for Uche) — Independent tests and Run L rehearsal

**Verdict:** PASS for independent fixture and isolated Run L rehearsal. Live approval requested in Work event e88a21e6c83d2ad126d346a2aa70bb5940bb1ec77600d36141a19a5e1389741f is pending. Live apply and Desktop load remain open.

**Tested helper:** SHA-256 4F4D2308D7D2141332C1757D06B36D520AA1C4D2560B0DF4A388396E910D3FCE, matching Feedback 4. Ran these commands from the Workflows root.

~~~text
python -X utf8 "C:/Users/Admin/.codex/skills/.system/skill-creator/scripts/quick_validate.py" "Skills/ecosystem-parameter-save"
python -X utf8 "Skills/markdown-table-aligner/scripts/align_markdown_tables.py" check "Skills/ecosystem-parameter-save/SKILL.md"
python -X utf8 "tmp/ecosystem-parameter-save-uristic-test/1.) Independent Fixture.py"
python -X utf8 "tmp/ecosystem-parameter-save-uristic-test/2.) Run L Rehearsal.py"
python -X utf8 "tmp/ecosystem-parameter-save-uristic-test/2b.) Run L Rehearsal Retry.py"
~~~

- Folder validator exited 0, stdout “Skill is valid!”, stderr empty. Skill alignment exited 0. The fixture exited 0 with both formats and modes passing. Its own Python source emitted a SyntaxWarning for an escape in a fake path. Positive preview, apply, repeat apply and restore subprocesses exited 0. Intended refusals exited 1 for source/model/destination drift, missing model keys or BOM, missing or foreign-class lists, generic list overrides, conflicting flags and recovery over a newer edit. Independently checked both formats, exact parameter keys and types, BOM, indicator arrays and metadata, chart periods, class flags and lists, backup bytes, receipt hashes and restore.
- Live read-only previews exited 0 for `1.) Uzzy QT Manifest.json` (6), `2.) Uzzy M1 Manifest.json` (5), `3.) Uzzy TRUTH Manifest.json` (4), `4.) Uzzy BIAS Manifest.json` (6), and `5.) Uzzy QT Expanded Candidate.json` (15), under `tmp/ecosystem-parameter-save-run-l-preview`. The command for each was `python -X utf8 Skills/ecosystem-parameter-save/scripts/parameter_save.py "<manifest>"`. First rehearsal exited 1 because my independent source checker counted a commented-out declaration (`HaltStartup`). Restored that scratch apply, excluded comments in the checker and reran all four tools with exit 0.
- The successful rehearsal verified all 30 exact candidate hashes (17 updates, 13 creations) against the live previews and restored all candidates. The 17 originals matched their fixture backups byte for byte. Verified BOM, schema, and 104 QT, 65 BIAS, 70 M1 or 49 TRUTH keys against active source declarations. Live model and destination fingerprints matched at the end of each run. The full commands and exits, per-file diffs and hashes, and all four backup receipt paths are in `2c.) Run L Rehearsal Retry Commands.txt` and `3.) Run L Rehearsal Evidence.json` under `tmp/ecosystem-parameter-save-uristic-test`.
- QT uses the source-matched BTCUSD model (5 / 4, Nano, 90Min, H6, Daily). Legacy STEP 500 had 28 keys and lacked `Bars`. The XAUUSD candidate changes `IsCrypto` to `"False"` and inherits the model's `EnableStaggeredStartup`. ETHUSD and XRPUSD inherit `QuarterLinesColor` only. **The existing QT-folder index files `ES.indiset`, `NAS.indiset` and `US 30.indiset` are byte-for-byte identical to the respective files in `Magic keys/INDICES`.** Proposed separate QT files are `Uzzy QT/INDICES/US SP 500.indiset`, `Uzzy QT/INDICES/US Tech 100.indiset` and `Uzzy QT/INDICES/Wall Street 30.indiset`. The alternate `4.) QT Separate Index Filenames Candidate.json` previewed with exit 0. All three paths were absent and the proposed output hashes match the original candidates. Alternate preview ID `6e90ef555f353c15d93d9daf43d2e2a6ed8a5501b87cc4add8e5f0a401c67dc0`.
- BIAS previewed six new saves from STEP 500 with NT/SB. M1 preserves `EnablePotentLiquidityPoolDebug = true` on all five candidates and in the model pending Uzzy's flag choice. TRUTH preserves the entire destination chart, both symbol lists and both schedule engine switches on all four targets, with 5 / 4 and no `FamilyOriented` or Compound QS keys. Its SYNTHETICS model already has the four expansion symbols. Trader Uzzy live bootstrap is optional and unconfirmed.
- `tmp/ecosystem-parameter-save-uristic-test/5.) Where to Go and What to Load - Draft.md` groups the proposed saves and existing models by Default, SYNTHETICS, METALZ, INDICES and CRYPTO. The owner's Run L instruction was Ecosystem Work event b10c51f4ea2898411c93cfce8bbe5919962a63f58d21fd2c1e5749f7b36b1774. Re-preview the approved scope, apply its matching IDs in a one-editor window, and verify live backup receipts and output hashes before issuing the final guide.

'''
head, marker, log = text.partition('## Agent Change Log')
stamp = datetime.datetime.now().strftime('%Y-%m-%d-%H:%M:%S')
record = f'| {stamp} | Uristic Agent (copycat for Uche) | gpt-6.2-sol | Updated | Run L rehearsal |'
draft = tmp / '6f.) Feedback 5 Staged Retry.md'
aligned = tmp / '6g.) Feedback 5 Aligned Retry.md'
recheck = tmp / '6h.) Feedback 5 Idempotence Retry.md'
base = head + feedback.replace('\n',nl) + marker + log
draft.write_bytes((base.rstrip('\r\n') + nl + nl + '| Date and Time | Agent | Model | Action | Scope |' + nl + '| --- | --- | --- | --- | --- |' + nl + record + nl).encode('utf-8'))
def align(*args):
    p = subprocess.run([sys.executable,'-X','utf8',str(aligner),*map(str,args)],capture_output=True,encoding='utf-8')
    print(args[0], p.returncode, p.stdout, p.stderr)
    p.check_returncode()
align('format', draft, '--output', aligned)
align('check', aligned)
align('format', aligned, '--output', recheck)
planned = aligned.read_bytes()
assert planned == recheck.read_bytes()
a, b = draft.read_text(encoding='utf-8').splitlines(), aligned.read_text(encoding='utf-8').splitlines()
assert len(a)==len(b)
for old,new in zip(a,b):
    if old != new:
        assert old.startswith('|') and new.startswith('|')
        assert [v.strip().strip('-') or '' for v in old.split('|')] == [v.strip().strip('-') or '' for v in new.split('|')]
assert planned.split(b'### Feedback 5')[0] == original.split(b'## Agent Change Log')[0]
assert prompt.read_bytes() == original
staged_for_replace = tmp / '6c.) Feedback 5 Write Copy.md'
with staged_for_replace.open('xb') as f:
    f.write(planned)
    f.flush()
    os.fsync(f.fileno())
assert prompt.read_bytes() == original
os.replace(staged_for_replace,prompt)
assert prompt.read_bytes() == planned
align('check',prompt)
print('Verified Feedback 5 and appended row', stamp, 'SHA-256',hashlib.sha256(planned).hexdigest())
