# MediKiosk Dashboard — Fixed Simple Version

This version is a plain HTML/CSS/JavaScript single-page frontend. It does NOT require Node.js, npm, React, Vite or any build tool.

## Run locally
1. Extract the ZIP.
2. Double-click `index.html`.
3. Open it in Chrome or Edge.

## Files
- `index.html` — page shell and modals
- `style.css` — complete responsive UI + crisp CSS/SVG-style robot illustration
- `script.js` — routing, calendar, English/Hindi, voice, upload modal and interactions

## What is fixed
- All sidebar tabs now switch to real dashboard views instead of only showing a toast.
- Calendar has working previous/next month controls, Today control and clickable dates.
- Robot is a clean CSS-built vector-style illustration, so it stays sharp at every screen size and does not depend on a missing image.
- English/Hindi switches the dashboard and internal views.
- Voice playback uses browser Speech Synthesis.
- Voice input uses Web Speech API where the browser supports it.
- Upload modal accepts PDF/JPG/PNG/WEBP files locally.
- Appointment, records, summary, help, tips and settings views have working demo interactions.
- Mobile sidebar works.

## Important
This is a frontend prototype. It does not yet connect to:
- real authentication
- database
- AI/LLM backend
- medical OCR backend
- ABDM/FHIR APIs
- hospital HIS/EMR

Those can be connected later without replacing the UI structure.

## Git
After extracting:
```bash
git add index.html style.css script.js README.md
git commit -m "Build MediKiosk patient dashboard"
git push
```
