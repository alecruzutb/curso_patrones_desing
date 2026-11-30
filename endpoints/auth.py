from flask import current_app, request
from flask_restful import Resource


class AuthenticationResource(Resource):
    def post(self):
        body = request.get_json(silent=True)
        if not isinstance(body, dict):
            body = {}
        config = current_app.config

        if (body.get('username') == config['API_USERNAME']
                and body.get('password') == config['API_PASSWORD']):
            return {'token': config['API_TOKEN']}, 200
        return {'message': 'unauthorized'}, 401
