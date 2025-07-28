from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, START
from langgraph_supervisor import create_supervisor
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.prebuilt import create_react_agent
from langchain_core.tools import tool # Import tool decorator
from dotenv import load_dotenv
import os

load_dotenv()

# Define your tools if sub-agents are ReAct agents
@tool
def get_liabilities_assets_tool(month: str, year: int, accounting_software: str) -> str:
    """Retrieves total liabilities and assets for a given month and year from the specified accounting software."""
    # Placeholder for actual integration with accounting software
    print(f"Fetching liabilities and assets for {month} {year} from {accounting_software}...")
    return f"Fetched liabilities and assets successfully. Total liabilities: $10,000, Total assets: $15,000."

@tool
def ocr_invoice_tool(image_path: str) -> dict:
    """Performs OCR and data extraction on an invoice image."""
    # Placeholder for actual OCR service integration
    return {"invoice_number": "INV-2024-001", "total_amount": 150.75}

# Define your sub-agents (e.g., as ReAct agents)
# IMPORTANT: These need to be actual LangGraph apps or callables.
# For demonstration, let's create simple ReAct agents.

llm_for_agents = ChatGoogleGenerativeAI(model="gemini-2.5-flash-lite") # Or use the same model

accounting_supervisor = create_react_agent(
    model=llm_for_agents,
    tools=[get_liabilities_assets_tool],
    name="accounting_supervisor", # Name for internal use by supervisor
    prompt="You are an expert in accounting. Use the get_liabilities_assets_tool to retrieve financial data. Conclude when you have the answer."
)

communication_supervisor = create_react_agent(
    model=llm_for_agents,
    tools=[], # No specific tools for communication agent in this example
    name="communication_supervisor",
    prompt="You are a communication expert. You can summarize information or formulate responses clearly. Conclude when you have the response ready."
)

document_supervisor = create_react_agent(
    model=llm_for_agents,
    tools=[ocr_invoice_tool],
    name="document_supervisor",
    prompt="You are an expert in document processing and OCR. Use the ocr_invoice_tool to extract data from images. Conclude when you have extracted the data."
)


# The supervisor's LLM
supervisor_llm = ChatGoogleGenerativeAI(model="gemini-2.5-flash-lite")

# Create the supervisor workflow
workflow = create_supervisor(
    agents=[accounting_supervisor, communication_supervisor, document_supervisor],
    model=supervisor_llm, # This is the LLM for the supervisor itself
    supervisor_name="Business Copilot Supervisor",
    prompt="You are the supervisor for a business copilot system. Your task is to manage sub-agents that handle accounting, communication, and document processing. Direct messages to the appropriate sub-agent based on their expertise.",
    # Pass a Pydantic model for state if you want a custom state definition for the supervisor
    # However, for a basic message passing supervisor, you often don't need a custom StateGraph here.
    # The default state in create_supervisor is usually { 'messages': List[Tuple[str, str]] }
)

app = workflow.compile()

result = app.invoke({
    "messages": [
        {
            "role": "user",
            "content": "Give me the total liabilities and assets for the month of January 2024 using QuickBooks."
        }
    ]
})

print(result)