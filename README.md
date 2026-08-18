# GraphForge

Deterministic multi-agent code review using graph engineering instead of loop engineering.

## Architecture

Diamond Parallelization + Evaluator-Optimizer

```
┌─────────┐
│  Input  │
└────┬────┘
     ↓
┌─────────┐
│ Router  │
└────┬────┘
     ↓
     ┌────────┬────────┬────────┐
     ↓        ↓        ↓        ↓
┌────────┐┌────────┐┌────────┐┌────────┐
│Security││Performance││ Style ││Arch    │
│ Worker ││  Worker  ││Worker ││Worker  │
└────┬───┘└────┬───┘└────┬───┘└────┬───┘
     └─────────┼─────────┘
               ↓
        ┌────────────┐
        │ Synthesizer│
        └─────┬──────┘
              ↓
        ┌────────────┐
        │  Verifier  │
        └─────┬──────┘
        [PASS]↓[FAIL]
        ┌─────┴─────┐
        ↓           ↓
   ┌────────┐   ┌────────┐
   │Formatter│   │Synthesizer│
   │ (Output)│   │ (Retry)  │
   └────────┘   └────────┘
```

## Versions

- **v1**: Pure Python state machine with explicit nodes, edges, and shared state
- **v2**: LangGraph orchestration with conditional edges and typed state

## Why not a single prompt?

A single LLM call gets confused mixing security CVEs with PEP8 violations. It prioritizes the "loudest" issue and under-reports subtle ones. Context window pollution kills accuracy.

## Why not a loop agent?

Loop agents re-analyze from scratch each iteration, burning tokens. After 2 loops, they forget entire dimensions (performance checks vanish). No reproducibility.

## Why a graph?

- **Parallel workers**: 3x faster (security + performance + style concurrently)
- **Specialized prompts**: Higher accuracy per dimension
- **Verifier node**: Explicit false-positive detection
- **Deterministic**: Same input → same output. Every time.

## Stack

- **LiteLLM**: Multi-provider LLM client (DeepSeek, OpenAI, Anthropic, Groq)
- **LangGraph**: Graph orchestration
- **LangSmith**: Observability and tracing
- **Streamlit**: UI

## Run

```bash
cd graphforge
cp .env.example .env
# Add DEEPSEEK_API_KEY

# v1 - Pure Python
uv run streamlit run app_v1.py

# v2 - LangGraph
uv run streamlit run app_v2.py
```

## Cost

~$0.005 per review (5-7 LLM calls × 2K tokens each).

## Shipped in 24 hours

Project 6 of the shipping series.