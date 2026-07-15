#!/usr/bin/env python3
from flask import request, session
from flask_restful import Resource
from config import app, db, api
from models import User, UserSchema

user_schema = UserSchema()

class ClearSession(Resource):
    def delete(self):
        session.pop("user_id", None)
        session.pop("page_views", None)
        return {}, 204

class Signup(Resource):
    def post(self):
        payload = request.get_json() or {}
        account = User(username=payload.get("username"))
        account.password_hash = payload.get("password","")
        db.session.add(account)
        db.session.commit()
        session["user_id"] = account.id
        return user_schema.dump(account), 201

class CheckSession(Resource):
    def get(self):
        uid = session.get("user_id")
        if not uid:
            return {}, 204
        account = db.session.get(User, uid)
        return (user_schema.dump(account),200) if account else ({},204)

class Login(Resource):
    def post(self):
        data=request.get_json() or {}
        account=User.query.filter_by(username=data.get("username")).first()
        if account and account.authenticate(data.get("password","")):
            session["user_id"]=account.id
            return user_schema.dump(account),200
        return {"error":"401 Unauthorized"},401

class Logout(Resource):
    def delete(self):
        session.pop("user_id",None)
        return {},204

api.add_resource(ClearSession,"/clear")
api.add_resource(Signup,"/signup")
api.add_resource(CheckSession,"/check_session")
api.add_resource(Login,"/login")
api.add_resource(Logout,"/logout")

if __name__=="__main__":
    app.run(debug=True, port=5555)
