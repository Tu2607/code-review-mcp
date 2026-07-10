Workflow MCP for stage-addressable local development assistance.

The server currently exposes three independent tools:

- `delegate_plan`: delegate planning to Claude or Codex without implementing code, writing the draft plan to a required repository-local `plan_path`.
- `revise_plan`: revise a repository-local draft plan file with Claude or Codex without implementing code, applying exact old/new replacements back to the same file.
- `review_changes`: review a selected git diff with Claude or Codex, with optional host-provided context.

The MCP server identity is `workflow-mcp`. The repository directory can remain
`code-review-mcp` while the project evolves.
