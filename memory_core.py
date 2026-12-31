"""Auditable, role-isolated SQLite research memory; standard library only."""
import datetime as dt, hashlib, json, sqlite3
VERSION="0.1.0"
def utc(value):
    d=dt.datetime.fromisoformat(value.replace("Z","+00:00"))
    if d.tzinfo is None: raise ValueError("timezone required")
    return d.astimezone(dt.timezone.utc).isoformat()
def canonical(value):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":"),allow_nan=False)
def digest(value):
    return hashlib.sha256(canonical(value).encode("utf-8")).hexdigest()
class Memory:
    def __init__(self,path):
        self.db=sqlite3.connect(path)
        self.db.row_factory=sqlite3.Row
        self.db.executescript("""
        CREATE TABLE IF NOT EXISTS events(seq INTEGER PRIMARY KEY,role TEXT NOT NULL,id TEXT NOT NULL,kind TEXT NOT NULL,known_at TEXT NOT NULL,evidence TEXT NOT NULL,previous_hash TEXT NOT NULL,event_hash TEXT NOT NULL,UNIQUE(role,id));
        CREATE TRIGGER IF NOT EXISTS events_no_update BEFORE UPDATE ON events BEGIN SELECT RAISE(ABORT,'append-only'); END;
        CREATE TRIGGER IF NOT EXISTS events_no_delete BEFORE DELETE ON events BEGIN SELECT RAISE(ABORT,'append-only'); END;
        """)
    def append(self,role,event_id,kind,known_at,evidence):
        if not role or not event_id or kind not in {"DECISION","OUTCOME","LESSON","ABSTENTION"}:raise ValueError("invalid event")
        when=utc(known_at)
        if when>dt.datetime.now(dt.timezone.utc).isoformat():raise ValueError("future evidence")
        body=canonical(evidence)
        with self.db:
            self.db.execute("BEGIN IMMEDIATE")
            existing=self.db.execute("SELECT * FROM events WHERE role=? AND id=?",(role,event_id)).fetchone()
            if existing:
                if (existing["kind"],existing["known_at"],existing["evidence"])!=(kind,when,body):raise ValueError("conflicting duplicate")
                return existing["event_hash"]
            prev=self.db.execute("SELECT seq,event_hash FROM events ORDER BY seq DESC LIMIT 1").fetchone()
            row={"seq":prev["seq"]+1 if prev else 1,"role":role,"id":event_id,"kind":kind,"known_at":when,"evidence":body,"previous_hash":prev["event_hash"] if prev else "0"*64}
            h=digest(row)
            self.db.execute("INSERT INTO events VALUES(?,?,?,?,?,?,?,?)",(*row.values(),h))
            return h
    def recall(self,role,as_of,limit=20):
        if not role or not 1<=limit<=100:raise ValueError("bounded single-role recall required")
        return [dict(r)|{"evidence":json.loads(r["evidence"])} for r in self.db.execute("SELECT role,id,kind,known_at,evidence,event_hash FROM events WHERE role=? AND known_at<=? ORDER BY seq DESC LIMIT ?",(role,utc(as_of),limit))]
    def verify(self):
        prev="0"*64;seq=0
        for r in self.db.execute("SELECT * FROM events ORDER BY seq"):
            row=dict(r);h=row.pop("event_hash");seq+=1
            if row["seq"]!=seq or row["previous_hash"]!=prev or digest(row)!=h:raise ValueError("chain mismatch")
            prev=h
        return {"records":seq,"chain_head":prev}
    def close(self): self.db.close()
