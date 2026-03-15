import json, os
from google.adk.agents import BaseAgent
from google.adk.events import Event
from google.adk.agents.invocation_context import InvocationContext
from google import genai
from google.genai import types
from typing import AsyncGenerator

client = genai.Client(api_key=os.environ.get("GOOGLE_API_KEY"))

class RequestAgent(BaseAgent):
    async def _run_async_impl(self, ctx, **kwargs):
        request = ctx.session.state.get("user_request", "")
        analysis_raw = ctx.session.state.get("analysis", {})
        analysis = json.loads(analysis_raw) if isinstance(analysis_raw, str) else analysis_raw
        language = ctx.session.state.get("language", "English")
        location = ctx.session.state.get("location", "our community")
        mode = ctx.session.state.get("mode", "help")
        lang_note = f"Write ALL text in {language} only." if language != "English" else ""

        response = await client.aio.models.generate_content(
            model="gemini-3-flash-preview",
            contents=f"""You are a compassionate community coordinator.
{lang_note}
Create warm, clear community content for:
Request: {request}
Type: {analysis.get('request_type', mode)}
Urgency: {analysis.get('urgency', 'normal')}
Category: {analysis.get('category', 'other')}
Location: {location}

Return ONLY valid JSON:
{{"title":"compelling title in {language}","appeal":"2-3 sentence heartfelt appeal in {language}","details":"full detailed description in {language}","call_to_action":"clear CTA in {language}","contact_info":"How to respond/help","urgency_message":"urgency note if needed in {language}","image_prompt":"detailed prompt for a warm community illustration (in English for image generation)"}}"""
        )
        text = response.text.strip()
        if "```" in text:
            text = text.split("```json")[-1].split("```")[0].strip()
        try:
            content = json.loads(text)
        except Exception:
            content = {"title": f"Community Support Needed", "appeal": f"Our community needs your help. {request}", "details": request, "call_to_action": "Please reach out if you can help!", "contact_info": "Contact your community coordinator", "urgency_message": "", "image_prompt": f"Warm community helping hands illustration, diverse neighbors, friendly neighborhood"}
        ctx.session.state["content"] = content
        yield Event(author=self.name, content=types.Content(role="model", parts=[types.Part(text=json.dumps(content))]))

request_agent = RequestAgent(name="request_agent", description="Creates community content")
