import json, os
from google.adk.agents import BaseAgent
from google.adk.events import Event
from google.adk.agents.invocation_context import InvocationContext
from google import genai
from google.genai import types
from typing import AsyncGenerator

client = genai.Client(api_key=os.environ.get("GOOGLE_API_KEY"))

class NeedsAgent(BaseAgent):
    async def _run_async_impl(self, ctx, **kwargs):
        request = ctx.session.state.get("user_request", "")
        mode = ctx.session.state.get("mode", "help")
        language = ctx.session.state.get("language", "English")
        location = ctx.session.state.get("location", "our community")

        response = await client.aio.models.generate_content(
            model="gemini-3-flash-preview",
            contents=f"""You are a community support coordinator.
Analyze this community request and extract key information.
Mode: {mode} (help_request, event, or volunteer)
Request: {request}
Location: {location}
Language for output: {language}

Return ONLY valid JSON:
{{"request_type":"help_request|event|volunteer","urgency":"urgent|normal|low","category":"elderly|childcare|groceries|transport|medical|event|skills|other","summary":"one line summary","key_needs":["need1","need2","need3"],"suggested_helpers":"who can help","time_sensitive":true,"estimated_helpers_needed":2,"community_impact":"brief impact statement"}}"""
        )
        text = response.text.strip()
        if "```" in text:
            text = text.split("```json")[-1].split("```")[0].strip()
        try:
            analysis = json.loads(text)
        except Exception:
            analysis = {"request_type": mode, "urgency": "normal", "category": "other", "summary": request[:100], "key_needs": [request], "suggested_helpers": "Community volunteers", "time_sensitive": False, "estimated_helpers_needed": 2, "community_impact": "Strengthens community bonds"}
        ctx.session.state["analysis"] = analysis
        yield Event(author=self.name, content=types.Content(role="model", parts=[types.Part(text=json.dumps(analysis))]))

needs_agent = NeedsAgent(name="needs_agent", description="Analyzes community needs")
