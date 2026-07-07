Workflow MCP for stage-addressable local development assistance.

The server currently exposes two independent tools:

- `delegate_plan`: delegate planning to Claude or Codex without implementing code.
- `review_changes`: review a selected git diff with Claude or Codex, with optional host-provided context.

The MCP server identity is `workflow-mcp`. The repository directory can remain
`code-review-mcp` while the project evolves.
