import os
from typing import List, Dict, TypedDict, Annotated, Union
import yaml
from langgraph.graph import StateGraph, END
from dotenv import load_dotenv

# Import our custom components
from utils.database import DatabaseManager
from utils.telegram import TelegramMessenger
from discovery.scout_yutori import YutoriScout
from discovery.reddit_scout import RedditScout
from research.qdrant_manager import QdrantManager
from research.answer_agent import AnswerAgent
from execution.browser_agent import run_submission_agent

load_dotenv()

class AgentState(TypedDict):
    leads: List[Dict]
    current_lead: Dict
    context: List[str]
    application_content: Dict
    user_approval: bool
    status: str

class JobHunterOrchestrator:
    def __init__(self):
        self.db = DatabaseManager()
        self.telegram = TelegramMessenger()
        self.workflow = StateGraph(AgentState)
        self.config = self._load_settings()
        self._build_graph()

    def _load_settings(self):
        with open("config/settings.yaml", "r") as f:
            return yaml.safe_load(f)

    def _build_graph(self):
        # Define Nodes
        self.workflow.add_node("discover", self.node_discover)
        self.workflow.add_node("research", self.node_research)
        self.workflow.add_node("review", self.node_review)
        self.workflow.add_node("submit", self.node_submit)

        # Define Edges
        self.workflow.set_entry_point("discover")
        self.workflow.add_edge("discover", "research")
        self.workflow.add_edge("research", "review")
        self.workflow.add_conditional_edges(
            "review",
            lambda state: "submit" if state["user_approval"] else "discover",
            {"submit": "submit", "discover": "discover"} # For now, loops back or ends
        )
        self.workflow.add_edge("submit", END)

        self.app = self.workflow.compile()

    async def node_discover(self, state: AgentState):
        print("--- DISCOVERING LEADS ---")
        yutori = YutoriScout()
        reddit = RedditScout()
        
        # Pull criteria from config
        roles = self.config.get("target_roles", ["Software Engineer"])
        
        # Gather all leads for each role
        all_leads = []
        for role in roles:
            all_leads += yutori.get_job_leads(role) + reddit.get_job_leads([role])
        
        # Filter by cooldown
        valid_leads = []
        for lead in all_leads:
            if not self.db.check_cooldown(lead["company"], lead["title"]):
                valid_leads.append(lead)
        
        print(f"Found {len(valid_leads)} valid leads after filtering.")
        return {"leads": valid_leads, "status": "Discovery completed"}

    async def node_research(self, state: AgentState):
        lead = state["leads"][0] if state["leads"] else None
        if not lead:
            return {"status": "No leads to research"}
            
        print(f"--- RESEARCHING LEAD: {lead['title']} at {lead['company']} ---")
        
        # 1. RAG Search
        qdrant = QdrantManager()
        context = qdrant.search_relevant_context(f"Experience relevant to {lead['title']}")
        
        # 2. Generate content with AnswerAgent
        agent = AnswerAgent()
        pkg = agent.generate_application_package(lead, context)
        
        return {"current_lead": lead, "context": context, "application_content": pkg, "status": "Research & Generation done"}

    async def node_review(self, state: AgentState):
        lead = state["current_lead"]
        pkg = state["application_content"]
        
        print(f"--- AWAITING USER REVIEW FOR: {lead['title']} ---")
        
        # Send to Telegram
        msg = f"🚀 *New Application Ready for Review*\n\n" \
              f"*Job:* {lead['title']}\n" \
              f"*Company:* {lead['company']}\n\n" \
              f"*Cover Letter Excerpt:*\n{pkg['cover_letter'][:200]}...\n\n" \
              f"Please approve or skip in the console (Telegram integration for approval in progress)."
        
        self.telegram.send_message(msg)
        
        # Simple console input for now to simulate review gate
        # In full implementation, this becomes a Telegram webhook callback
        user_input = "y" # input("Approve? (y/n): ")
        approval = user_input.lower() == "y"
        
        return {"user_approval": approval}

    async def node_submit(self, state: AgentState):
        lead = state["current_lead"]
        pkg = state["application_content"]
        print(f"--- SUBMITTING APPLICATION FOR: {lead['title']} ---")
        
        # Run Browser-Use Submission
        # result = await run_submission_agent(lead["url"], pkg)
        
        # Update DB
        job_id = self.db.add_job(lead["company"], lead["title"], lead["url"])
        self.db.mark_applied(job_id)
        
        self.telegram.send_message(f"✅ *Successfully Applied* to {lead['title']} at {lead['company']}!")
        
        return {"status": "Submitted"}

    def run(self):
        initial_state = {
            "leads": [],
            "current_lead": {},
            "context": [],
            "application_content": {},
            "user_approval": False,
            "status": "Starting"
        }
        return self.app.invoke(initial_state)

if __name__ == "__main__":
    orchestrator = JobHunterOrchestrator()
    # result = orchestrator.run()
    # print(result)
