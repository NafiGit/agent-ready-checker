"""Check whether a product surface is ready for an AI agent to use safely.

Three small checks, no dependencies:
1. Tool schemas: clear descriptions, typed fields, required fields defined.
2. Permission scopes: a read-only agent token cannot reach write tools.
3. Agent docs: an llms.txt style page that states limits and links full docs.
"""
import sys

TOOLS = {
    "search_orders": "orders:read",
    "get_invoice": "billing:read",
    "refund_order": "billing:write",
    "delete_account": "admin:write",
}


def check_tool(tool):
    problems = []
    if not tool.get("description") or len(tool["description"]) < 30:
        problems.append("description too short to guide the agent")
    props = tool["parameters"].get("properties", {})
    for name, spec in props.items():
        if "type" not in spec:
            problems.append(f"{name}: no type")
        if spec.get("type") == "string" and "enum" not in spec and "description" not in spec:
            problems.append(f"{name}: free text with no format hint")
    for req in tool["parameters"].get("required", []):
        if req not in props:
            problems.append(f"required field {req} is not defined")
    return problems


def allowed(tool, token_scopes):
    need = TOOLS.get(tool)
    if need is None:
        return False, "unknown tool"
    if need in token_scopes:
        return True, "ok"
    return False, f"needs {need}"


def lint_agent_doc(text):
    problems = []
    if not text.startswith("# "):
        problems.append("no title line")
    if "http" not in text:
        problems.append("no links to full docs")
    lowered = text.lower()
    for word in ["limit", "idempotency"]:
        if word not in lowered:
            problems.append(f"does not mention {word}")
    if len(text.split()) > 400:
        problems.append("too long for an agent to skim")
    return problems


SAMPLE_TOOL = {
    "name": "refund_order",
    "description": "Refund one paid order in full. Use only when the customer asked for a refund.",
    "parameters": {
        "type": "object",
        "properties": {
            "order_id": {"type": "string", "description": "The order id, like ord_1042"},
            "reason": {"type": "string", "enum": ["damaged", "wrong_item", "late"]},
        },
        "required": ["order_id", "reason"],
    },
}

SAMPLE_DOC = """# Acme Orders API
> Read and refund orders. Base URL https://api.acme.example/v1
## Tools
- [Search orders](https://acme.example/docs/search.md): filter by status
- [Refund an order](https://acme.example/docs/refund.md): needs billing:write
## Limits
- 60 requests a minute per token. Refunds need an idempotency key.
"""


def main():
    failures = 0
    print("1. Tool schema check")
    problems = check_tool(SAMPLE_TOOL)
    print("   refund_order:", problems or "ok")
    failures += bool(problems)

    print("2. Permission scope check (read-only support agent)")
    token = {"orders:read", "billing:read"}
    for tool in TOOLS:
        ok, why = allowed(tool, token)
        print(f"   {tool}: {'allowed' if ok else 'blocked'} ({why})")
    if allowed("refund_order", token)[0]:
        failures += 1

    print("3. Agent doc check")
    problems = lint_agent_doc(SAMPLE_DOC)
    print("   llms.txt sample:", problems or "ok")
    failures += bool(problems)

    print("RESULT:", "agent-ready" if failures == 0 else f"{failures} check(s) failed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
