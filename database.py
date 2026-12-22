import os, sqlite3
from contextlib import closing
DB_NAME = os.getenv('DB_PATH','support.db')
def init():
    with closing(sqlite3.connect(DB_NAME)) as c, c:
        c.execute('CREATE TABLE IF NOT EXISTS tickets (id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, question TEXT NOT NULL, category TEXT NOT NULL, priority TEXT NOT NULL, status TEXT NOT NULL DEFAULT "Open")')
def create_ticket(name, question, category, priority):
    with closing(sqlite3.connect(DB_NAME)) as c, c:
        return c.execute('INSERT INTO tickets(name,question,category,priority) VALUES (?,?,?,?)',(name,question,category,priority)).lastrowid
def read(ticket_id=None):
    with closing(sqlite3.connect(DB_NAME)) as c:
        c.row_factory=sqlite3.Row
        if ticket_id is None: return [dict(r) for r in c.execute('SELECT * FROM tickets ORDER BY id DESC')]
        r=c.execute('SELECT * FROM tickets WHERE id=?',(ticket_id,)).fetchone()
        return dict(r) if r else None
def update(ticket_id,status):
    with closing(sqlite3.connect(DB_NAME)) as c,c:
        return c.execute('UPDATE tickets SET status=? WHERE id=?',(status,ticket_id)).rowcount>0
def delete(ticket_id):
    with closing(sqlite3.connect(DB_NAME)) as c,c:
        return c.execute('DELETE FROM tickets WHERE id=?',(ticket_id,)).rowcount>0
