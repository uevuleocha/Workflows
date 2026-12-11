import codecs
from copy import deepcopy
import hashlib
import json
from pathlib import Path
import subprocess
import sys

base = Path(__file__).resolve().parent
helper = base.parent.parent / 'Skills/ecosystem-parameter-save/scripts/parameter_save.py'
root = base / 'Parameters'
root.mkdir()
(base / 'tmp').mkdir()

def write(path, item, bom=False):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(item, ensure_ascii=False, indent=1), encoding='utf-8-sig' if bom else 'utf-8')

def read(path):
    return json.loads(path.read_text(encoding='utf-8-sig'))

def command(*args, expected=0, message=None):
    args = [sys.executable, '-X', 'utf8', str(helper), *map(str, args)]
    p = subprocess.run(args, capture_output=True, encoding='utf-8')
    print(subprocess.list2cmdline(args), '->', p.returncode, p.stderr.strip(), flush=True)
    assert p.returncode == expected, (p.returncode, p.stderr)
    if message:
        assert message in p.stderr, p.stderr
    return json.loads(p.stdout) if p.returncode == 0 else None

params = {
    'IsCrypto': ('bool', 'true', True),
    'IsSynthetic': ('bool', 'false', False),
    'TS_AssetClassName': ('string', '"CRYPTO"', 'CRYPTO'),
    'TS_AssetClassSymbols': ('string', '"BTCUSD,ETHUSD"', 'BTCUSD,ETHUSD'),
    'DEBUGGING': ('bool', 'true', True),
    'Lookback': ('int', '5', 5),
    'Scale': ('double', '0.25', 0.25),
    'OutputDirectory': ('string', '@"C:\Fake Directory"', 'kept-for-propagate'),
    'StateFolderName': ('string', '"Commander"', 'Commander'),
    'Filter': ('Choice', 'Choice.Second', 8),
}
native = {name: value[-1] for name, value in params.items()}
source = base / 'Fixture.cs'
code = 'enum Choice { First = 7, Second }\n' + '\n'.join(
    f'[Parameter("{name}", DefaultValue = {default})]\npublic {kind} {name} {{ get; set; }}'
    for name, (kind, default, _) in params.items()
)
source.write_text(code, encoding='utf-8')
print('HELPER SHA256', hashlib.sha256(helper.read_bytes()).hexdigest())

def check(path, extension, expected, symbol=None, period=None):
    assert path.read_bytes().startswith(codecs.BOM_UTF8)
    doc = read(path)
    assert doc['Parameters'] == expected, path
    assert set(doc['Parameters']) == set(params)
    if extension == 'indiset':
        assert {'Chart', 'Symbol'}.isdisjoint(doc)
        assert all(type(value) is str for value in doc['Parameters'].values())
        assert all(type(doc[key]) is list for key in ('Lines', 'Bars', 'Levels'))
    else:
        assert doc['Chart']['Symbol'] == symbol and doc['Chart']['Period'] == period
        assert all(type(doc['Parameters'][key]) is type(value) for key, value in expected.items())
    return doc

