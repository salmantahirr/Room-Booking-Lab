"""SQLite prototype. All times are minutes from midnight on a single local day."""
import sqlite3
def create(db):
    db.executescript("""
    CREATE TABLE IF NOT EXISTS slot(
      id INTEGER PRIMARY KEY, room TEXT NOT NULL, day TEXT NOT NULL,
      start INTEGER, finish INTEGER, CHECK(0<=start AND start<finish AND finish<=1440));
    CREATE INDEX IF NOT EXISTS room_day ON slot(room,day,start);
    CREATE TRIGGER IF NOT EXISTS prevent_overlap BEFORE INSERT ON slot
    WHEN EXISTS(SELECT 1 FROM slot WHERE room=new.room AND day=new.day
                AND start<new.finish AND finish>new.start)
    BEGIN SELECT RAISE(ABORT,'Room occupied'); END;
    """)
def book(db,room,day,start,end):
    """Insert a half-open interval. The database arbitrates conflicting writes."""
    from datetime import date
    day=date.fromisoformat(day).isoformat()
    if not room.strip() or type(start)!=int or type(end)!=int:
        raise ValueError('Missing room or noninteger time')
    with db:
        return db.execute('INSERT INTO slot(room,day,start,finish) VALUES(?,?,?,?)',
                          (room.strip().upper(),day,start,end)).lastrowid
if __name__=='__main__':
    db=sqlite3.connect(':memory:')
    create(db)
    day='2027-01-15'
    for room,a,b in [('A',540,600),('A',600,660),('B',540,600)]:
        print('Confirmed',book(db,room,day,a,b))
    for a,b in [(550,560),(539,541),(500,700),(540,600),(660,660),(1440,1450)]:
        try: book(db,' a ',day,a,b)
        except sqlite3.IntegrityError as error: print('Rejected',a,b,error)
        else: raise AssertionError((a,b))
    assert db.execute('select count(*) from slot').fetchone()==(3,)
    print('9 checks passed')
