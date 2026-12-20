import time
from fastapi.testclient import TestClient


def test_hosted_guests_use_real_isolated_databases_and_boundaries(monkeypatch):
    import demo_host
    monkeypatch.setattr(demo_host, 'TTL', 1)
    with TestClient(demo_host.app) as first:
        second = TestClient(demo_host.app)
        try:
            assert first.get('/alerts').json()['alerts'] == []
            assert second.get('/alerts').json()['alerts'] == []
            one = demo_host.GUESTS[first.cookies.get(demo_host.COOKIE)]
            two = demo_host.GUESTS[second.cookies.get(demo_host.COOKIE)]
            assert one['module'].DB_PATH != two['module'].DB_PATH
            assert one['module'].SERIAL_PORT == ''
            assert first.post('/demo').json()['status'] == 'started'
            assert first.post('/demo').json()['status'] == 'already running'
            assert second.get('/alerts').json()['alerts'] == []
            module = one['module']
            ids = [module.save_alert(f'SAMPLE-{i}', 'medical', 'high', 'A', int(time.time()), -60, 'demo', 80) for i in range(2)]
            rows = first.get('/alerts').json()['alerts']
            assert set(ids).issubset({row['id'] for row in rows})
            assert len(rows) == len({row['id'] for row in rows})
            assert first.get('/alerts').json()['alerts'] == rows
            assert first.post('/manual-alert', json={}).status_code == 403
            assert first.get('/ollama/status').status_code == 403
            assert first.post('/demo', headers={'origin':'https://unrelated.example'}).status_code == 403
            assert 'fictional' in first.get('/situation').json()['analysis'].lower()
            assert 'Hosted fictional drill' in first.get('/instructions/flood/citizen/en').json()['response']
            assert first.post('/demo/reset').status_code == 200
            assert first.get('/alerts').json()['alerts'] == []
            generation = first.get('/alerts').json()['generation']
            for guest in demo_host.GUESTS.values():
                guest['expires'] = time.time() - 1
            assert first.get('/alerts').json()['generation'] != generation
            assert first.get('/alerts').json()['alerts'] == []
        finally:
            second.close()
