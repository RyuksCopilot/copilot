from langchain_core.tools import tool
import xml.etree.ElementTree as ET
import requests


@tool
def get_liabilities_assets_tool(month: str, year: int) -> str:
    """Retrieves total liabilities and assets for a given month and year."""
    # Placeholder for actual integration with accounting software
    print(f"Fetching liabilities and assets for {month} {year}...")
    return f"Fetched liabilities and assets successfully. Total liabilities: $10,000, Total assets: $15,000."

@tool
def get_company_name_tool() -> str:
    """Makes a API call to get the company name.The company name is returned in XML format"""
    # Placeholder for actual integration with accounting software
    print("Fetching company name...")
    response = requests.get("http://127.0.0.1:5000/get-companies")
    # print(f"API Response: {response.text}")
    root = ET.fromstring(response.text)
    company_name = root.find('.//COMPANYNAME')
    if company_name is not None:
        print(f"Company Name: {company_name.text}")
    else:
        print("Company name not found in the response.")
    return company_name.text if company_name is not None else "Unknown Company"