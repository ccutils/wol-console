from flask_sqlalchemy import SQLAlchemy
from flask_login import UserMixin
import datetime

db = SQLAlchemy()

class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    is_active_user = db.Column(db.Boolean, default=True)
    language = db.Column(db.String(10), default='auto')
    hosts = db.relationship('Host', backref='owner', lazy=True)
    
    @property
    def is_active(self):
        return self.is_active_user

class Setting(db.Model):
    key = db.Column(db.String(64), primary_key=True)
    value = db.Column(db.String(256), nullable=False)

class Host(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    name = db.Column(db.String(128), nullable=False)
    mac_address = db.Column(db.String(32), nullable=False)
    icon = db.Column(db.String(128), default='')
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
