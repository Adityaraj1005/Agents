import sqlite3

DB_FILE="long_term_memory.db"


#helper for every sql command:connect,run,save
def run_sql(sql,args=()):
    conn=sqlite3.connect(DB_FILE)
    rows=conn.execute(sql,args).fetchall()
    conn.commit()
    conn.close()
    return rows

def init_db():
    run_sql("Create table if not exists facts (id integer primary key,fact text unique)")

def add_fact(fact):
    run_sql("insert or ignore into facts (fact) values (?)",(fact,))

def list_facts():
    return run_sql("select id,fact from facts")
