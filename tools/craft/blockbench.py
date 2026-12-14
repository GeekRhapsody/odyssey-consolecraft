"""Drives Blockbench (the desktop app) to load .bbmodel projects and export them as glTF binaries.

Blockbench is started with a profile of its own (--userData in a cache folder, so the user's own settings, recent
files and plugins are untouched) and Chromium's remote debugging port; this module talks to its window over the
DevTools protocol, with a websocket client written from the standard library alone. The window can stay behind
others: background throttling is off, so its timers keep their pace.
"""
import base64
import json
import os
import socket
import struct
import subprocess
import time
import urllib.request
from pathlib import Path

DEFAULT_EXE = r'C:\Program Files\Blockbench\Blockbench.exe'

EXPORT_JS = r"""
const read = p => new Promise((resolve, reject) => {
  Blockbench.readFile([p], {readtype: 'text', errorbox: false}, files => files && files[0] ? resolve(files[0].content) : reject(new Error('cannot read ' + p)));
});
const content = await read(ARGS.src);
for (const project of [...ModelProject.all]) project.close(true);
Codecs.project.load(JSON.parse(content), {path: ARGS.src, no_file: true});
for (let i = 0; i < 400 && Texture.all.some(t => !(t.img && t.img.complete && t.img.naturalWidth)); i++) {
  await new Promise(r => setTimeout(r, 10));
}
settings.animation_sample_rate.value = ARGS.fps;
const options = Object.assign({}, Project.export_options?.gltf || {}, {encoding: 'binary', embed_textures: true, armature: false, animations: true});
const bin = await Codecs.gltf.compile(options);
Blockbench.writeFile(ARGS.glb, {content: bin});
const result = {elements: Outliner.elements.length, groups: Group.all.length, clips: Animation.all.map(a => a.name), scale: options.scale, bytes: bin.byteLength};
for (const project of [...ModelProject.all]) project.close(true);
return result;
"""


def _free_port():
    with socket.socket() as s:
        s.bind(('127.0.0.1', 0))
        return s.getsockname()[1]


def _stale(lock):
    """Whether a profile's lock was left by a process that's gone."""
    try:
        pid = int(Path(lock).read_text() or 0)
    except (OSError, ValueError):
        return True
    if not pid:
        return True
    r = subprocess.run(['tasklist', '/FI', f'PID eq {pid}', '/NH'], capture_output=True, text=True)
    return str(pid) not in r.stdout


