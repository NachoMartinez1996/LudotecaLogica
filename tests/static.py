from pathlib import Path
from urllib.parse import urlsplit
import json, re, subprocess
root=Path(__file__).resolve().parent.parent
manifest=json.loads((root/'manifest.webmanifest').read_text())
assert manifest['scope']==manifest['start_url']=='./'
assert manifest['display']=='standalone'
for icon in manifest['icons']:
    assert (root/icon['src']).is_file(), icon
html=(root/'index.html').read_text()
sw=(root/'sw.js').read_text()
app=(root/'app.js').read_text()
assets=re.search(r'const ASSETS=(\[.*?\]);',sw).group(1)
for path in re.findall(r"'([^']+)'",assets):
    assert (root/urlsplit(path).path).is_file(), path
    assert 'http' not in path
ids=re.findall(r'\bid="([^"]+)"',html)
assert len(ids)==len(set(ids))
for target in re.findall(r"\$\('([^']+)'\)",app): assert target in ids, target
assert "event.data?.type==='SKIP_WAITING'" in sw
assert 'k.startsWith(PREFIX)' in sw
assert 'req.url.startsWith(BASE)' in sw
release=json.loads(re.search(r'\{"type":"PWA_RELEASE_NOTES"[^}]+\}',sw).group())
assert 'Versión '+release['version'] in html and "PREFIX+'"+release['version']+"'" in sw
for name in ['app.js','games.js','sw.js']:
    subprocess.run(['node','--input-type=module','--check'],input=(root/name).read_bytes(),check=True)
print('OK manifest, recursos de caché, identificadores, ámbito, actualización y sintaxis JS')
