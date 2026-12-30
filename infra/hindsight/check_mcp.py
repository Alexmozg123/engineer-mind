#!/usr/bin/env python3
"""
EN: Opens a fresh MCP session and verifies recall of the synthetic fact.
    Stores tool metadata and results in the ignored .runtime/ directory.

RU: Открывает новую MCP-сессию и проверяет поиск синтетического факта.
    Сохраняет описание инструментов и результаты в исключённом каталоге .runtime/.
"""
import json
from pathlib import Path
import urllib.request

url = 'http://127.0.0.1:8888/mcp/engineer-mind/'
headers = {'Content-Type': 'application/json', 'Accept': 'application/json, text/event-stream'}
def rpc(method, params=None, request_id=None):
    body = {'jsonrpc': '2.0', 'method': method}
    if params is not None: body['params'] = params
    if request_id is not None: body['id'] = request_id
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers)
    with urllib.request.urlopen(req, timeout=300) as res:
        if res.headers.get('Mcp-Session-Id'):
            headers['Mcp-Session-Id'] = res.headers['Mcp-Session-Id']
        raw = res.read().decode()
    if not raw: return None
    if raw.lstrip().startswith('{'): return json.loads(raw)
    return json.loads(next(line[5:].strip() for line in raw.splitlines() if line.startswith('data:')))

print('initialize', rpc('initialize', {'protocolVersion': '2025-03-26', 'capabilities': {}, 'clientInfo': {'name': 'engineer-mind-phase0-check', 'version': '1'}}, 1))
rpc('notifications/initialized')
listing = rpc('tools/list', {}, 2)
tools = listing['result']['tools']
print(json.dumps(tools, ensure_ascii=False))
Path('.runtime').mkdir(exist_ok=True)
Path('.runtime/mcp-tools.json').write_text(json.dumps(tools, ensure_ascii=False, indent=2))
recall = next(t for t in tools if 'recall' in t['name'])
args = {'query': 'Where does test robot Aurora-742 store its toolbox?'}
if 'budget' in recall['inputSchema'].get('properties', {}): args['budget'] = 'low'
result = rpc('tools/call', {'name': recall['name'], 'arguments': args}, 3)
print(json.dumps(result, ensure_ascii=False))
assert not result.get('error'), result
assert not result['result'].get('isError'), result
assert 'cobalt' in json.dumps(result['result']).lower(), 'MCP recall did not find the canary'
Path('.runtime/mcp-recall.json').write_text(json.dumps(result, ensure_ascii=False, indent=2))
print('MCP recall PASS')
