import os
from typing import Dict, List
from dotenv import load_dotenv
from execution.browser_agent import get_llm
from langchain_core.messages import HumanMessage, SystemMessage

from config.prompts import ANSWER_AGENT_PROMPT

load_dotenv()

class AnswerAgent:
    def __init__(self):
        self.llm = get_llm(model_name="anthropic/claude-3.5-sonnet")

    def generate_application_package(self, job_details: Dict, context: List[str]) -> Dict:
        """
        Generates cover letter and answers to job-specific questions.
        """
        context_str = "\n".join(context)
        prompt = ANSWER_AGENT_PROMPT.format(
            job_description=job_details.get('description', 'N/A'),
            personal_context=context_str,
            title=job_details.get('title'),
            company=job_details.get('company')
        )
        
        messages = [
            SystemMessage(content="You are a professional hiring consultant."),
            HumanMessage(content=prompt)
        ]
        
        response = self.llm.invoke(messages)
        # In a real implementation, we'd parse this into a Dict
        return {
            "cover_letter": response.content,
            "answers": {},
            "raw_response": response.content
        }

if __name__ == "__main__":
    agent = AnswerAgent()
    # pkg = agent.generate_application_package({"title": "Python Dev"}, ["Experienced in LangGraph"])
    # print(pkg)
