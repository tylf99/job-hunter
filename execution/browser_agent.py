import os
from langchain_openai import ChatOpenAI
from browser_use import Agent
from dotenv import load_dotenv

load_dotenv()

def get_llm(model_name: str = "anthropic/claude-3.5-sonnet"):
    """
    Returns an LLM instance configured for OpenRouter.
    Default is Claude 3.5 Sonnet.
    """
    return ChatOpenAI(
        model=model_name,
        openai_api_key=os.getenv("OPENROUTER_API_KEY"),
        openai_api_base="https://openrouter.ai/api/v1",
        default_headers={
            "HTTP-Referer": "https://github.com/browser-use/browser-use", # Optional but recommended
            "X-Title": "Job Hunter Bot",
        }
    )

async def run_submission_agent(job_url: str, application_content: Dict):
    """
    Uses browser-use to navigate to a job URL and fill out the application.
    """
    llm = get_llm()
    
    # We pass the generated content to the agent
    cover_letter = application_content.get("cover_letter", "")
    answers = application_content.get("answers", {})
    
    task = (
        f"1. Go to {job_url}\n"
        f"2. Look for the 'Apply' or 'Easy Apply' button and click it.\n"
        f"3. Fill out the application form with the following details:\n"
        f"   - Cover Letter: {cover_letter}\n"
        f"   - Custom Answers: {answers}\n"
        f"4. If there is a 'Submit' button, click it ONLY after everything is filled.\n"
        f"5. Report the final status (Success/Failure/Manual Action Required)."
    )
    
    agent = Agent(task=task, llm=llm)
    result = await agent.run()
    return result
