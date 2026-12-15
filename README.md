# SAP Business Partner MCP Server (read-only)

A small MCP server in one Python file (`sap_bp_mcp.py`) that reads business partner data from SAP
through the OData API `API_BUSINESS_PARTNER`. It only sends **GET** requests, so it cannot
create, change or delete anything in SAP.

## Tools

| Tool | What it does |
|---|---|
| `get_business_partner` | Read one business partner, with addresses and roles by default |
| `search_business_partners` | Find business partners by name |
| `query_entity_set` | Read any `A_...` entity set with filter, select, expand, orderby, top and skip |
| `get_customer` | Read a customer with its company code and sales area data |
| `get_supplier` | Read a supplier with its company code and purchasing org data |

## 1. Install

You need Python 3.10 or newer.

```powershell
pip install "mcp>=2.3" httpx
```

## 2. Settings (environment variables)

| Variable | Required | Example |
|---|---|---|
| `SAP_BASE_URL` | yes | `https://my-s4-host:44300` |
| `SAP_USERNAME` | for basic auth | `MCP_READER` |
| `SAP_PASSWORD` | for basic auth | `********` |
| `SAP_CLIENT` | no | `100` |
| `SAP_API_KEY` | no | API key, for example for the SAP API sandbox |
| `SAP_VERIFY_TLS` | no | `true` (default), `false`, or the path to a CA `.pem` file |

## 3. Configure opencode

Add this to `opencode.json`. Use `C:\Users\<you>\.config\opencode\opencode.json` for all projects,
or put `opencode.json` in a project folder for that project only. The `"mcp"` key goes at the top level
of the file.

```json
{
  "$schema": "https://opencode.ai/config.json",
  "mcp": {
    "sap-business-partner": {
      "type": "local",
      "command": ["python", "C:\\path\\to\\sap_bp_mcp.py"],
      "enabled": true,
      "environment": {
        "SAP_BASE_URL": "https://my-s4-host:44300",
        "SAP_USERNAME": "your-user",
        "SAP_PASSWORD": "your-password",
        "SAP_CLIENT": "100"
      }
    }
  }
}
```

Restart opencode, then ask for example: *"Show business partner 17100001"*.

Don't commit real passwords. Keep `opencode.json` with your credentials outside this repository.

## 4. Run it by hand (optional)

```powershell
$env:SAP_BASE_URL = "https://my-s4-host:44300"
$env:SAP_USERNAME = "your-user"
$env:SAP_PASSWORD = "your-password"
python sap_bp_mcp.py
```

The server then waits quietly for an MCP client on stdin/stdout. Press `Ctrl+C` to stop it.
