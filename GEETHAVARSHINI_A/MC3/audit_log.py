import sqlite3,datetime
from fastapi import HTTPException
class Audit:
    def __init__(self,path='audit.sqlite'):
        self.path=path
        with sqlite3.connect(path) as db: db.execute('CREATE TABLE IF NOT EXISTS audit (time TEXT, user TEXT, action TEXT)')
    def record(self,user,action):
        with sqlite3.connect(self.path) as db: db.execute('INSERT INTO audit VALUES (?,?,?)',(datetime.datetime.now(datetime.timezone.utc).isoformat(),user,action))
    def read(self,role):
        if role!='admin': raise HTTPException(403,'Forbidden')
        with sqlite3.connect(self.path) as db: return db.execute('SELECT * FROM audit ORDER BY time DESC LIMIT 100').fetchall()
