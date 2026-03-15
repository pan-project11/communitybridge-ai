import json, asyncio, base64, os
from typing import AsyncGenerator
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types
from agents.orchestrator import root_agent

async def community_stream(user_request, mode="help", language="English", location="our community", image_needed=True):
    def evt(t, k, c):
        return f"data: {json.dumps({'type': t, 'key': k, 'content': c})}\n\n"
    try:
        session_service = InMemorySessionService()
        runner = Runner(agent=root_agent, app_name="communitybridge", session_service=session_service)
        session = await session_service.create_session(app_name="communitybridge", user_id="user", state={"user_request": user_request, "mode": mode, "language": language, "location": location})
        yield evt("status", "thinking", "Analyzing your community request...")
        message = types.Content(role="user", parts=[types.Part(text=f"{user_request}\nMode: {mode}\nLocation: {location}")])
        results = {}
        async for event in runner.run_async(user_id="user", session_id=session.id, new_message=message):
            if not hasattr(event, 'author') or not event.content or not event.content.parts:
                continue
            try:
                text = event.content.parts[0].text
                if not text:
                    continue
                data = json.loads(text)
                results[event.author] = data
                status_map = {"needs_agent": ("analysis_done", "Request analyzed!"), "request_agent": ("content_done", "Content created!"), "matching_agent": ("matching_done", "Volunteers matched!"), "event_agent": ("event_done", "Event details ready!"), "outreach_agent": ("outreach_done", "Social posts ready!")}
                if event.author in status_map:
                    k, m = status_map[event.author]
                    yield evt("status", k, m)
            except Exception:
                continue
        analysis = results.get("needs_agent", {})
        content = results.get("request_agent", {})
        matching = results.get("matching_agent", {})
        event_data = results.get("event_agent", {})
        outreach = results.get("outreach_agent", {})
        if analysis:
            yield evt("json", "analysis", analysis)
            await asyncio.sleep(0.05)
        if content:
            yield evt("json", "content", content)
            await asyncio.sleep(0.05)
        if matching:
            yield evt("json", "matching", matching)
            await asyncio.sleep(0.05)
        if event_data:
            yield evt("json", "event", event_data)
            await asyncio.sleep(0.05)
        if image_needed and content.get("image_prompt"):
            try:
                import requests as req
                import google.auth, google.auth.transport.requests
                credentials, _ = google.auth.default()
                auth_req = google.auth.transport.requests.Request()
                credentials.refresh(auth_req)
                token = credentials.token
                url = "https://us-central1-aiplatform.googleapis.com/v1/projects/gen-lang-client-0134408223/locations/us-central1/publishers/google/models/imagen-3.0-generate-001:predict"
                payload = {"instances": [{"prompt": content["image_prompt"] + ", warm community illustration, diverse neighbors"}], "parameters": {"sampleCount": 1, "aspectRatio": "1:1"}}
                headers = {"Authorization": f"Bearer {token}", "Content-Type": "application/json"}
                resp = req.post(url, json=payload, headers=headers)
                result = resp.json()
                predictions = result.get("predictions", [])
                if predictions:
                    b64 = predictions[0].get("bytesBase64Encoded")
                    if b64:
                        from utils.gcs import upload_to_gcs
                        img_bytes = base64.b64decode(b64)
                        gcs_url = await upload_to_gcs(img_bytes, "image/png", prefix="flyers")
                        yield evt("image", "flyer", gcs_url)
            except Exception:
                pass
        if event_data.get("tts_announcement"):
            try:
                from google.cloud import texttospeech
                from utils.gcs import upload_to_gcs
                tts = texttospeech.TextToSpeechClient()
                tts_resp = tts.synthesize_speech(input=texttospeech.SynthesisInput(text=event_data["tts_announcement"][:500]), voice=texttospeech.VoiceSelectionParams(language_code="en-US", name="en-US-Journey-F"), audio_config=texttospeech.AudioConfig(audio_encoding=texttospeech.AudioEncoding.MP3))
                audio_url = await upload_to_gcs(tts_resp.audio_content, "audio/mpeg", prefix="announcements")
                yield evt("audio", "announcement", audio_url)
            except Exception:
                pass
        if outreach:
            yield evt("json", "outreach", outreach)
        yield 'data: {"type":"done"}\n\n'
    except Exception as e:
        import traceback
        yield f"data: {json.dumps({'type': 'error', 'content': str(e) + ' | ' + traceback.format_exc()})}\n\n"
