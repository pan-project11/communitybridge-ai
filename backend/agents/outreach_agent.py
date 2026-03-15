import json, os
from google.adk.agents import BaseAgent
from google.adk.events import Event
from google.adk.agents.invocation_context import InvocationContext
from google import genai
from google.genai import types
from typing import AsyncGenerator

client = genai.Client(api_key=os.environ.get("GOOGLE_API_KEY"))

class OutreachAgent(BaseAgent):
    async def _run_async_impl(self, ctx, **kwargs):
        request = ctx.session.state.get("user_request", "")
        content_raw = ctx.session.state.get("content", {})
        content = json.loads(content_raw) if isinstance(content_raw, str) else content_raw
        language = ctx.session.state.get("language", "English")
        lang_note = f"Write ALL text in {language} only." if language != "English" else ""

        response = await client.aio.models.generate_content(
            model="gemini-3-flash-preview",
            contents=f"""You are a community outreach specialist.
{lang_note}
Create social media and messaging posts for: {request}
Title: {content.get('title','')}
Appeal: {content.get('appeal','')}

Return ONLY valid JSON:
{{"whatsapp":"warm WhatsApp message in {language} with emojis","facebook":"Facebook community post in {language}","nextdoor":"Nextdoor neighborhood post in {language}","instagram":"Instagram caption with emojis in {language}","sms":"short SMS under 160 chars in {language}","email_subject":"email subject line in {language}","email_body":"brief email in {language}","hashtags":["tag1","tag2","tag3","tag4","tag5"]}}"""
        )
        text = response.text.strip()
        if "```" in text:
            text = text.split("```json")[-1].split("```")[0].strip()
        try:
            outreach = json.loads(text)
        except Exception:
            outreach = {"whatsapp":f"👋 Hi neighbours! {content.get('appeal',request)} Can you help? 🙏","facebook":f"Community Support Needed: {content.get('title','')}. {content.get('appeal','')}","nextdoor":f"Neighbour needs help: {content.get('title','')}. {content.get('details','')}","instagram":f"🏘️ Community love! {content.get('appeal','')} ❤️","sms":f"Community alert: {content.get('title','')}. Please help if you can!","email_subject":f"Community Support: {content.get('title','')}","email_body":f"Dear neighbour,\n\n{content.get('details','')}\n\n{content.get('call_to_action','')}","hashtags":["CommunitySupport","NeighboursHelp","TogetherWeAreStronger","CommunityLove","HelpingHands"]}
        ctx.session.state["outreach"] = outreach
        yield Event(author=self.name, content=types.Content(role="model", parts=[types.Part(text=json.dumps(outreach))]))

outreach_agent = OutreachAgent(name="outreach_agent", description="Social media outreach")
