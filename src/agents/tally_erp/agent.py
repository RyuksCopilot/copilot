from langgraph.prebuilt import create_react_agent
from tally_erp.agent_prompt import tally_erp_agent_prompt
from tally_erp.tools import get_liabilities_assets_tool, get_company_name_tool,create_ledger_entry_tool
from tally_erp.agent_config import llm_model
from langchain_google_genai import ChatGoogleGenerativeAI
from dotenv import load_dotenv
import os
load_dotenv()
llm_for_agents = ChatGoogleGenerativeAI(model=llm_model)
tally_erp_agent = create_react_agent(
    model=llm_for_agents,
    tools=[get_liabilities_assets_tool,get_company_name_tool,create_ledger_entry_tool],
    name="tally_erp_agent",
    prompt=tally_erp_agent_prompt
)