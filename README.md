# Mountain Builder AI Pro — Online Starter

This is an online dashboard starter, not the finished AI video generator.

## Deploy on Render
1. Create a new **public or private** GitHub repository.
2. Upload all files in this folder to the repository root.
3. In Render, choose **New + → Web Service → Build and deploy from a Git repository**.
4. Connect GitHub and select this repository.
5. Render should detect `render.yaml`. Choose the free instance if asked and deploy.
6. After deployment, open the `onrender.com` URL. `/health` should return `{"ok":true,...}`.

## Included
- FastAPI dashboard/status API
- Simple job queue in process memory
- Health check
- Free Render deployment blueprint
- Paid services explicitly disabled in the app configuration

## Important limitations
- The queue is temporary and is cleared when the service restarts or sleeps. Add a persistent database before relying on it for real projects.
- Render's free web service may sleep when idle. It is not guaranteed to stay awake 24/7.
- No GPU/video-generation model is included yet. Jobs are queued only; they do not create videos.
- The GPU worker must be connected separately (for example, a free notebook session when available). Free GPU availability and session duration are not guaranteed.
- Do not add payment details or paid services. The app does not call paid APIs.