for ext, scope in [('indiset', 'asset'), ('cbotset', 'class')]:
    tool = f'Fixture {ext}'
    model_name = f'{tool}/CRYPTO/BTCUSD.{ext}' if scope == 'asset' else f'{tool}/CRYPTO.{ext}'
    existing_name = f'{tool}/METALZ/GOLD.{ext}' if scope == 'asset' else f'{tool}/METALZ.{ext}'
    new_name = f'{tool}/SYNTHETICS/STEP 3000.{ext}' if scope == 'asset' else f'{tool}/SYNTHETICS.{ext}'
    model, existing, new = (root / name for name in (model_name, existing_name, new_name))
    indi = ext == 'indiset'
    def config(parameters):
        return {key: str(value) if indi else value for key, value in parameters.items()}
    template = {'Parameters': config(native), 'Metadata': {'fixture': 'café'}}
    if indi:
        template.update(Lines=[{'A': 1}], Bars=[{'B': 2}], Levels=[{'C': 3}])
    else:
        template['Chart'] = {'Symbol': 'BTCUSD', 'Period': 'h1'}
    legacy = deepcopy(template)
    legacy['Parameters'].update(config({'TS_AssetClassName': 'METALZ', 'TS_AssetClassSymbols': 'XAUUSD,XAGUSD', 'Obsolete': 9}))
    legacy['Parameters'].pop('Scale')
    if not indi:
        legacy['Chart'].update(Symbol='XAUUSD', Period='h4')
    write(model, template, True)
    write(existing, legacy, True)
    original, model_bytes = existing.read_bytes(), model.read_bytes()
    targets = [
        {'path': existing_name, 'class': 'METALZ', **({'symbol': 'XAUUSD'} if indi else {})},
        {'path': new_name, 'class': 'SYNTHETICS', 'symbol': 'Step Index 3000', 'asset_class_symbols': 'Step Index 3000,Boom 75 Index'},
    ]
    spec = dict(workspace=str(base), root=str(root), source=str(source), tool=tool, mode='propagate', scope=scope, model=model_name, targets=targets)
    manifest = base / f'{ext}-propagate.json'
    def preview(specification=spec):
        write(manifest, specification)
        return command(manifest)
    preview_result = preview()
    one, two = preview_result['targets']
    assert one['action'] == 'update' and two['action'] == 'create'
    assert 'Parameters.Obsolete' in one['from_original']['removed']
    assert 'Parameters.Scale' in one['from_original']['added']
    assert existing.read_bytes() == original and not new.exists()
    old_id = preview_result['preview_id']
    # Exercise stale destination, model and source fingerprints separately.
    for path, before in [(existing, original), (model, model_bytes), (source, source.read_bytes())]:
        path.write_bytes(before + b'\n')
        command(manifest, '--apply', old_id, expected=1, message='preview changed')
        path.write_bytes(before)
    # Three input-validation refusals for each scope.
    bad = deepcopy(spec)
    bad['targets'][1].pop('asset_class_symbols')
    write(manifest, bad)
    command(manifest, expected=1, message='confirm asset_class_symbols')
    bad = deepcopy(spec)
    bad['targets'][0]['overrides'] = {'TS_AssetClassSymbols': 'foreign'}
    write(manifest, bad)
    command(manifest, expected=1, message='override conflicts with asset context')
    bad = deepcopy(spec)
    bad['targets'][0]['is_crypto'] = True
    write(manifest, bad)
    command(manifest, expected=1, message='invalid or missing is_crypto')
    foreign = deepcopy(legacy)
    foreign['Parameters']['TS_AssetClassName'] = 'CRYPTO'
    write(existing, foreign, True)
    write(manifest, spec)
    command(manifest, expected=1, message='confirm asset_class_symbols')
    existing.write_bytes(original)
    malformed = deepcopy(template)
    malformed['Parameters'].pop('Scale')
    write(model, malformed, True)
    command(manifest, expected=1, message='missing keys')
    write(model, template)
    command(manifest, expected=1, message='model is missing UTF-8 BOM')
    model.write_bytes(model_bytes)
    new_id = preview()['preview_id']
    assert old_id == new_id
    outcome = command(manifest, '--apply', new_id)
    receipt = Path(outcome['receipt'])
    assert outcome['verified'] is True
    assert (receipt.parent / 'originals' / existing_name).read_bytes() == original
    for target in outcome['targets']:
        assert hashlib.sha256((root / target['path']).read_bytes()).hexdigest() == target['output_sha256']
    for path, class_name, flags, symbols, chart_symbol, period in [
        (existing, 'METALZ', (False, False), 'XAUUSD,XAGUSD', 'XAUUSD', 'h4'),
        (new, 'SYNTHETICS', (True, True), 'Step Index 3000,Boom 75 Index', 'Step Index 3000', 'h1'),
    ]:
        expected = dict(native, IsCrypto=flags[0], IsSynthetic=flags[1], DEBUGGING=False, TS_AssetClassName=class_name, TS_AssetClassSymbols=symbols)
        doc = check(path, ext, config(expected), chart_symbol, period)
        assert doc['Metadata'] == template['Metadata']
        if indi:
            assert all(doc[key] == template[key] for key in ('Lines', 'Bars', 'Levels'))
    next_plan = preview()
    assert all(t['action'] == 'unchanged' for t in next_plan['targets'])
    assert command(manifest, '--apply', next_plan['preview_id'])['receipt'] is None
    recent = new.read_bytes()
    new.write_bytes(recent + b'\n')
    command('--restore', receipt, expected=1, message='destination has newer edits')
    assert existing.read_bytes() != original and new.exists()
    new.write_bytes(recent)
    assert len(command('--restore', receipt)['restored']) == 2
    assert existing.read_bytes() == original and not new.exists() and model.read_bytes() == model_bytes
    assert command('--restore', receipt)['restored'] == []
    boot_name = f'{tool}/INDICES/NAS.{ext}' if indi else f'{tool}/INDICES.{ext}'
    boot = dict(spec, mode='bootstrap', targets=[{'path': boot_name, 'class': 'INDICES', 'asset_class_symbols': 'US Tech 100', 'period': 'm15'}])
    boot.pop('model')
    boot_manifest = base / f'{ext}-bootstrap.json'
    write(boot_manifest, boot)
    result = command(boot_manifest, '--apply', command(boot_manifest)['preview_id'])
    expected = dict(native, IsCrypto=False, IsSynthetic=False, DEBUGGING=False, TS_AssetClassName='INDICES', TS_AssetClassSymbols='US Tech 100', OutputDirectory='')
    doc = check(root / boot_name, ext, config(expected), 'US Tech 100', 'm15')
    if indi:
        assert all(doc[k] == [] for k in ('Lines', 'Bars', 'Levels'))
    command('--restore', result['receipt'])
    assert not (root / boot_name).exists()
    print(f'PASS: {ext}, {scope}, propagation and bootstrap, byte-level backup/readback/restore')
print('ALL FIXTURE ASSERTIONS PASSED')
