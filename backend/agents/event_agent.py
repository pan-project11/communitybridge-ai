import json, os
from google.adk.agents import BaseAgent
from google.adk.events import Event
from google.adk.agents.invocation_context import InvocationContext
from google import genai
from google.genai import types
from typing import AsyncGenerator

client = genai.Client(api_key=os.environ.get("GOOGLE_API_KEY"))

class EventAgent(BaseAgent):
    async def _run_async_impl(self, ctx, **kwargs):
        request = ctx.session.state.get("user_request", "")
        content_raw = ctx.session.state.get("content", {})
        content = json.loads(content_raw) if isinstance(content_raw, str) else content_raw
        language = ctx.session.state.get("language", "English")
        location = ctx.session.state.get("location", "our community")
        lang_note = f"Write ALL text in {language} only." if language != "English" else ""

        response = await client.aio.models.generate_content(
            model="gemini-3-flash-preview",
            contents=f"""You are a community event organizer.
{lang_note}
Create event and announcement details for: {request}
Location: {location}
Title: {content.get('title','')}

Return ONLY valid JSON:
{{"event_name":"official event name in {language}","tagline":"catchy event tagline in {language}","schedule":[{{"time":"e.g. 9:00 AM","activity":"activity description"}}],"what_to_bring":["item1","item2"],"what_to_expect":"2 sentence description in {language}","organizer_tips":["tip1","tip2","tip3"],"follow_up":"post-event follow up plan in {language}","flyer_headline":"bold headline for flyer in {language}","tts_announcement":"60 second spoken announcement script in {language}"}}"""
        )
        text = response.text.strip()
        if "```" in text:
            text = text.split("```json")[-1].split("```")[0].strip()
        try:
            event = json.loads(text)
        except Exception:
            event = {"event_name": content.get('title','Community Event'), "tagline": "Together we are stronger", "schedule": [{"time":"10:00 AM","activity":"Welcome and introductions"},{"time":"11:00 AM","activity":"Main activity"},{"time":"12:00 PM","activity":"Wrap up"}], "what_to_bring":["Yourself","Good spirit"], "what_to_expect":"A warm community gathering where neighbors connect and support each other.", "organizer_tips":["Send reminders 24h before","Have a signup sheet","Take photos to share"], "follow_up":"Share photos and thank volunteers after the event", "flyer_headline":content.get('title','Join Us!'), "tts_announcement":f"Attention community members. {content.get('appeal','We need your help.')} Please join us and make a difference."}
        ctx.session.state["event"] = event
        yield Event(author=self.name, content=types.Content(role="model", parts=[types.Part(text=json.dumps(event))]))

event_agent = EventAgent(name="event_agent", description="Event planning and announcements")
