"""Minimal newline-delimited JSON-RPC MCP server; no MCP SDK."""
import json, os, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.config import config
from app.db import Database
from app.services import Services, Problem, require
from app.model import draft
LECTURES = json.loads(Path(__file__).with_name('lectures.json').read_text())

def tool(name, description, properties=None, required=None):
    return {'name': name, 'description': description, 'inputSchema': {'type': 'object', 'properties': properties or {}, 'required': required or [], 'additionalProperties': False}}
TOOLS = [tool('find_lecture', 'Return the title and topics of one course lecture by number.', {'number': {'type': 'integer'}}, ['number']), tool('list_lectures', 'List every lecture number and title for the course.'), tool('upcoming_events', 'List future events and available places as the signed-in user.'), tool('my_registrations', 'List the current user’s registrations, never another user’s.'), tool('register', 'Register the current user for an event if places are available.', {'event_id': {'type': 'string'}}, ['event_id']), tool('cancel_registration', 'Cancel a registration owned by the current signed-in user.', {'registration_id': {'type': 'string'}}, ['registration_id']), tool('draft_event', 'Draft title, summary and tags for an organizer without saving.', {'description': {'type': 'string'}}, ['description'])]

class MCP:

    def __init__(self, service=None, token='', model_client=None):
        self.service, self.token, self.model_client = (service, token, model_client)

    def call(self, name, args):
        if name == 'find_lecture':
            row = next((r for r in LECTURES if r['number'] == args['number']), None)
            if not row:
                raise Problem(404, f'There is no such lecture. Available numbers: 1 to {len(LECTURES)}.')
            return f"Lecture {row['number']}: {row['title']}. Topics: {row['topics'] if isinstance(row['topics'], str) else ', '.join(row['topics'])}"
        if name == 'list_lectures':
            return [{'number': r['number'], 'title': r['title']} for r in LECTURES]
        if self.service is None:
            raise Problem(401, 'Project database is not configured.')
        s = self.service
        user = require(s.session(self.token))
        if name == 'upcoming_events':
            return s.events(user)
        if name == 'my_registrations':
            return s.registrations(user)
        if name == 'register':
            return s.register(user, args['event_id'])
        if name == 'cancel_registration':
            s.cancel(user, args['registration_id'])
            return {'cancelled': True}
        if self.model_client:
            return draft(user, args['description'], self.model_client)
        return draft(user, args['description'])

    def handle(self, msg):
        ident = msg.get('id') if isinstance(msg, dict) else None

        def error(code, message):
            return {'jsonrpc': '2.0', 'id': ident, 'error': {'code': code, 'message': message}}

        def ok(result):
            return {'jsonrpc': '2.0', 'id': ident, 'result': result}
        if not isinstance(msg, dict) or msg.get('jsonrpc') != '2.0' or (not isinstance(msg.get('method'), str)):
            return error(-32600, 'Invalid request')
        if 'id' not in msg:
            return None
        method = msg['method']
        params = msg.get('params', {})
        if not isinstance(params, dict):
            return error(-32602, 'Invalid parameters')
        if method == 'initialize':
            version = params.get('protocolVersion', '2025-03-26')
            supported = ['2024-11-05', '2025-03-26', '2025-06-18', '2025-11-25']
            return ok({'protocolVersion': version if version in supported else supported[-1], 'capabilities': {'tools': {}}, 'serverInfo': {'name': 'clubevents', 'version': '1.0.0'}})
        if method == 'ping':
            return ok({})
        if method == 'tools/list':
            return ok({'tools': TOOLS})
        if method != 'tools/call':
            return error(-32601, 'Unknown method')
        name = params.get('name')
        args = params.get('arguments', {})
        definition = next((t for t in TOOLS if t['name'] == name), None)
        if not definition:
            return error(-32602, 'Unknown tool')
        schema = definition['inputSchema']
        props = schema['properties']
        if not isinstance(args, dict) or set(args) != set(schema['required']) or any((type(v) is not {'integer': int, 'string': str}[props[k]['type']] for k, v in args.items())):
            return error(-32602, 'Invalid tool arguments')
        try:
            data = self.call(name, args)
            result = data if isinstance(data, str) else json.dumps(data, ensure_ascii=False)
            failed = False
        except Problem as ex:
            result = ex.message
            failed = True
        except Exception:
            result = 'Project temporarily unavailable.'
            failed = True
        return ok({'content': [{'type': 'text', 'text': result}], 'isError': failed})

def main():
    settings = config()
    db = Database(settings['db'])
    db.migrate()
    server = MCP(Services(db), os.getenv('MCP_SESSION_TOKEN', ''))
    for line in sys.stdin:
        try:
            msg = json.loads(line)
        except ValueError:
            reply = {'jsonrpc': '2.0', 'id': None, 'error': {'code': -32700, 'message': 'Parse error'}}
        else:
            reply = server.handle(msg)
        if reply is not None:
            print(json.dumps(reply, ensure_ascii=False), flush=True)
if __name__ == '__main__':
    main()
