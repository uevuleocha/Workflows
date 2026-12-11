import codecs
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys

base = Path(__file__).resolve().parent
ws = base.parent.parent
source_manifests = ws / 'tmp/ecosystem-parameter-save-run-l-preview'
helper = ws / 'Skills/ecosystem-parameter-save/scripts/parameter_save.py'
live_names = ['5.) Uzzy QT Expanded Candidate.json', '4.) Uzzy BIAS Manifest.json', '2.) Uzzy M1 Manifest.json', '3.) Uzzy TRUTH Manifest.json']
root = base / 'Rehearsal Parameters v2'
root.mkdir()
summary = []

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def sha(raw):
    return hashlib.sha256(raw).hexdigest() if raw is not None else None

def get_bytes(path):
    return path.read_bytes() if path.exists() else None

def run(*args):
    cmd = [sys.executable, '-X', 'utf8', str(helper), *map(str, args)]
    p = subprocess.run(cmd, capture_output=True, encoding='utf-8')
    print(subprocess.list2cmdline(cmd), '->', p.returncode, p.stderr.strip(), flush=True)
    p.check_returncode()
    return json.loads(p.stdout)

for item in live_names:
    manifest_path = source_manifests / item
    spec = read(manifest_path)
    live_root = Path(spec['root'])
    live = run(manifest_path)
    original = {str(Path(t['path'])):get_bytes(live_root / t['path']) for t in spec['targets']}
    model_name = spec['model']
    model_bytes = (live_root / model_name).read_bytes()
    for key, content in {model_name:model_bytes, **original}.items():
        if content is not None:
            local = root / key
            local.parent.mkdir(parents=True, exist_ok=True)
            local.write_bytes(content)
    source = Path(spec['source'])
    mirrored_source = source
    spec.update(workspace=str(base), root=str(root))
    local_manifest = base / ('Rehearsal ' + item)
    local_manifest.write_text(json.dumps(spec, indent=2) + '\n', encoding='utf-8')
    preview = run(local_manifest)
    assert live['targets'] == preview['targets']
    assert live['source_sha256'] == preview['source_sha256'] == sha(mirrored_source.read_bytes())
    assert live['model_sha256'] == preview['model_sha256'] == sha(model_bytes)
    result = run(local_manifest, '--apply', preview['preview_id'])
    receipt = Path(result['receipt'])
    assert result['verified'] is True
    receipt_data = read(receipt)
    source_text = mirrored_source.read_text(encoding='utf-8-sig')
    cs_tokens = r'@"(?:[^"]|"")*"|"(?:\\.|[^"\\])*"|(?://[^\n]*|/\*[\s\S]*?\*/)'
    code_only = re.sub(cs_tokens, lambda match: '' if match[0].startswith('/') else match[0], source_text)
    independent_keyset = set(re.findall(
        r'\[\s*Parameter(?:Attribute)?\s*\([\s\S]*?\)\s*\]\s*public\s+[\w.]+\s+(\w+)\s*\{\s*get\s*;\s*set\s*;\s*\}',
        code_only))
    model = json.loads(model_bytes.decode('utf-8-sig'))
    output_entries = []
    for row in result['targets']:
        name, action = row['path'], row['action']
        candidate = root / name
        raw = candidate.read_bytes()
        assert raw.startswith(codecs.BOM_UTF8)
        assert sha(raw) == row['output_sha256']
        assert sha(original[name]) == row['original_sha256']
        cfg = read(candidate)
        params = cfg['Parameters']
        assert set(params) == independent_keyset == set(model['Parameters']), (name, set(params)-independent_keyset, independent_keyset-set(params))
        native = candidate.suffix == '.cbotset'
        assert all(type(params[k]) is type(model['Parameters'][k]) for k in params)
        assert not any(k.casefold() == 'debugging' and v in (True, 'True') for k,v in params.items())
        if native:
            assert cfg['Chart']['Symbol'] == row['symbol']
            assert cfg['Chart']['Period'] == row['period']
        else:
            assert all(type(params[k]) is str for k in params)
            assert 'Chart' not in cfg and 'Symbol' not in cfg
            assert all(type(cfg[k]) is list and cfg[k] == model[k] for k in ('Lines','Bars','Levels'))
        expected_crypto = {'CRYPTO':True,'SYNTHETICS':True,'INDICES':False,'METALZ':False}.get(row['class'])
        if expected_crypto is not None and 'IsCrypto' in params:
            assert params['IsCrypto'] == (expected_crypto if native else str(expected_crypto))
        if original[name] is not None and action == 'update':
            backup = receipt.parent / 'originals' / name
            assert backup.read_bytes() == original[name]
        prior = json.loads(original[name].decode('utf-8-sig')) if original[name] else None
        if spec['tool'] == 'Uzzy TRUTH':
            assert params['Tier6MaxHistoricalLoops'] == 5 and params['Tier1MaxHistoricalLoops'] == 4
            assert 'FamilyOriented' not in params and not any('Compound' in k for k in params)
            assert prior['Chart'] == cfg['Chart']
            for k in ('CryptoSymbols','ForexSymbols','Enable_24_5_QS_Engine','Enable_24_7_QS_Engine'):
                assert params[k] == prior['Parameters'][k], name
        if spec['tool'] == 'Uzzy BIAS':
            assert (params['BiasDefault'],params['ExecuteDefault']) == ('NT','SB')
        if spec['tool'] == 'Uzzy M1':
            key = 'EnablePotentLiquidityPoolDebug'
            assert params[key] is prior['Parameters'][key] is True
        output_entries.append({**row, 'backed_up': action == 'update', 'readback_verified':True})
    assert (root / model_name).read_bytes() == model_bytes
    receipt_count = len(receipt_data['targets'])
    assert len(run('--restore', receipt)['restored']) == receipt_count
    assert all(get_bytes(root / name) == content for name,content in original.items())
    assert all(get_bytes(live_root / name) == content for name,content in original.items())
    assert (live_root / model_name).read_bytes() == model_bytes
    summary.append(dict(tool=spec['tool'], model=model_name, live_manifest=str(manifest_path), preview_id=live['preview_id'], test_receipt=str(receipt), targets=output_entries))
    print('PASS', spec['tool'], len(output_entries), 'live candidate hashes match rehearsal, independent readback complete, restore verified')
assert sum(len(entry['targets']) for entry in summary) == 30
(base / '3.) Run L Rehearsal Evidence.json').write_text(json.dumps(summary, indent=2) + '\n', encoding='utf-8')
print('ALL 30 REHEARSED')
