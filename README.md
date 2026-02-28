# Cognitive Architecture Examples

Minimal, self-contained examples of common LLM cognitive architecture patterns built with [pydantic-ai](https://github.com/pydantic/pydantic-ai).

## Quick Start

Install dependencies:

```bash
uv sync
```

Set your API key and model in `.env` or export as environment variables:

```bash
export OPENROUTER_API_KEY=...
export OPENROUTER_MODEL=...
```

Run an example:

```bash
make <example_name>
```

For example:

```bash
make chain_of_thought
```

Or run all examples:

```bash
make all
```

## Prompting Strategies

### [Chain-of-Thought](examples/chain_of_thought.py)

Elicits step-by-step reasoning before answering by prepending "Let's think step-by-step." Based on Wei et al., 2022[^wei2022].

### [Few-Shot Selection](examples/few_shot_selection.py)

Uses the model to pick the most relevant examples from a pool before constructing a few-shot prompt, rather than using a fixed example set. Related to retrieval-based prompt selection in Rubin et al., 2022[^rubin2022].

### [Tree of Thoughts](examples/tree_of_thoughts.py)

Generates multiple candidate reasoning paths, scores each for viability, and elaborates only the most promising one. Based on Yao et al., 2023[^yao2023tot].

## Tool Use & Retrieval

### [Tool Use](examples/tool_use.py)

Registers multiple tools (weather, date, calculator) on an agent and answers compound questions requiring several tool calls in one turn. Related to tool-augmented LMs such as Schick et al., 2023[^schick2023] (Toolformer).

### [ReAct](examples/react.py)

Interleaves reasoning and tool calls (search, calculator) so the model can decide when and how to act. Based on Yao et al., 2022[^yao2022react].

### [Retrieval-Augmented Generation](examples/rag.py)

Retrieves relevant documents via keyword overlap scoring, then generates an answer grounded in the retrieved context. Based on Lewis et al., 2020[^lewis2020].

## Single-Agent Loops

### [Self-Reflection](examples/self_reflect.py)

Generates code, then iteratively critiques and revises it until a review passes or a retry limit is hit. Related to Madaan et al., 2023[^madaan2023] (Self-Refine).

### [Reflexion](examples/reflexion.py)

Agent attempts a task, receives test feedback, writes a verbal reflection to memory, and retries with accumulated reflections as context. Based on Shinn et al., 2023[^shinn2023].

### [Generator-Critic](examples/critic_verifier.py)

A generator writes factual content, a critic verifies accuracy with a structured verdict, and the generator rewrites until approved. Related to critique/revision loops in Bai et al., 2022[^bai2022] (Constitutional AI).

### [Code Interpreter](examples/code_interpreter.py)

Generates code, executes it in a subprocess, observes stdout/stderr, and iterates until the output is correct. Related to program-aided execution in Gao et al., 2022[^gao2022] (PAL).

### [Rolling Summarization](examples/rolling_summarization.py)

Compresses older conversation history into a summary when the token budget is exceeded, preserving recent messages in full.

### [Entity Memory](examples/entity_memory.py)

Extracts structured user facts from a conversation and injects them as context for personalized follow-up responses.

## Multi-Agent Orchestration

### [Sequential Chaining](examples/sequential_chaining.py)

Pipes output through a fixed series of agents (extract -> translate -> summarize) in a linear pipeline.

### [Intent Routing](examples/routing.py)

Classifies user input into an intent, then dispatches to a specialized agent (math, support, or general). Related to LLM routing strategies in Chen et al., 2023[^chen2023] (FrugalGPT).

### [Scatter-Gather](examples/scatter_gather.py)

Decomposes a query into sub-topics, researches each in parallel, and synthesizes results into a unified report.

### [Supervisor-Worker](examples/supervisor_worker.py)

A supervisor plans subtasks, workers execute them concurrently, and the supervisor synthesizes the final output.

### [Multi-Agent Review](examples/multi_agent_debate.py)

An engineer writes code, a security reviewer critiques it, and an approver makes the final judgment. Inspired by adversarial collaboration / LLM debate approaches (Du et al., 2023[^du2023]).

### [Plan-and-Execute](examples/plan_and_execute.py)

A planner generates steps, a worker executes them sequentially with accumulated context, and a verifier confirms completion. Based on Wang et al., 2023[^wang2023].

### [Hierarchical Planning](examples/hierarchical_planning.py)

Decomposes a goal into phases, breaks each phase into concrete steps concurrently, executes leaf tasks, and rolls up into a summary.

### [Agent Delegation](examples/agent_delegation.py)

A writer agent delegates research to a sub-agent via a tool call, then resumes control to produce the final output. Usage is tracked across both agents. Related to multi-agent orchestration frameworks such as Wu et al., 2023[^wu2023] (AutoGen).

### [Agent Handoff / Escalation](examples/agent_handoff.py)

A frontline agent answers questions with a confidence score; low-confidence answers are escalated to a specialist agent with the original context.

### [STORM](examples/storm.py)

Multiple persona agents ask probing questions from different expert perspectives, then a writer synthesizes the dialogue into a long-form article. Based on Shao et al., 2024[^shao2024].

## References

[^bai2022]: Bai, Y., et al. (2022). [Constitutional AI: Harmlessness from AI Feedback](https://arxiv.org/abs/2212.08073)
[^chen2023]: Chen, J., et al. (2023). [FrugalGPT: How to Use Large Language Models While Reducing Cost and Improving Performance](https://arxiv.org/abs/2305.05176)
[^du2023]: Du, Y., et al. (2023). [Improving Factuality and Reasoning in Language Models through Multiagent Debate](https://arxiv.org/abs/2305.14325)
[^gao2022]: Gao, L., et al. (2022). [PAL: Program-aided Language Models](https://arxiv.org/abs/2211.10435)
[^lewis2020]: Lewis, P., et al. (2020). [Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks](https://arxiv.org/abs/2005.11401)
[^madaan2023]: Madaan, A., et al. (2023). [Self-Refine: Iterative Refinement with Self-Feedback](https://arxiv.org/abs/2303.17651)
[^rubin2022]: Rubin, O., et al. (2022). [Learning To Retrieve Prompts for In-Context Learning](https://arxiv.org/abs/2112.08633)
[^schick2023]: Schick, T., et al. (2023). [Toolformer: Language Models Can Teach Themselves to Use Tools](https://arxiv.org/abs/2302.04761)
[^shao2024]: Shao, Z., et al. (2024). [Assisting in Writing Wikipedia-like Articles From Scratch with Large Language Models](https://arxiv.org/abs/2402.14207)
[^shinn2023]: Shinn, N., et al. (2023). [Reflexion: Language Agents with Verbal Reinforcement Learning](https://arxiv.org/abs/2303.11366)
[^wang2023]: Wang, L., et al. (2023). [Plan-and-Solve Prompting: Improving Zero-Shot Chain-of-Thought Reasoning by Large Language Models](https://arxiv.org/abs/2305.04091)
[^wei2022]: Wei, J., et al. (2022). [Chain-of-Thought Prompting Elicits Reasoning in Large Language Models](https://arxiv.org/abs/2201.11903)
[^wu2023]: Wu, Q., et al. (2023). [AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation](https://arxiv.org/abs/2308.08155)
[^yao2022react]: Yao, S., et al. (2022). [ReAct: Synergizing Reasoning and Acting in Language Models](https://arxiv.org/abs/2210.03629)
[^yao2023tot]: Yao, S., et al. (2023). [Tree of Thoughts: Deliberate Problem Solving with Large Language Models](https://arxiv.org/abs/2305.10601)
