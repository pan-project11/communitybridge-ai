# CommunityBridge AI — Community Support Coordination Platform

🌐 **Live Demo:** https://communitybridge-ai.netlify.app

## What is CommunityBridge AI?
An AI-powered platform that helps communities coordinate help requests, organize events, and match volunteers — generating complete support packages instantly.

## 3 Modes
- 🆘 **Help Request** — elderly care, childcare, groceries, transport
- 📅 **Community Event** — announcements, schedules, volunteer roles
- 🤝 **Volunteer Coordination** — skill matching, role assignment

## How to Test
1. Go to **https://communitybridge-ai.netlify.app**
2. Select a mode (Help Request / Event / Volunteer)
3. Describe the situation e.g. `Elderly neighbor needs grocery help every Tuesday`
4. Select language (try Bahasa Melayu or Hindi!)
5. Enter your community location
6. Click **Generate Community Support**
7. Review: Community Alert → Analysis → Volunteers → Event → Flyer → Audio → Social Posts

## API Test
curl -X POST https://communitybridge-backend-632605595642.us-central1.run.app/generate \
  -H "Content-Type: application/json" \
  -d '{"user_request": "Elderly neighbor needs grocery help", "mode": "help", "language": "English", "location": "Maple Street"}'

## Tech Stack
- Google ADK SequentialAgent with 5 sub-agents
- Gemini 3 Flash, Imagen 3, Cloud TTS, Cloud Run, GCS
