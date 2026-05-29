from flask import Flask, request, jsonify
from .db import init_engine, get_session
from .models import Device, Tag, normalize_tag
from sqlalchemy import func


def create_app(database_url=None):
    app = Flask(__name__)
    app.config['DATABASE_URL'] = database_url or 'sqlite:///server/devices.db'
    init_engine(app.config['DATABASE_URL'])

    @app.route('/api/v1/tags/<string:tag>/devices')
    def devices_by_tag(tag):
        try:
            page = int(request.args.get('page', '1'))
        except ValueError:
            page = 1
        try:
            pageSize = int(request.args.get('pageSize', '10'))
        except ValueError:
            pageSize = 10
        if pageSize > 100:
            return jsonify({"error": "pageSize exceeds max 100"}), 400
        tenant = request.headers.get('X-Tenant-Id')
        tag_norm = normalize_tag(tag)
        session = get_session()
        try:
            q = session.query(Device).join(Device.tags).filter(func.lower(func.trim(Tag.name)) == tag_norm)
            if tenant:
                q = q.filter(Device.tenant_id == tenant)
            total = q.distinct().count()
            items = q.distinct().offset((page - 1) * pageSize).limit(pageSize).all()
            items_out = [{"id": d.id, "name": d.name, "tenant_id": d.tenant_id} for d in items]
            return jsonify({"items": items_out, "page": page, "pageSize": pageSize, "totalCount": total})
        finally:
            session.close()

    return app
