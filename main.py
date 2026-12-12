import os
from datetime import datetime, timezone
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from pydantic import BaseModel

app = FastAPI(title="Mountain Builder AI Pro")

STATE = {
    "status": "waiting_for_free_gpu",
    "videos_per_day": 2,
    "duration_minutes": "1-2",
    "resolution": "720p",
    "format": "9:16",
    "paid_services_allowed": False,
    "jobs": []
}

class Job(BaseModel):
    title: str
    location: str = "Mountain"
    concept: str = "Build a shelter from start to finish"

@app.get("/health")
def health():
    return {"ok": True, "app": "Mountain Builder AI Pro"}

@app.get("/api/status")
def status():
    return STATE

@app.post("/api/jobs")
def add_job(job: Job):
    item = {
        "id": len(STATE["jobs"]) + 1,
        "title": job.title,
        "location": job.location,
        "concept": job.concept,
        "status": "queued_waiting_for_video_engine",
        "created_at": datetime.now(timezone.utc).isoformat()
    }
    STATE["jobs"].append(item)
    return item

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
<h1>Mountain Builder AI Pro</h1><p class="muted">داشبورد آنلاین — نسخه آغازین رایگان</p>
<div class="card"><span class="pill">مرکز مدیریت فعال است</span><h3>وضعیت تولید</h3>
<p id="status">در حال بررسی...</p><p class="muted">هدف: روزانه ۲ ویدیو | ۱ تا ۲ دقیقه | 720p | عمودی 9:16</p>
<p class="muted">وقتی موتور رایگان GPU وصل نباشد، کارها فقط در صف انتظار قرار می‌گیرند.</p></div>
<div class="card"><h3>افزودن پروژه به صف</h3>
<input id="title" placeholder="عنوان پروژه، مثلاً پناهگاه کوهستانی">
<input id="location" placeholder="محل، مثلاً جنگل برفی">
<button onclick="addJob()">افزودن به صف</button><p id="msg" class="muted"></p></div>
<div class="card"><h3>پروژه‌های این نشست</h3><ul id="jobs"><li>هنوز پروژه‌ای اضافه نشده است.</li></ul></div>
<p class="muted">نسخه آزمایشی: فعلاً ویدیو تولید نمی‌کند و صف با راه‌اندازی مجدد سرویس پاک می‌شود.</p>
</main>
<script>
async function refresh(){try{let r=await fetch('/api/status');let d=await r.json();document.getElementById('status').textContent='در انتظار اتصال موتور تولید رایگان (GPU)';document.getElementById('jobs').innerHTML=d.jobs.length?d.jobs.map(j=>'<li>'+j.title+' — '+j.location+' — در صف انتظار</li>').join(''):'<li>هنوز پروژه‌ای اضافه نشده است.</li>';}catch(e){document.getElementById('status').textContent='اتصال به سرور برقرار نشد.'}}
async function addJob(){let title=document.getElementById('title').value.trim();let location=document.getElementById('location').value.trim()||'Mountain';if(!title){document.getElementById('msg').textContent='لطفاً عنوان پروژه را بنویس.';return;}let r=await fetch('/api/jobs',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({title,location})});if(r.ok){document.getElementById('msg').textContent='پروژه به صف این نشست اضافه شد.';document.getElementById('title').value='';refresh();}}
refresh();setInterval(refresh,10000);
</script></body></html>"""

@app.get("/", response_class=HTMLResponse)
def home():
    return HTML
