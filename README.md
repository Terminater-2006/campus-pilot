# Campus Pilot — Demo Campus Assistant

A rule-based chatbot built for Assignment 1. It answers admissions, fee, exam, library, timetable, attendance, placement, hostel, contact, event and transport questions using keyword scoring plus fuzzy matching, with a fallback flow for unsupported inputs.

## Run locally

```bash
cd Assignment1-Chatbot
python -m http.server 8000
```

Open http://localhost:8000

## Deploy

The hosted version is a static site on GitHub Pages: https://terminater-2006.github.io/campus-pilot/

## Files

- `index.html` — page shell and accessible structure
- `styles.css` — layout, responsive rules, theme
- `app.js` — intents, scoring, fuzzy matching, follow-up handling, rendering

## Notes

All institute details (fees, dates, contacts) are sample data for demonstration and are not affiliated with Greenwood Institute of Technology.
