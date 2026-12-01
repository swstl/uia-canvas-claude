# MCP Python SDK (v2.x)

- v2 renamed FastMCP: `from mcp.server import MCPServer`, `@server.tool()`, `server.run()` = stdio. Errors: raise `ToolError` from `mcp.server.mcpserver.exceptions`. (2026-12-01)
- v2 client models are snake_case: `tool.input_schema`, `result.is_error` (not inputSchema/isError). Test the server with `mcp.client.stdio.stdio_client` + `ClientSession`. (2026-12-01)
