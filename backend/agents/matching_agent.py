import json, os
from google.adk.agents import BaseAgent
from google.adk.events import Event
from google.adk.agents.invocation_context import InvocationContext
from google import genai
from google.genai import types
from typing import AsyncGenerator

client = genai.Client(api_key=os.environ.get("GOOGLE_API_KEY"))

class MatchingAgent(BaseAgent):
    async def _run_async_impl(self, ctx, **kwargs):
        request = ctx.session.state.get("user_request", "")
        analysis_raw = ctx.session.state.get("analysis", {})
        analysis = json.loads(analysis_raw) if isinstance(analysis_raw, str) else analysis_raw
        language = ctx.session.state.get("language", "English")
        lang_note = f"Write ALL text in {language} only." if language != "English" else ""

        response = await client.aio.models.generate_content(
            model="gemini-3-flash-preview",
            contents=f"""You are a volunteer coordinator.
{lang_note}
Create volunteer matching details for: {request}
Category: {analysis.get('category','other')}
Urgency: {analysis.get('urgency','normal')}

Return ONLY valid JSON:
{{"volunteer_roles":[{{"role":"role title","skills":"skills needed","time_commitment":"e.g. 2 hours","count_needed":1}}],"ideal_volunteer":"description of ideal helper","how_to_help":["step1","step2","step3"],"recognition":"how volunteers will be thanked","coordination_tip":"practical coordination advice","skills_needed":["skill1","skill2","skill3"]}}"""
        )
        text = response.text.strip()
        if "```" in text:
            text = text.split("```json")[-1].split("```")[0].strip()
        try:
            matching = json.loads(text)
        except Exception:
            matching = {"volunteer_roles":[{"role":"Community Helper","skills":"Caring and reliable","time_commitment":"1-2 hours","count_needed":2}],"ideal_volunteer":"Kind neighbor with spare time","how_to_help":["Respond to this post","Contact coordinator","Show up at agreed time"],"recognition":"Community appreciation post","coordination_tip":"Use WhatsApp group for updates","skills_needed":["Reliability","Kindness","Local knowledge"]}
        ctx.session.state["matching"] = matching
        yield Event(author=self.name, content=types.Content(role="model", parts=[types.Part(text=json.dumps(matching))]))

matching_agent = MatchingAgent(name="matching_agent", description="Volunteer matching")
