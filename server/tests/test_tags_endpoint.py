import os
import tempfile
import pytest
from server.app import create_app
from server.db import init_engine, get_session
from server.models import Device, Tag


def setup_db(db_url):
    init_engine(db_url)
    s = get_session()
    # seed sample data
    t1 = Tag(name='env:prod')
    d1 = Device(name='dev-a', tenant_id='tenant1', tags=[t1])
    d2 = Device(name='dev-b', tenant_id='tenant2', tags=[t1])
    s.add_all([t1, d1, d2])
    s.commit()
    s.close()


def test_empty_results(tmp_path):
    dbfile = tmp_path / "db.sqlite"
    db_url = f"sqlite:///{str(dbfile)}"
    app = create_app(db_url)
    client = app.test_client()
    r = client.get('/api/v1/tags/nope/devices')
    assert r.status_code == 200
    data = r.get_json()
    assert data['items'] == []
    assert data['totalCount'] == 0


def test_pagination_and_normalization(tmp_path):
    dbfile = tmp_path / "db.sqlite"
    db_url = f"sqlite:///{str(dbfile)}"
    setup_db(db_url)
    app = create_app(db_url)
    client = app.test_client()
    r = client.get('/api/v1/tags/ENV:Prod/devices?page=1&pageSize=1')
    assert r.status_code == 200
    data = r.get_json()
    assert data['page'] == 1
    assert data['pageSize'] == 1
    assert data['totalCount'] == 2
    assert len(data['items']) == 1


def test_tenant_filtering(tmp_path):
    dbfile = tmp_path / "db.sqlite"
    db_url = f"sqlite:///{str(dbfile)}"
    setup_db(db_url)
    app = create_app(db_url)
    client = app.test_client()
    r = client.get('/api/v1/tags/env:prod/devices', headers={'X-Tenant-Id': 'tenant1'})
    assert r.status_code == 200
    data = r.get_json()
    assert data['totalCount'] == 1
    assert data['items'][0]['tenant_id'] == 'tenant1'


def test_invalid_page_size(tmp_path):
    dbfile = tmp_path / "db.sqlite"
    db_url = f"sqlite:///{str(dbfile)}"
    setup_db(db_url)
    app = create_app(db_url)
    client = app.test_client()
    r = client.get('/api/v1/tags/env:prod/devices?pageSize=1000')
    assert r.status_code == 400