class Blockbench:
    def __init__(self, exe=None, port=None, profile=None, timeout=90):
        self.exe = exe or os.environ.get('BLOCKBENCH_EXE') or DEFAULT_EXE
        if not Path(self.exe).exists():
            raise SystemExit(f'Blockbench not found at {self.exe}: install it, or set BLOCKBENCH_EXE')
        self.port = port or _free_port()
        # a profile of its own for each Blockbench running at once (Blockbench allows one instance a profile)
        base = Path(os.environ.get('LOCALAPPDATA', '.')) / 'consolecraft'
        self.lock = None
        for k in range(32):
            candidate = Path(profile) if profile else base / f'blockbench-profile-{k}'
            candidate.mkdir(parents=True, exist_ok=True)
            try:
                self.lock = os.open(candidate / '.lock', os.O_CREAT | os.O_EXCL | os.O_RDWR)
                self.profile = candidate
                break
            except FileExistsError:
                if profile or _stale(candidate / '.lock'):
                    os.remove(candidate / '.lock')
                    self.lock = os.open(candidate / '.lock', os.O_CREAT | os.O_EXCL | os.O_RDWR)
                    self.profile = candidate
                    break
        if self.lock is None:
            raise SystemExit('every Blockbench profile is in use')
        os.write(self.lock, str(os.getpid()).encode())
        self.proc = subprocess.Popen([
            self.exe, '--userData', str(self.profile), f'--remote-debugging-port={self.port}',
            '--disable-background-timer-throttling', '--disable-renderer-backgrounding',
            '--disable-backgrounding-occluded-windows'], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        self.sock = None
        self._id = 0
        deadline = time.time() + timeout
        while True:
            try:
                self._connect()
                if self.eval('return typeof Codecs !== "undefined" && !!Codecs.gltf && typeof ModelProject !== "undefined";'):
                    break
            except (OSError, ConnectionError, ValueError):
                pass
            if time.time() > deadline:
                self.close()
                raise SystemExit('Blockbench did not start in time')
            time.sleep(0.5)

    # -- the DevTools websocket ------------------------------------------------------------------------------
    def _connect(self):
        if self.sock:
            return
        with urllib.request.urlopen(f'http://127.0.0.1:{self.port}/json', timeout=2) as r:
            pages = json.load(r)
        page = next((p for p in pages if p.get('type') == 'page' and 'devtools' not in p.get('url', '')), None)
        if not page:
            raise ConnectionError('no page yet')
        url = page['webSocketDebuggerUrl']
        path = url.split(f'127.0.0.1:{self.port}', 1)[1]
        s = socket.create_connection(('127.0.0.1', self.port), timeout=600)
        key = base64.b64encode(os.urandom(16)).decode()
        s.sendall((f'GET {path} HTTP/1.1\r\nHost: 127.0.0.1:{self.port}\r\nUpgrade: websocket\r\n'
                   f'Connection: Upgrade\r\nSec-WebSocket-Key: {key}\r\nSec-WebSocket-Version: 13\r\n\r\n').encode())
        head = b''
        while b'\r\n\r\n' not in head:
            chunk = s.recv(1)
            if not chunk:
                raise ConnectionError('websocket handshake failed')
            head += chunk
        if b' 101 ' not in head.split(b'\r\n', 1)[0]:
            raise ConnectionError(head.decode(errors='replace'))
        self.sock = s

    def _send(self, text):
        data = text.encode()
        mask = os.urandom(4)
        n = len(data)
        if n < 126:
            header = struct.pack('!BB', 0x81, 0x80 | n)
        elif n < 65536:
            header = struct.pack('!BBH', 0x81, 0x80 | 126, n)
        else:
            header = struct.pack('!BBQ', 0x81, 0x80 | 127, n)
        self.sock.sendall(header + mask + bytes(b ^ mask[i % 4] for i, b in enumerate(data)))

    def _recv_exact(self, n):
        buf = bytearray()
        while len(buf) < n:
            chunk = self.sock.recv(n - len(buf))
            if not chunk:
                raise ConnectionError('websocket closed')
            buf += chunk
        return bytes(buf)

    def _recv(self):
        parts = []
        while True:
            b1, b2 = self._recv_exact(2)
            n = b2 & 0x7F
            if n == 126:
                n = struct.unpack('!H', self._recv_exact(2))[0]
            elif n == 127:
                n = struct.unpack('!Q', self._recv_exact(8))[0]
            payload = self._recv_exact(n)
            opcode = b1 & 0x0F
            if opcode == 0x8:
                raise ConnectionError('websocket closed by Blockbench')
            if opcode in (0x9, 0xA):
                continue
            parts.append(payload)
            if b1 & 0x80:
                return b''.join(parts).decode()

    def eval(self, body, args=None):
        """Runs body (the inside of an async function whose argument is ARGS) in Blockbench; returns its result."""
        self._id += 1
        expression = f'(async (ARGS) => {{\n{body}\n}})({json.dumps(args)})'
        self._send(json.dumps({'id': self._id, 'method': 'Runtime.evaluate', 'params': {
            'expression': expression, 'awaitPromise': True, 'returnByValue': True, 'timeout': 600000}}))
        while True:
            msg = json.loads(self._recv())
            if msg.get('id') == self._id:
                break
        result = msg.get('result', {})
        if 'exceptionDetails' in result:
            d = result['exceptionDetails']
            raise RuntimeError(d.get('exception', {}).get('description') or d.get('text'))
        return result.get('result', {}).get('value')

    # -- work ------------------------------------------------------------------------------------------------
    def export(self, bbmodel, glb, fps=30):
        return self.eval(EXPORT_JS, {'src': str(Path(bbmodel).resolve()).replace('\\', '/'),
                                     'glb': str(Path(glb).resolve()).replace('\\', '/'), 'fps': fps})

    def close(self):
        try:
            if self.sock:
                self.sock.close()
        finally:
            if self.proc.poll() is None:
                self.proc.terminate()
                try:
                    self.proc.wait(10)
                except subprocess.TimeoutExpired:
                    self.proc.kill()
            if self.lock is not None:
                os.close(self.lock)
                self.lock = None
                try:
                    os.remove(self.profile / '.lock')
                except OSError:
                    pass

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.close()
