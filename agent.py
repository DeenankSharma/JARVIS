import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain.agents import create_tool_calling_agent, AgentExecutor

# Load environmental variables (.env)
load_dotenv()

# Verify that Groq API key is configured
api_key = os.getenv("GROQ_API_KEY")
if not api_key:
    print("[WARNING] GROQ_API_KEY is not set in the environment or .env file.")
    print("Please set your GROQ_API_KEY to enable AI interaction.")

# Import JARVIS tools
from tools.file_automation import file_writer_tool
from tools.google_search import google_search_tool
from tools.spotify_control import spotify_control_tool
from tools.system_launcher import system_launcher_tool

# Aggregate tools list
JARVIS_TOOLS = [
    file_writer_tool,
    google_search_tool,
    spotify_control_tool,
    system_launcher_tool
]

def initialize_jarvis_agent():
    """Initializes and returns the LangChain Agent Executor for JARVIS."""
    if not api_key:
        raise ValueError(
            "GROQ_API_KEY is not set. Add it to your .env file."
        )

    # llama-3.3-70b-versatile is fast and strong for real-time voice interactions
    llm = ChatGroq(
        model="llama-3.3-70b-versatile",
        groq_api_key=api_key,
        temperature=0.4,
        max_retries=3,
        timeout=15
    )
    
    # Prompt optimized for a conversational voice assistant (brief, friendly, system-controller)
    system_prompt = (
        "You are JARVIS, an advanced local AI voice assistant. "
        "You speak with extreme intelligence, elegance, and wit, similar to Tony Stark's assistant. "
        "Keep your spoken responses highly concise, clear, and direct (typically 1-3 sentences) "
        "since your responses are spoken out loud. Avoid using excessive markdown, list indicators, "
        "bullet points, or asterisks unless explicitly reading out structured data. "
        "You have full access to tools for web search, Spotify control, file writing (notepad), "
        "and system launching. Be proactive, polite, and helpful."
    )
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", system_prompt),
        MessagesPlaceholder(variable_name="chat_history"),
        ("human", "{input}"),
        MessagesPlaceholder(variable_name="agent_scratchpad")
    ])
    
    # Create the modern Tool Calling Agent
    agent = create_tool_calling_agent(llm, JARVIS_TOOLS, prompt)
    
    # Agent Executor orchestrates the tools and reasoning loop
    agent_executor = AgentExecutor(
        agent=agent,
        tools=JARVIS_TOOLS,
        verbose=True,
        max_iterations=5, # Guardrail: prevent infinite reasoning loops
        handle_parsing_errors=True
    )
    
    return agent_executor
