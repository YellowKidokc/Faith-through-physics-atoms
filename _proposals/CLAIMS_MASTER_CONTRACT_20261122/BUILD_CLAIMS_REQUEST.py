"""Prepare one inspectable CLS request locally. Never sends an API request."""
from pathlib import Path
import argparse, hashlib, json

HERE = Path(__file__).resolve().parent

def prepare(source: Path, output: Path, max_chars: int = 60000):
    raw = source.read_bytes()
    text = raw.decode('utf-8-sig')
    if len(text) > max_chars:
        raise ValueError('Source exceeds bounded request limit; split with an explicit coverage manifest. Nothing was truncated.')
    prompt = HERE / '07_SINGLE_CLAIMS_API_PROMPT.md'
    schema = HERE / '06_SINGLE_CALL_OUTPUT.schema.json'
    profiles = HERE / '04_PROFILE_CATALOG.json'
    manifest = {
        'status': 'PREPARED_NOT_SENT',
        'source_id': 'source-001',
        'source_path': str(source.resolve()),
        'source_sha256': hashlib.sha256(raw).hexdigest(),
        'source_characters': len(text),
        'text_encoding': 'utf-8-sig',
        'offset_unit': 'Unicode code points in decoded text',
        'contract_sha256': {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in (prompt, schema, profiles)},
        'model': 'SELECT_IN_EXISTING_RUNNER',
        'provider_calls': 0,
        'credential_access': False,
    }
    packet = {
        'sources': [{'source_id': 'source-001', 'text': text, 'available_range': {'start': 0, 'end': len(text)}}],
        'existing_definitions': [],
        'existing_link_targets': [],
        'existing_identities': [],
        'profile_catalog': json.loads(profiles.read_text(encoding='utf-8')),
        'output_schema': json.loads(schema.read_text(encoding='utf-8')),
        'input_manifest': manifest,
    }
    request = {
        'messages': [
            {'role': 'system', 'content': prompt.read_text(encoding='utf-8')},
            {'role': 'user', 'content': json.dumps(packet, ensure_ascii=False)},
        ],
        'response_contract': '06_SINGLE_CALL_OUTPUT.schema.json',
        'routing': 'Use existing provider runner; do not send this wrapper as a provider-specific request unchanged.',
    }
    output.mkdir(parents=True, exist_ok=False)
    (output / 'INPUT_MANIFEST.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    (output / 'PREPARED_REQUEST.json').write_text(json.dumps(request, indent=2, ensure_ascii=False), encoding='utf-8')
    return manifest

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--max-chars', type=int, default=60000)
    args = parser.parse_args()
    print(json.dumps(prepare(args.source, args.output, args.max_chars), indent=2))
