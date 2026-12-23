"""Capture the real UI with example metrics and an isolated filesystem.

MONILITE_TEST_BROWSER=/path/to/chromium python3 tests/capture_screenshots.py
"""
import math
import os
import random
import secrets
import sys
import tempfile
import threading
import time
from http.server import ThreadingHTTPServer
from pathlib import Path

from playwright.sync_api import expect, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from auth import AuthStore
from host import HostSystem
from server import make_handler


MIB = 1024 ** 2
GIB = 1024 ** 3


class PreviewMonitor:
    """Never sample the host or Docker daemon for public screenshots."""

    def __init__(self, files):
        self.host = HostSystem(files)
        self.system = dict(hostname='demo-node', architecture='x86_64', os='Ubuntu 24.04 LTS',
                           kernel='6.8.0-generic', cpu_physical=4, cpu_logical=8, uptime=1542480)

    def snapshot(self, seconds):
        now = int(time.time())
        rng = random.Random(42)
        history = []
        for i in range(seconds // 2 + 1):
            burst = 18 * max(0, math.sin(i / 9)) ** 6
            history.append(dict(
                timestamp=now - seconds + 2 * i,
                cpu=21 + 6 * math.sin(i / 4) + burst + rng.uniform(-4, 5),
                memory=54 + 2 * math.sin(i / 15) + 1.3 * math.cos(i / 7) + rng.uniform(-.4, .4),
                disk=38.4, rx=(2 + math.sin(i / 5) + rng.random()) * MIB, tx=718 * 1024,
                disk_read=(2 + burst / 3 + rng.random()) * MIB,
                disk_write=(1 + math.sin(i / 7) + rng.random()) * MIB))
        last = history[-1]
        used = round(last['memory'] * 16 * GIB / 100)
        processes = [
            dict(name=name, user=user, pid=pid, memory=ram * MIB, cpu=cpu)
            for name, user, pid, ram, cpu in [
                ('postgres', 'postgres', 1246, 1820, 5.3), ('node', 'app', 1532, 847, 2.6),
                ('redis-server', 'redis', 1452, 526, 1.2), ('python3', 'app', 1818, 380, 3.4),
                ('dockerd', 'root', 985, 204, 0.5), ('nginx', 'www-data', 1102, 86, 0.8),
                ('containerd', 'root', 861, 62, 0.3), ('systemd-resolved', 'systemd-resolve', 646, 18, 0.1)]]
        containers = [
            dict(id=f'{rng.getrandbits(48):012x}', name=name, image=image, cpu=cpu, pids=pids,
                 state='running' if pids else 'exited', status='Up 3 days' if pids else 'Exited (0)',
                 memory_percent=ram / 20.48, memory_usage=f'{ram} MiB / 2 GiB', network_io=network)
            for name, image, cpu, pids, ram, network in [
                ('web-gateway', 'nginx:alpine', 0.8, 5, 86, '1.3 GB / 4.2 GB'),
                ('app-api', 'node:22-alpine', 2.6, 16, 847, '840 MB / 1.1 GB'),
                ('database', 'postgres:16', 5.3, 12, 1820, '328 MB / 602 MB'),
                ('cache', 'redis:7-alpine', 1.2, 6, 526, '142 MB / 298 MB'),
                ('worker', 'python:3.12-slim', 3.4, 8, 380, '214 MB / 96 MB'),
                ('daily-backup', 'alpine:3.21', 0, 0, 0, '0 B / 0 B')]]
        ports = []
        for port, protocol, process, container in [
                (53, 'udp', 7, None), (443, 'tcp', 5, 0), (3000, 'tcp', 1, 1),
                (5432, 'tcp', 0, 2), (6379, 'tcp', 2, 3), (8080, 'tcp', 3, None)]:
            mapped = [] if container is None else [dict(containers[container], target_port=port, protocol=protocol)]
            ports.append(dict(id=str(port), port=port, protocol=protocol, address='127.0.0.1',
                              scope='local', family='IPv4', status='bound' if protocol == 'udp' else 'listening',
                              processes=[processes[process]], containers=mapped))
        return dict(
            timestamp=now, history=history, system=self.system, process_count=186,
            cpu=dict(percent=last['cpu'], load=[1.42, 1.18, 1.06]),
            memory=dict(total=16 * GIB, used=used, available=16 * GIB - used, percent=last['memory'],
                        cached=3 * GIB, swap_total=4 * GIB, swap_used=128 * MIB),
            memory_processes=processes,
            disks=[dict(mount='/', filesystem='ext4', device='/dev/vda1', percent=last['disk'],
                        total=250 * GIB, used=96 * GIB, free=154 * GIB)],
            network=dict(rx_rate=last['rx'], tx_rate=last['tx']),
            docker=dict(available=True, updated_at=now, containers=containers, running=5, stopped=1),
            ports=dict(items=ports, updated_at=now))


def main():
    output = ROOT / 'docs' / 'screenshots'
    output.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix='monilite-screenshots-') as directory:
        files = Path(directory) / 'files'
        for name, size in [('logs/application.log', 3), ('backups/daily-backup.bin', 8), ('cache/download.bin', 2)]:
            file = files / 'srv' / name
            file.parent.mkdir(parents=True)
            file.write_bytes(b'x' * (size * MIB))
        auth = AuthStore(Path(directory) / 'account')
        password = secrets.token_urlsafe(24)
        auth.setup('demo_admin', password)
        monitor = PreviewMonitor(files)
        http = ThreadingHTTPServer(('127.0.0.1', 0), make_handler(monitor, auth))
        thread = threading.Thread(target=http.serve_forever, daemon=True)
        thread.start()
        try:
            with sync_playwright() as playwright:
                browser = playwright.chromium.launch(
                    headless=True, executable_path=os.environ.get('MONILITE_TEST_BROWSER', os.environ.get('KONG_TEST_BROWSER')), args=['--no-sandbox'])
                desktop = {'width': 1440, 'height': 900}
                mobile = {'width': 390, 'height': 844}
                context = browser.new_context(viewport=desktop, locale='zh-CN', timezone_id='Asia/Shanghai',
                                              reduced_motion='reduce')
                page = context.new_page()
                errors = []
                page.on('pageerror', lambda error: errors.append(str(error)))
                base = f'http://127.0.0.1:{http.server_port}'
                page.goto(base)

                def capture(name, viewport=desktop):
                    page.set_viewport_size(viewport)
                    page.mouse.move(0, 0)
                    page.evaluate('window.scrollTo(0,0)')
                    page.evaluate('document.fonts.ready')
                    expect(page.locator('#connection-error')).to_be_hidden()
                    if viewport == desktop:
                        # Size the viewport before capture so the fixed sidebar reaches the footer.
                        height = page.evaluate('document.documentElement.scrollHeight')
                        page.set_viewport_size(dict(viewport, height=height))
                    assert not page.evaluate('document.documentElement.scrollWidth > innerWidth'), name
                    page.screenshot(path=str(output / name), animations='disabled')
                    print(name, page.viewport_size, flush=True)

                expect(page.locator('#auth-form')).to_have_attribute('data-mode', 'login')
                page.evaluate('Promise.all([...document.images].map(image => image.decode()))')
                capture('login.png')
                capture('login-mobile.png', mobile)
                page.set_viewport_size(desktop)
                page.locator('#auth-username').fill('demo_admin')
                page.locator('#auth-password').fill(password)
                page.locator('#auth-form button[type="submit"]').click()
                expect(page.locator('#workspace-host')).to_have_text('demo-node')
                expect(page.locator('.metric-card')).to_have_count(4)
                capture('overview-light.png')
                toggle = page.locator('.topbar-actions .u219-tg')
                toggle.click()
                expect(toggle).to_have_attribute('aria-pressed', 'true')
                capture('overview-dark.png')
                toggle.click()
                expect(toggle).to_have_attribute('aria-pressed', 'false')
                page.locator('a[data-page="docker"]').click()
                expect(page.locator('#docker-table-body tr[data-container]').first).to_be_visible()
                capture('docker.png')
                page.locator('a[data-page="ports"]').click()
                expect(page.locator('#port-table-body .port-number').first).to_be_visible()
                capture('ports.png')
                page.locator('a[data-page="alerts"]').click()
                expect(page.locator('#alert-channel')).to_be_enabled()
                capture('alerts.png')
                page.goto(base + '/#resources/disk?path=%2Fsrv')
                expect(page.locator('#storage-result')).to_be_visible(timeout=10000)
                capture('disk-analysis.png')
                page.goto(base + '/#resources/memory')
                expect(page.locator('#memory-info')).to_be_visible()
                capture('memory.png')
                page.goto(base + '/#overview')
                expect(page.locator('.metric-card')).to_have_count(4)
                capture('overview-mobile.png', mobile)
                assert not errors, errors
                browser.close()
        finally:
            http.shutdown()
            http.server_close()
            thread.join()


if __name__ == '__main__':
    main()
