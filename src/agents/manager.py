from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, START
from langgraph_supervisor import create_supervisor
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.prebuilt import create_react_agent
from langchain_core.tools import tool # Import tool decorator
from dotenv import load_dotenv
import os

# from tally_erp.tools import get_liabilities_assets_tool,get_company_name_tool  # Import the tool from your agents module
from tally_erp.agent import tally_erp_agent
from prompts import accounting_supervisor_agent_prompt,supervisor_prompt  # Import the prompt for the supervisor agent
llm_model = "gemini-2.5-flash-lite"  # Import the LLM model constant


@tool
def ocr_invoice_tool(image_path: str) -> dict:
    """Performs OCR and data extraction on an invoice image."""
    # Placeholder for actual OCR service integration
    return {"invoice_number": "INV-2024-001", "total_amount": 150.75}

llm_for_agents = ChatGoogleGenerativeAI(model=llm_model)

# Define the ReAct agent for liabilities/assets

# tally_erp_agent = create_react_agent(
#     model=llm_for_agents,
#     tools=[get_liabilities_assets_tool,get_company_name_tool],
#     name="tally_erp_agent",
#     prompt=tally_erp_agent_prompt
# )

# Define other ReAct agents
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
supervisor_llm = ChatGoogleGenerativeAI(model=llm_model)



accounting_supervisor_app = create_supervisor(
    agents=[tally_erp_agent],  # Here, get_liabilities_assets_agent is the sub-agent
    model=llm_for_agents,  # LLM for the accounting supervisor to decide routing
    supervisor_name="Accounting Supervisor",
    prompt=accounting_supervisor_agent_prompt,
).compile(name="accounting_supervisor")



# Create the main Business Copilot Supervisor workflow
workflow = create_supervisor(
    agents=[
        tally_erp_agent, # Use the compiled accounting_supervisor_app here
        communication_supervisor,
        document_supervisor
    ],
    model=supervisor_llm, # This is the LLM for the main supervisor itself
    supervisor_name="Business Copilot Supervisor",
    prompt=supervisor_prompt
)

app = workflow.compile()
# app.get_graph().draw_mermaid_png(output_file_path="business_copilot_supervisor_graph.png")

# --- Invocation ---
result = app.invoke({
    "messages": [
        {
            "role": "user",
            "content": """Create a ledger with the following details:
            - Name: RD Dwivedi
            - Group: Sundry Debtors
            - Billwise: Yes
            - Party: Yes
            - Bank: No
            Software used is Tally ERP.
            """}
        # {"role": "user",
        #  "content":"Fetch me the company name from Tally ERP."},
    ]
})

print("\nInvocation Result:")
print(result)