"""Simple read-only (GET only) MCP server for the SAP OData API API_BUSINESS_PARTNER.

Install:   pip install "mcp>=2.3" httpx
Configure: set these environment variables (e.g. in your MCP client config):
    SAP_BASE_URL     e.g. https://my-s4.example.com:44300     (required)
    SAP_USERNAME     SAP user                                  (basic auth)
    SAP_PASSWORD     SAP password                              (basic auth)
    SAP_CLIENT       SAP client, e.g. 100                      (optional)
    SAP_API_KEY      API key header, e.g. for the SAP sandbox  (optional)
    SAP_VERIFY_TLS   true/false, or a path to a CA .pem file   (optional, default true)
Run:       python sap_bp_mcp.py
"""

import os
from urllib.parse import quote

import httpx
from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

BASE_URL = os.environ["SAP_BASE_URL"].rstrip("/")
SERVICE_URL = f"{BASE_URL}/sap/opu/odata/sap/API_BUSINESS_PARTNER"
USERNAME = os.getenv("SAP_USERNAME")
PASSWORD = os.getenv("SAP_PASSWORD")
SAP_CLIENT = os.getenv("SAP_CLIENT")
API_KEY = os.getenv("SAP_API_KEY")
_tls = os.getenv("SAP_VERIFY_TLS", "true")
VERIFY_TLS = _tls if _tls.endswith(".pem") else _tls.lower() != "false"
MAX_TOP = 100

mcp = MCPServer("sap-business-partner")


async def sap_get(path: str, params: dict | None = None) -> dict:
    """Send a GET request to API_BUSINESS_PARTNER and return the JSON result."""
    query = {"$format": "json"}
    if SAP_CLIENT:
        query["sap-client"] = SAP_CLIENT
    query.update({k: v for k, v in (params or {}).items() if v not in (None, "")})
    url = f"{SERVICE_URL}/{path}?" + "&".join(
        f"{k}={quote(str(v), safe=chr(39) + '(),$:/')}" for k, v in query.items()
    )
    headers = {"Accept": "application/json"}
    if API_KEY:
        headers["APIKey"] = API_KEY
    auth = (USERNAME, PASSWORD) if USERNAME else None

    async with httpx.AsyncClient(auth=auth, verify=VERIFY_TLS, timeout=30) as client:
        response = await client.get(url, headers=headers)  # GET only, never anything else
    if response.status_code >= 400:
        raise ToolError(f"SAP returned HTTP {response.status_code}: {response.text[:500]}")
    data = response.json().get("d", {})
    return {"results": data["results"]} if "results" in data else data


def key(value: str) -> str:
    """Format a string key for the URL, e.g. 17100001 -> ('17100001')."""
    return "('" + str(value).replace("'", "''") + "')"


@mcp.tool()
async def get_business_partner(business_partner: str, expand: str = "to_BusinessPartnerAddress,to_BusinessPartnerRole") -> dict:
    """Read one business partner by number. `expand` lists related data, e.g.
    to_BusinessPartnerAddress, to_BusinessPartnerRole, to_BusinessPartnerBank, to_Customer, to_Supplier."""
    return await sap_get(f"A_BusinessPartner{key(business_partner)}", {"$expand": expand})


@mcp.tool()
async def search_business_partners(name: str, top: int = 20) -> dict:
    """Find business partners whose full name contains `name` (case-sensitive in SAP)."""
    name = name.replace("'", "''")
    return await sap_get("A_BusinessPartner", {
        "$filter": f"substringof('{name}',BusinessPartnerFullName)",
        "$select": "BusinessPartner,BusinessPartnerFullName,BusinessPartnerCategory,CreationDate",
        "$top": min(top, MAX_TOP),
    })


@mcp.tool()
async def query_entity_set(entity_set: str, filter: str = "", select: str = "", expand: str = "",
                           orderby: str = "", top: int = 20, skip: int = 0) -> dict:
    """Read any API_BUSINESS_PARTNER entity set with OData options. Examples of entity sets:
    A_BusinessPartner, A_BusinessPartnerAddress, A_BusinessPartnerRole, A_BusinessPartnerBank,
    A_Customer, A_CustomerSalesArea, A_Supplier, A_SupplierCompany.
    Example filter: "BusinessPartnerCategory eq '2'"."""
    if not entity_set.startswith("A_") or not entity_set.replace("_", "").isalnum():
        raise ToolError("entity_set must be a name like A_BusinessPartner")
    return await sap_get(entity_set, {
        "$filter": filter, "$select": select, "$expand": expand, "$orderby": orderby,
        "$top": min(top, MAX_TOP), "$skip": skip or None,
    })


@mcp.tool()
async def get_customer(customer: str) -> dict:
    """Read a customer with its company code and sales area data."""
    return await sap_get(f"A_Customer{key(customer)}", {"$expand": "to_CustomerCompany,to_CustomerSalesArea"})


@mcp.tool()
async def get_supplier(supplier: str) -> dict:
    """Read a supplier with its company code and purchasing organization data."""
    return await sap_get(f"A_Supplier{key(supplier)}", {"$expand": "to_SupplierCompany,to_SupplierPurchasingOrg"})


if __name__ == "__main__":
    mcp.run()  # stdio, for Claude Desktop / Claude Code / opencode
