import sqlite3
import time
from pathlib import Path
DB_PATH = Path("arena.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("""
    CREATE TABLE IF NOT EXISTS sessions(
      session_id TEXT PRIMARY KEY,
      user_id TEXT,
      topic TEXT,
      start_ts REAL,
      status TEXT
    );
    """)
    c.execute("""
    CREATE TABLE IF NOT EXISTS sources(
      source_id TEXT PRIMARY KEY,
      session_id TEXT,
      url TEXT,
      domain TEXT,
      date TEXT,
      credibility REAL,
      extracted_json TEXT
    );
    """)
    c.execute("""
    CREATE TABLE IF NOT EXISTS reports(
      report_id TEXT PRIMARY KEY,
      session_id TEXT,
      summary_text TEXT,
      pdf_path TEXT,
      created_ts REAL
    );
    """)
    conn.commit()
    conn.close()

def start_session(session_id, user_id, topic):
    init_db()
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT OR REPLACE INTO sessions(session_id,user_id,topic,start_ts,status) VALUES (?,?,?,?,?)",
              (session_id, user_id, topic, time.time(), "running"))
    conn.commit()
    conn.close()

def save_source(source_id, session_id, url, domain, date, cred, extracted_json):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT OR REPLACE INTO sources(source_id,session_id,url,domain,date,credibility,extracted_json) VALUES (?,?,?,?,?,?,?)",
              (source_id, session_id, url, domain, date, cred, extracted_json))
    conn.commit()
    conn.close()

def save_report(report_id, session_id, summary_text, pdf_path):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute("INSERT OR REPLACE INTO reports(report_id,session_id,summary_text,pdf_path,created_ts) VALUES (?,?,?,?,?)",
              (report_id, session_id, summary_text, pdf_path, time.time()))
    conn.commit()
    conn.close()
