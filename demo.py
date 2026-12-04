import sqlite3

with sqlite3.connect(":memory:") as db:
    db.executescript("""
    create table touches(id integer primary key, visitor text, day integer, channel text);
    create table conversions(id integer primary key, visitor text, day integer);
    insert into touches values (1,'A',1,'email'),(2,'A',8,'search'),
      (3,'A',8,'social'),(4,'A',10,'display'),(5,'B',1,'email');
    insert into conversions values (1,'A',9),(2,'B',9),(3,'C',9);
    """)
    rows = db.execute("""
    with candidates as (
      select c.id, t.channel,
          row_number() over(partition by c.id order by t.day desc, t.id desc) as rank
      from conversions c left join touches t on t.visitor=c.visitor
        and t.day between c.day-7 and c.day
    )
    select id, coalesce(channel,'unattributed') from candidates
    where rank=1 order by id
    """).fetchall()
    assert rows == [(1,'social'),(2,'unattributed'),(3,'unattributed')]
    for row in rows:
        print(*row, sep=" | ")
