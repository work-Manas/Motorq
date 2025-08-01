import os
from dotenv import load_dotenv
# per req db connection.
from flask import g
import mysql.connector

load_dotenv()


def get_db():
    if 'db' not in g:
        g.db = mysql.connector.connect(
            host=os.environ.get('H'),
            user=os.environ.get('U'),
            password=os.environ.get('P'),
            database=os.environ.get('DB'),
            autocommit=True
        )
    return g.db


def close_db(e=None):
    db = g.pop('db', None)
    if db is not None:
        db.close()
