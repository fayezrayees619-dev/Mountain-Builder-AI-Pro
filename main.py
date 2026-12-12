import os
from datetime import datetime, timezone

import psycopg
from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

DATABASE_URL = os.getenv("DATABASE_URL")
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL is missing. Add the Neon connection string in Render Environment Variables.")

app = FastAPI(title="Mountain Builder AI Pro")


class Job(BaseModel):
    title: str = Field(min_length=1, max_length=180)
    location: str = Field(default="Mountain", max_length=120)
    concept: str = Field(default="Build a shelter from start to finish", max_length=500)


def get_connection():
    return psycopg.connect(DATABASE_URL, connect_timeout=15)


@app.on_event("startup")
def initialize_database():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS jobs (
                id BIGSERIAL PRIMARY KEY,
                title VARCHAR(180) NOT NULL,
                location VARCHAR(120) NOT NULL DEFAULT 'Mountain',
                concept VARCHAR(500) NOT NULL DEFAULT 'Build a shelter from start to finish',
                status VARCHAR(80) NOT NULL DEFAULT 'queued_waiting_for_video_engine',
                created_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
            )
        """)
        conn.commit()


@app.get("/health")
def health():
    try:
        with get_connection() as conn:
            conn.execute("SELECT 1")
        return {"ok": True, "app": "Mountain Builder AI Pro", "database": "connected"}
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Database connection failed") from exc


@app.get("/api/status")
def status():
    try:
        with get_connection() as conn:
            rows = conn.execute("""
                SELECT id, title, location, concept, status, created_at
                FROM jobs
                ORDER BY created_at DESC, id DESC
            """).fetchall()
        jobs = [
            {
                "id": row[0],
                "title": row[1],
                "location": row[2],
                "concept": row[3],
                "status": row[4],
                "created_at": row[5].astimezone(timezone.utc).isoformat()
            }
            for row in rows
        ]
        return {
            "status": "waiting_for_free_gpu",
            "videos_per_day": 2,
            "duration_minutes": "1-2",
            "resolution": "720p",
            "format": "9:16",
            "paid_services_allowed": False,
            "database": "connected",
            "jobs": jobs
        }
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Could not read jobs from database") from exc


@app.post("/api/jobs")
def add_job(job: Job):
    try:
        with get_connection() as conn:
            row = conn.execute("""
                INSERT INTO jobs (title, location, concept)
                VALUES (%s, %s, %s)
                RETURNING id, title, location, concept, status, created_at
            """, (job.title.strip(), job.location.strip(), job.concept.strip())).fetchone()
        return {
            "id": row[0],
            "title": row[1],
            "location": row[2],
            "concept": row[3],
            "status": row[4],
            "created_at": row[5].astimezone(timezone.utc).isoformat()
        }
    except Exception as exc:
        raise HTTPException(status_code=503, detail="Could not save project to database") from exc


HTML = """<!doctype html>
<html lang="fa" dir="rtl">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Mountain Builder AI Pro</title>
<style>
body{font-family:Tahoma,Arial,sans-serif;background:#101820;color:#eef3f6;margin:0;padding:24px}
main{max-width:850px;margin:auto}.card{background:#1b2a34;border:1px solid #344954;border-radius:14px;padding:18px;margin:14px 0}
h1{margin-bottom:6px}.muted{color:#b6c6cf;font-size:14px}.pill{display:inline-block;background:#244d3c;color:#a8f0c6;padding:6px 10px;border-radius:20px}
input,button{font:inherit;padding:12px;border-radius:8px;border:1px solid #536873;margin:5px 0}
input{background:#101820;color:white;width:95%}button{background:#287a58;color:white;cursor:pointer;border:0}
li{padding:8px;border-bottom:1px solid #344954}
</style></head>
<body><main>
<h1>Mountain Builder AI Pro</h1><p class="muted">داشبورد آنلاین — نسخه متصل به دیتابیس Neon</p>
<div class="card"><span class="pill">مرکز مدیریت فعال است</span><h3>وضعیت تولید</h3>
<p id="status">در حال بررسی...</p><p class="muted">هدف: روزانه ۲ ویدیو | ۱ تا ۲ دقیقه | 720p | عمودی 9:16</p>
<p class="muted">وقتی موتور رایگان GPU وصل نباشد، کارها در صف انتظار می‌مانند. این نسخه هنوز ویدیو تولید نمی‌کند.</p></div>
<div class="card"><h3>افزودن پروژه به صف</h3>
<input id="title" maxlength="180" placeholder="عنوان پروژه، مثلاً پناهگاه کوهستانی">
<input id="location" maxlength="120" placeholder="محل، مثلاً جنگل برفی">
<button onclick="addJob()">افزودن به صف</button><p id="msg" class="muted"></p></div>
<div class="card"><h3>پروژه‌های ذخیره‌شده</h3><ul id="jobs"><li>در حال بارگذاری...</li></ul></div>
<p class="muted">اطلاعات پروژه‌ها در دیتابیس Neon ذخیره می‌شوند و با راه‌اندازی مجدد Render نباید پاک شوند.</p>
</main>
<script>
async function refresh(){
  try{
    const r=await fetch('/api/status');
    if(!r.ok) throw new Error('status');
    const d=await r.json();
    document.getElementById('status').textContent='دیتابیس وصل است؛ در انتظار اتصال موتور تولید رایگان (GPU)';
    const list=document.getElementById('jobs');
    list.replaceChildren();
    if(!d.jobs.length){const li=document.createElement('li');li.textContent='هنوز پروژه‌ای اضافه نشده است.';list.appendChild(li);}
    for(const j of d.jobs){
      const li=document.createElement('li');
      li.textContent=j.title+' — '+j.location+' — در صف انتظار';
      list.appendChild(li);
    }
  }catch(e){document.getElementById('status').textContent='اتصال به سرور یا دیتابیس برقرار نشد.';}
}
async function addJob(){
  const title=document.getElementById('title').value.trim();
  const location=document.getElementById('location').value.trim()||'Mountain';
  const msg=document.getElementById('msg');
  if(!title){msg.textContent='لطفاً عنوان پروژه را بنویس.';return;}
  try{
    const r=await fetch('/api/jobs',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({title,location})});
    if(!r.ok) throw new Error('save');
    msg.textContent='پروژه در دیتابیس ذخیره شد.';
    document.getElementById('title').value='';
    await refresh();
  }catch(e){msg.textContent='ذخیره انجام نشد؛ اتصال دیتابیس را بررسی کن.';}
}
refresh();setInterval(refresh,15000);
</script></body></html>"""


@app.get("/", response_class=HTMLResponse)
def home():
    return HTML
