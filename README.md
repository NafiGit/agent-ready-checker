# agent-ready-checker

Check whether a product surface is ready for an AI agent to use safely.
Three small checks, no dependencies, plain Python:

1. **Tool schemas**: clear descriptions, typed fields, required fields defined.
2. **Permission scopes**: a read-only agent token cannot reach write tools.
3. **Agent docs**: an llms.txt style page that states limits and links full docs.

## Run it

```bash
python3 agent_ready_check.py
```

![Demo run](demo.png)

The sample tool, scopes and doc in the script are worked examples. Swap in
your own tool definitions, your scope names and your agent doc, and the same
checks tell you what an agent would trip over.

Companion demo for the BlogLLM short course
[Make Your Product Agent-Ready](https://blogllm.com/courses/make-your-product-agent-ready):
tools, APIs and docs an agent can use safely, with limits and audit trails.
