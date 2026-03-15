from google.adk.agents import SequentialAgent
from agents.needs_agent import needs_agent
from agents.request_agent import request_agent
from agents.matching_agent import matching_agent
from agents.event_agent import event_agent
from agents.outreach_agent import outreach_agent

root_agent = SequentialAgent(
    name="communitybridge_orchestrator",
    description="Community support coordination system",
    sub_agents=[needs_agent, request_agent, matching_agent, event_agent, outreach_agent]
)
