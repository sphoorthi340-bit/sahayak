"""Disposable public host for the existing FastAPI app; one real app/DB per guest.

Only fictional scenario generation and read endpoints are exposed. No serial,
model, arbitrary report, chat or device-control endpoint can be reached.
"""
import asyncio
import importlib.util
import os
from pathlib import Path
import secrets
import shutil
import sys
import tempfile
import time
from collections import Counter
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, Response

TTL = min(3600, max(1, int(os.getenv('SAHAYAK_DEMO_TTL', '3600'))))
MAX_GUESTS = 30
ROOT = Path(tempfile.mkdtemp(prefix='sahayak-public-'))
GUESTS = {}
RATE = {}
COOKIE = 'sahayak_guest'
HTTPS = os.getenv('SAHAYAK_DEMO_HTTPS') == '1'


def retire(token):
    guest = GUESTS.pop(token, None)
    if guest:
        for queue in list(guest['module'].sse_clients):
            queue.put_nowait(None)
        task = guest['module']._demo_task
        if task and not task.done():
            task.cancel()
        sys.modules.pop(guest['module'].__name__, None)
        shutil.rmtree(guest['directory'], ignore_errors=True)


def cleanup():
    for token, guest in list(GUESTS.items()):
        if guest['expires'] <= time.time():
            retire(token)
    for ip, (started, _) in list(RATE.items()):
        if time.time() - started > 3600:
            RATE.pop(ip, None)


def create_guest():
    token = secrets.token_urlsafe(32)
    name = '_sahayak_guest_' + secrets.token_hex(12)
    spec = importlib.util.spec_from_file_location(name, Path(__file__).with_name('main.py'))
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    directory = ROOT / token
    directory.mkdir()
    module.DB_PATH = str(directory / 'sample.sqlite')
    module.SERIAL_PORT = ''
    module.DEMO_EXPIRES_AT = time.time() + TTL
    module.init_db()
    GUESTS[token] = dict(module=module, directory=directory,
                         expires=module.DEMO_EXPIRES_AT, runs=0, streams=0, generation=secrets.token_hex(8))
    return token


@asynccontextmanager
async def lifespan(app):
    async def sweeper():
        while True:
            await asyncio.sleep(30)
            cleanup()
    task = asyncio.create_task(sweeper())
    yield
    task.cancel()
    for token in list(GUESTS):
        retire(token)
    shutil.rmtree(ROOT, ignore_errors=True)


app = FastAPI(title='Sahayak fictional incident demonstration', lifespan=lifespan)


class ExistingAppResponse(Response):
    def __init__(self, application, guest):
        super().__init__()
        self.application = application
        self.guest = guest

    async def __call__(self, scope, receive, send):
        stream = scope['path'] == '/stream/alerts'
        if stream:
            if self.guest['streams'] >= 3:
                await JSONResponse({'error': 'Close another demo tab before opening a stream.'}, 429)(scope, receive, send)
                return
            self.guest['streams'] += 1
        try:
            await self.application(scope, receive, send)
        finally:
            if stream:
                self.guest['streams'] -= 1


@app.middleware('http')
async def guest_session(request: Request, call_next):
    cleanup()
    if request.url.path == '/health':
        return JSONResponse({'status': 'ok', 'mode': 'hosted-fictional-demo'})
    if request.method not in {'GET', 'POST'}:
        return JSONResponse({'error': 'Method unavailable in sample mode.'}, 405)
    if request.method == 'POST':
        origin = request.headers.get('origin')
        expected = ('https' if HTTPS else request.url.scheme) + '://' + request.headers.get('host', '')
        if origin and origin != expected:
            return JSONResponse({'error': 'Cross-origin action rejected.'}, 403)
        if request.url.path not in {'/demo', '/demo/reset'}:
            return JSONResponse({'error': 'Only fictional demo actions are enabled.'}, 403)
    token = request.cookies.get(COOKIE)
    fresh = token not in GUESTS or request.url.path == '/demo/reset'
    if fresh:
        ip = request.client.host if request.client else 'unknown'
        started, count = RATE.get(ip, (time.time(), 0))
        if count >= 20 or len(RATE) >= 10000:
            return JSONResponse({'error': 'Guest creation limit reached; retry later.'}, 429)
        RATE[ip] = (started, count + 1)
        if token in GUESTS:
            retire(token)
        if len(GUESTS) >= MAX_GUESTS:
            return JSONResponse({'error': 'Guest capacity reached; retry after expiry.'}, 503)
        token = create_guest()
    request.state.guest = GUESTS[token]
    response = await call_next(request)
    if fresh:
        response.set_cookie(COOKIE, token, max_age=TTL, httponly=True, secure=HTTPS, samesite='lax')
    return response


@app.api_route('/{path:path}', methods=['GET', 'POST'])
async def dispatch(path: str, request: Request):
    guest = request.state.guest
    module = guest['module']
    if path == 'alerts':
        return {'alerts': module.get_recent_alerts(), 'generation': guest['generation']}
    if path == 'demo/reset':
        return {'status': 'reset'}
    if path == 'demo':
        if guest['runs'] >= 10:
            return JSONResponse({'error': 'Scenario limit reached. Reset the guest drill.'}, 429)
        if module._demo_task and not module._demo_task.done():
            return {'status': 'already running'}
        guest['runs'] += 1
        return await module.trigger_demo()
    if path.startswith('instructions/'):
        return {'response': '[Hosted fictional drill] 1. Inspect each simulated report and its source.\n2. Switch roles to review the same guest feed.\n3. Reset the drill when finished. No emergency messages are sent.', 'source': 'fixed-demo-instructions'}
    if path == 'situation':
        alerts = module.get_recent_alerts()
        return {'analysis': 'Fictional server events from the public scenario. No AI model is connected.',
                'alert_count': len(alerts), 'max_severity': 'high' if alerts else 'none',
                'type_breakdown': dict(Counter(a['hazard'] for a in alerts))}
    allowed = {'alerts', 'stream/alerts', 'nodes/status'}
    # Static asset requests are served by the original app's existing mount.
    if path not in allowed and (path.startswith(('serial', 'ollama', 'ask', 'manual-alert', 'nodes/', 'demo'))):
        return JSONResponse({'error': 'Unavailable in public sample mode.'}, 403)
    return ExistingAppResponse(module.app, guest)
