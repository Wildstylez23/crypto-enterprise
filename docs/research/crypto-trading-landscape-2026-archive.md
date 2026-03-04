# Archived Research: Crypto Trading AI Bots, Codex Prompts, and Agent Plans

This file preserves the original long-form research content from `prompts.md` as of 2026-03-03.
Operational prompt assets now live under `.github/prompts/`.

# Crypto Trading AI Bots, Codex Prompts, and Agent Plans

## Executive summary

AI-assisted crypto trading bots are increasingly built as **hybrid systems**: deterministic trading infrastructure (data, risk, execution) wrapped by an AI “research + orchestration” layer that uses LLMs for ideation, code generation, explanation, monitoring, and incident response—while **never** allowing the model to directly place orders without strict guardrails and risk gates. This architecture addresses a core reality: exchange APIs and market microstructure demand deterministic correctness and fail-safe behavior, while LLMs are probabilistic and vulnerable to prompt injection and other adversarial inputs. citeturn21search6turn21search2turn21search3turn24search0

Across the **open-source crypto bot landscape**, adoption (a common proxy: GitHub stars + release cadence + active maintenance) concentrates around a few projects: **Freqtrade** (~47k stars), **CCXT** (~41k stars), and **Hummingbot** (~18k stars). These are commonly combined: CCXT as an exchange abstraction layer, Freqtrade for strategy/backtesting/ops when latency isn’t ultra-critical, and Hummingbot for market-making/arbitrage and higher-frequency designs with WebSocket-centric connectors. citeturn38view0turn17view0turn14view0  Other frameworks like **Jesse**, **OctoBot**, and **Superalgos** are meaningful but smaller; older bots like **Gekko** and **Zenbot** are largely historical/archived and carry maintenance risk. citeturn12search17turn16view1turn11search10turn11search12turn11search5

For **agent platforms and LLM orchestration**, the “production-ish” tooling landscape is dominated by graph/workflow orchestration and multi-agent frameworks, notably **LangChain** (~128k stars), **LangGraph** (~25k), **AutoGen** (~55k), **CrewAI** (~45k), **LlamaIndex** (~47k), and **OpenAI Agents SDK** (~19k). These frameworks increasingly emphasize durable execution, tool calling, tracing, and guardrails—capabilities that are directly relevant for safe trading automation. citeturn19view0turn19view1turn19view2turn19view3turn20view0turn18view4turn21search0

On exchanges, **rate limits and environments vary materially**, and exchange documentation tends to move. Even within a single venue, limits often differ by endpoint class (public market data vs private trading) and by account tier. Examples: **Coinbase Exchange REST** documents 10 rps per IP for public endpoints (with bursts), and a dedicated WebSocket limit policy exists for Advanced Trade feeds. citeturn8search2turn8search5  **Binance** uses a weight-based system exposed via `exchangeInfo` and publishes hard-limits like request-weight and order limits. citeturn5search0turn5search4  **Bybit** publishes both WebSocket connection limits and trade-channel rate limits, and highlights key operational details like IP restrictions or API key expiry behaviors. citeturn34search0turn37search1turn37search5  Several exchanges offer **testnet/demo/paper environments**, but they range from fully functional to “static sandbox” (format-only) and should be treated accordingly. citeturn5search12turn5search7turn6search14turn7search3turn7search5turn35search0turn36search0

Strategically, the most common production patterns remain “classical quant” (momentum, mean reversion, stat arb, market making) plus ML-enhanced variants; full RL is widely used for research but much harder to deploy robustly due to regime shift, backtest overfitting, and the difficulty of realistic execution simulation. Techniques like **probability of backtest overfitting** and **Deflated Sharpe Ratio** were proposed to explicitly address selection bias and inflated performance estimates in backtests. citeturn27view0turn27view1  Realistic simulation requires impact-aware cost models (e.g., Almgren–Chriss) and careful slippage assumptions. citeturn27view2

## Landscape of trading bot frameworks, agent platforms, and libraries

The ecosystem falls into four functional layers: (a) **exchange connectivity**, (b) **execution + portfolio/risk plumbing**, (c) **strategy research/backtesting**, and (d) **LLM/agent orchestration**. The most reliable real-world systems are usually *compositions* of best-in-class components, rather than a single monolith. citeturn14view0turn38view0turn17view0turn21search11

### Comparative table of frameworks and platforms

| Segment | Project / Platform | Adoption signals (snapshot) | Reliability notes (what to check) | Best-fit use cases |
|---|---|---:|---|---|
| Exchange API abstraction (OSS) | entity["organization","CCXT","crypto exchange api lib"] | ~41.2k stars; multi-language; broad exchange coverage citeturn17view0 | Strength: normalizes many exchange APIs; Risk: exchange-specific quirks still matter, and “unified” methods can hide corner cases citeturn15view1turn12search11 | Multi-exchange bots; rapid prototyping; medium-frequency execution; unified market data pulls |
| Full bot framework (OSS) | entity["organization","Freqtrade","python crypto trading bot"] | ~47.3k stars; built-in backtesting; dry-run; ML optimization; FreqAI module citeturn38view0turn13search2 | Mature docs + strong guardrails (“dry-run first”); typically better for bar-based/low-to-mid frequency than ultra-HFT citeturn38view0turn13search18 | Signal-based spot/perps; systematic strategy iteration; research-to-live workflows |
| Market making / HFT-oriented bot (OSS) | entity["organization","Hummingbot","market making bot framework"] | ~17.6k stars; emphasizes market making/arbitrage; WebSocket-centric connectors citeturn14view0 | Strength: connector architecture and strategy modules; Risk: high-frequency trading magnifies operational mistakes; requires strict monitoring and rate-limit discipline citeturn14view0turn34search0 | Market making; cross-exchange arbitrage; order-book strategies; low-latency research |
| Strategy research + live execution (OSS) | entity["organization","Jesse","python crypto trading framework"] | ~7.5k stars citeturn12search17 | Usually chosen for “define-my-own-strategy” workflows; reliability depends on exchange adapters and your infra citeturn12search1 | Systematic backtests + live execution in a tighter framework |
| Bot with UI + multi-mode automation (OSS + SaaS) | entity["organization","OctoBot","crypto trading bot with ui"] | ~5.4k stars; includes “AI connectors” and TradingView connectors citeturn16view1turn15view0 | Strong for end-user workflow; verify what “AI trading mode” actually automates and how risk is constrained citeturn15view0 | UI-driven automation; “bring-your-own signals”; combining social/TA signals |
| Visual strategy + multi-server deployments (OSS) | entity["organization","Superalgos","visual crypto trading platform"] | ~6.1k stars citeturn11search10 | Powerful but complex; evaluate learning curve and operational maturity for production citeturn11search2 | Visual research; collaborative strategy design; multi-process deployments |
| Legacy bots (OSS) | entity["organization","Gekko","archived nodejs trading bot"] | Historically popular; project archived (2020) citeturn11search12 | Maintenance risk; dependency rot; security risk for API keys citeturn11search12 | Educational archeology; not recommended for production |
| Legacy bots (OSS) | entity["organization","Zenbot","archived nodejs trading bot"] | Original repo archived (2022); author warns against large-amount trading citeturn11search5turn11search1 | High risk for production; forks vary widely in quality citeturn11search5turn11search1 | Educational reference only |
| Market data feed normalization (OSS) | entity["organization","cryptofeed","exchange websocket feed handler"] | PyPI project; normalizes multi-exchange feeds; WebSocket-first citeturn36search17 | Useful for consistent streaming pipelines; still subject to exchange feed quirks citeturn36search17 | Order-book/trade stream ingestion; event-driven strategies |
| Agent orchestration (OSS) | entity["organization","LangChain","llm application framework"] | ~128k stars citeturn19view0 | Good integration breadth; caution on version churn; pin versions and test citeturn19view0 | Tool-augmented research agents; retrieval; multi-tool workflows |
| Durable agent workflows (OSS) | entity["organization","LangGraph","agent workflow graphs"] | ~25.5k stars citeturn19view1 | Emphasizes stateful, resumable workflows; valuable for long-running trading ops tasks citeturn18view1 | Production agent state machines; human-in-the-loop approvals |
| Multi-agent framework (OSS) | entity["organization","AutoGen","multi-agent framework"] | ~55.1k stars; project notes MS Agent Framework for newcomers citeturn19view2turn18view2 | Suitable for multi-agent debate/verification patterns; treat as orchestration layer, not execution layer citeturn18view2 | “Research committee” agents; coding + review + test loops |
| Multi-agent framework (OSS) | entity["organization","CrewAI","multi-agent orchestration"] | ~45k stars citeturn19view3 | Fast-moving; validate production controls and observability features citeturn18view3 | Multi-role workflows (researcher, risk, SRE) |
| Agent framework (OSS) | entity["organization","OpenAI Agents SDK","agent sdk framework"] | ~19.3k stars; includes guardrails + tracing concepts citeturn18view4turn21search11 | Strong reference implementation for safe tool calling and guardrails citeturn21search0turn21search1 | Tool calling + constrained outputs; safety-first agentic automation |
| Commercial bot platforms | entity["company","3Commas","crypto trading bot platform"]; entity["company","Cryptohopper","crypto trading bot platform"]; entity["company","Bitsgap","crypto trading platform"]; entity["company","Pionex","crypto exchange with bots"]; entity["company","HaasOnline","trading bot software vendor"] | Adoption varies; generally strong UI/ops and hosted execution citeturn2search3turn3search4turn3search5turn3search6turn3search7 | Key diligence: custody model, API key handling, incident history, and auditability; “black box” strategies reduce controllability citeturn24search0 | Non-engineering teams; rapid deployment; copy or template strategies |

## Exchanges and APIs

Crypto exchange connectivity is the *highest operational risk* layer in the stack: mistakes can create immediate financial loss, API bans, or compliance issues. Rate limits, authentication schemes, and sandbox availability should be treated as **first-class design inputs**. citeturn24search0turn37search4turn8search2

### Comparative table of major exchanges and API characteristics

Notes: (1) “Sandbox/testnet” entries below reflect what is explicitly documented as of March 2026; some are limited in scope. (2) Rate limits are summarized at a high level; per-endpoint costs often differ. citeturn5search0turn8search2turn8search4turn34search0turn7search1turn8search0turn6search2turn6search3

| Exchange | Key API interfaces | Rate-limit model (documented examples) | Sandbox/testnet availability | Security & operational notes |
|---|---|---|---|---|
| entity["company","Binance","crypto exchange"] | REST + WebSocket; rate limits exposed via `exchangeInfo` limit objects citeturn5search0 | Hard limits include weight-based limits and order limits; FAQ lists examples like request-weight per minute and orders/10s citeturn5search4 | Spot testnet exists; periodic resets documented citeturn5search12 | Emphasizes IP whitelisting and restricted permissions; warns against enabling trading permissions without IP restrictions citeturn37search4turn37search0; signing details can change (e.g., signature computation requirements) citeturn37search14 |
| entity["company","Coinbase","crypto exchange"] | Multiple API families; Exchange APIs include FIX gateways; Advanced Trade supports REST + WebSocket citeturn8search9turn5search13 | Exchange REST rate-limits: public endpoints throttled by IP; documentation lists rps values and burst behavior citeturn8search2; Advanced Trade WebSocket limits include 8/s per IP citeturn8search5 | Advanced Trade “static sandbox” returns format-identical but pre-defined responses; not a true execution simulator citeturn7search3 | Server-side guidance recommends Secret API Keys with JWT for backend automation citeturn32search2; API key auth is intended for your own account (OAuth for accessing others) citeturn32search6; FIX gateway deprecations/versions matter citeturn5search13 |
| entity["company","Kraken","crypto exchange"] | REST + WebSocket + FIX (documented in API Center) citeturn5search14 | Spot REST uses a “counter”/tiered mechanism; futures have cost/budget rules (e.g., `/derivatives` budget) citeturn5search2turn5search10 | Futures demo environment available publicly (separate from production) citeturn35search0turn35search3; spot test environment for qualified clients via onboarding citeturn35search5 | Highlights API keys with custom scopes and optional IP whitelisting citeturn37search2 |
| entity["company","OKX","crypto exchange"] | REST + WebSocket; per-endpoint rate limits documented; order limits exist citeturn8search4turn34search4 | Limits vary by endpoint; documentation describes rate-limit error signaling and per-endpoint limits citeturn8search4; example: sub-account order request limit per 2 seconds citeturn34search4 | Demo trading flows exist; API key creation described in FAQ citeturn8search8 | Built-in self-trade prevention behavior is documented; STP modes configurable on order placement citeturn34search10 |
| entity["company","Bybit","crypto exchange"] | REST + WebSocket; v5 docs provide base endpoints for testnet/mainnet citeturn5search7 | WebSocket connection limits per IP and connection windows documented citeturn34search0; trade-channel IP limits and error codes documented citeturn37search15turn6search8 | Testnet endpoint documented alongside mainnet citeturn5search7 | Operational constraints include IP-based access restrictions and API key lifecycle notes citeturn37search1turn37search5 |
| entity["company","Deribit","crypto derivatives exchange"] | JSON-RPC over WebSocket (recommended), JSON-RPC over HTTP, and FIX citeturn6search20 | Credit-based rate limiting described; account summary can expose limits citeturn6search2turn6search6 | Testnet documented; notes that prod and test use same default rate limits citeturn6search14 | Treat authenticated vs public limits differently; usage policies and operational guidelines exist citeturn6search17turn6search23 |
| entity["company","BitMEX","crypto derivatives exchange"] | REST + WebSocket API guides citeturn6search3turn6search7 | REST limits documented (e.g., requests/minute, with stricter unauth limits) citeturn6search3; WebSocket uses token-based request limiting concepts citeturn6search7 | Testnet WebSocket API docs exist citeturn6search7 | For high-frequency use, favor streaming and amend endpoints to reduce limit pressure (venue-specific guidance) citeturn6search11 |
| entity["company","Gemini","crypto exchange"] | REST + WebSocket + FIX; sandbox domain provided citeturn7search5turn37search18 | Public: 120 req/min; private: 600 req/min (recommendations provided) citeturn7search1 | Dedicated sandbox with full exchange functionality using test funds citeturn7search5 | Sandbox endpoints explicitly shown (e.g., sandbox REST base) citeturn37search18 |
| entity["company","KuCoin","crypto exchange"] | REST + WebSocket product areas; unified account APIs documented citeturn7search0turn8search6 | VIP-tier rate limit tables per pool (e.g., requests per window by VIP level) citeturn8search0 | Docs describe testing environments generically; verify product-specific demo availability citeturn35search4 | Auth doc emphasizes per-route permissions management citeturn7search8 |
| entity["company","Bitfinex","crypto exchange"] | REST + WebSocket docs citeturn36search2turn7search2 | REST rate limit varies by endpoint; docs cite ranges and temporary blocks citeturn7search2 | Paper trading supported via sub-accounts set to paper trade citeturn36search0 | Treat paper trading as *simulated*; validate whether order book mirroring is sufficient for your use case citeturn36search0 |

### API security best practices for trading bots

A practical security posture for bot connectivity is “assume compromise and minimize blast radius.” Concretely: restrict permissions (read-only vs trading), enforce IP allowlists where supported, store keys in a secrets manager, rotate keys, and add monitoring for anomalous API usage. Exchanges explicitly recommend IP restrictions and careful permission scoping (e.g., Binance warns against enabling trading permissions without IP restrictions). citeturn37search4turn24search3turn24search1turn24search2

Clock drift and request signing are common failure modes. Some venues enforce timestamp windows and reject requests if client clocks diverge; bot operators commonly mitigate this via NTP synchronization and time-window controls. citeturn13search18turn5search16

## Strategy taxonomy, data inputs, and metrics

Crypto strategies often look “familiar” (momentum, mean reversion, stat arb), but their practical performance is dominated by (a) market microstructure, (b) liquidity fragmentation, (c) fee schedules and funding, and (d) operational execution quality (latency, fill models, rate limits). This makes **data and cost modeling** as important as signal modeling. citeturn27view2turn27view0turn7search2

### Comparative table of strategy families

| Strategy family | Core idea | Required data inputs | Common feature engineering | Key performance metrics & failure modes |
|---|---|---|---|---|
| Market making | Quote bid/ask around mid; manage inventory risk; earn spread + rebates where available | Level 2 order book, trades, tick sizes, fee tiers; inventory and fills | Microprice, order-book imbalance, short-horizon volatility, arrival rate estimates; inventory penalties | Spread capture, fill ratio, inventory variance; major risks: adverse selection, inventory blowups; classic inventory-risk formulation studied in optimal quoting frameworks citeturn27view3turn23search0 |
| Cross-exchange arbitrage | Exploit price gaps across venues (spot-spot, spot-perp, perp-perp) | Multi-exchange prices, fees, transfer constraints, funding rates; latency | Cross-venue basis, queue position estimates, settlement/transfer delays | Net after-fee edge; primary risks: latency/limits, withdrawal halts, basis collapse; operational risk dominates citeturn34search0turn8search0turn6search2 |
| Momentum / trend | Buy winners, sell losers; trends persist | OHLCV bars, potentially funding and open interest for perps | Returns over multiple horizons; breakout features; volatility scaling | Sharpe/Sortino/Calmar; failure mode: regime shifts and whipsaws; momentum profitability documented historically in equities research citeturn23search14 |
| Mean reversion | Bet on reversion to mean after deviations | OHLCV; optionally order-book imbalance; volatility regime | Z-scores, Bollinger band distance, Hurst exponent/regime state | Win rate can be high but tail losses large; crypto mean reversion evidence varies by horizon (e.g., empirical Bitcoin return studies) citeturn23search3 |
| Statistical arbitrage (pairs / baskets) | Trade relative mispricing of cointegrated or correlated assets | Multi-asset price series; universe constraints; borrow/short availability | Cointegration tests, spread, half-life, Kalman filter, dynamic hedge ratio | Spread Sharpe; drawdown under correlation breaks; classical pairs trading documented in academic literature citeturn23search5 |
| Signal-based discretionary automation | Convert external “signals” into executions (e.g., TradingView alerts, news sentiment) | Signal feed, price confirmation, risk constraints | Signal validation, deduplication, time-decay, volatility scaling | Slippage vs signal horizon; key failure mode: stale signals and overtrading; “connector” designs often integrate TradingView-style signals in bot ecosystems citeturn15view0turn38view0 |
| RL-based trading (research-heavy) | Learn policy maximizing reward in simulated environment | Historical market data + realistic simulator (fills, fees, impact) | State: returns, vol, book-derived stats; reward shaping; risk penalties | Research focus; deployment risk from simulation mismatch; common RL frameworks include FinRL/TensorTrade and general RL libs like Stable Baselines3/RLlib citeturn10search0turn10search1turn9search3turn10search3 |

### Backtest overfitting and “too good to be true” metrics

Backtest selection bias is acute in trading because practitioners often try many variants and choose the best. Work on the **Probability of Backtest Overfitting (PBO)** formalizes this risk and proposes cross-validation-style estimation (CSCV), explicitly defining PBO as the chance the best in-sample choice underperforms out-of-sample. citeturn27view0  Related work on the **Deflated Sharpe Ratio** argues that Sharpe ratios can be inflated by multiple testing and non-normal returns, and proposes adjustments that account for selection bias and higher moments. citeturn27view1  These ideas are directly relevant in crypto, where strategy search spaces are often enormous and regimes change rapidly.

## Reference architecture for LLM-assisted trading agents

A robust design principle is: **LLMs can propose, explain, and monitor—but deterministic code must decide and execute.** The LLM layer should be constrained to *tool calls* with structured outputs, with risk checks and execution separated behind strict allowlists and hard-coded constraints. citeturn21search1turn21search2turn21search6

### Core modules and safety layers

**Deterministic core (must be correct under failure):**
- **Market data ingestion** (REST for snapshots; WebSocket for trades/book updates), normalization, and persistence (time-synchronized). citeturn36search17turn8search4turn5search0  
- **Strategy engine** (signals → desired positions / quotes), fully testable without the LLM. citeturn38view0turn14view0  
- **Risk engine (pre-trade)**: max position, max order size, notional caps, leverage caps, kill switch, self-trade prevention settings where supported. citeturn34search10turn34search4turn29view4  
- **Execution engine**: robust order placement, amend/cancel logic, replay protection, idempotency, rate-limit/backoff, and reconciliation to exchange state. citeturn8search2turn34search0turn7search2  
- **Monitoring + audit logs**: order ledger, PnL, exposures, error budgets, and alerting.

**LLM/agent layer (useful but constrained):**
- **Research agent**: strategy ideation, literature-aware guidance, feature suggestions, code scaffolding. citeturn21search9turn21search12  
- **Coding agent**: generate backtests, adapters, tests, and infra scripts; optionally run in a controlled environment such as Codex CLI. citeturn4search6turn21search5  
- **Ops agent**: triage, log summarization, incident playbooks, postmortems.

**Safety mechanisms for the agent layer:**
- **Guardrails**: input/output checks, policy-based blocking, and fast “tripwire” models for unsafe actions. citeturn21search0turn21search2turn21search3  
- **Structured outputs** (JSON Schema) for all agent “decisions” that touch execution; reject free-form text decisions. citeturn21search1turn21search5  
- **Tool allowlists + scoped credentials**: the agent never receives raw withdrawal-enabled keys; execution tools enforce server-side constraints. citeturn24search1turn24search3turn37search4  

### Reference component diagram

```mermaid
flowchart TB
  subgraph DataLayer[Market Data Layer]
    WS[WebSocket Feeds]
    REST[REST Snapshots]
    NORM[Normalizer + Time Sync]
    STORE[(Time-series DB / Parquet)]
    WS --> NORM
    REST --> NORM
    NORM --> STORE
  end

  subgraph Core[Deterministic Trading Core]
    STRAT[Strategy Engine]
    RISK[Risk Engine (Pre-trade + Limits)]
    EXEC[Execution Engine]
    OMS[(Order & Fill Ledger)]
    STRAT --> RISK --> EXEC --> OMS
  end

  subgraph AgentLayer[LLM / Agent Layer]
    LLM[LLM Orchestrator]
    TOOLS[Tool Router (allowlist)]
    GUARD[Guardrails + Output Schema Validation]
    LLM --> TOOLS --> GUARD
  end

  STORE --> STRAT
  OMS --> STRAT

  GUARD -->|Approved actions only| EXEC
  OMS --> LLM
  STORE --> LLM
```

### Latency vs reliability tradeoffs chart

This chart is **illustrative** (not an empirical benchmark). It reflects a widely documented systems tradeoff: designs that add redundancy, cross-zone replication, and additional safety checks can improve availability but may add latency; cloud architecture guidance explicitly frames tradeoffs among availability, operational complexity, latency, and cost. citeturn33search19turn33search11

```mermaid
quadrantChart
  title Latency vs Reliability Tradeoffs (Illustrative)
  x-axis "Lower latency" --> "Higher latency"
  y-axis "Lower reliability" --> "Higher reliability"
  quadrant-1 "High reliability / High latency"
  quadrant-2 "High reliability / Low latency"
  quadrant-3 "Low reliability / Low latency"
  quadrant-4 "Low reliability / High latency"

  "Home server + consumer ISP" : [0.20, 0.25]
  "Single cloud VM (one zone)" : [0.35, 0.60]
  "Multi-AZ cloud (managed failover)" : [0.55, 0.85]
  "Co-located bare metal near venue" : [0.10, 0.70]
  "Cross-region active-active" : [0.80, 0.90]
  "Serverless + managed services" : [0.65, 0.80]
```

Cloud SLAs and availability guidance illustrate how reliability targets change with architecture (single instance vs multi-zone). For example, Amazon EC2 documents a region-level SLA expectation when instances are spread across multiple availability zones, while Azure documentation describes SLA improvements when using availability sets/zones. citeturn33search0turn33search2turn33search10

## Codex prompts and reusable prompt templates

Well-behaved coding/trading agents depend more on **prompt structure and constraints** than on “clever wording.” OpenAI’s Codex prompting materials emphasize strong starter prompts optimized for correctness and tool usage, and OpenAI’s platform guidance highlights structured outputs and safety constraints to reduce prompt injection and formatting drift. citeturn21search9turn21search1turn21search2turn21search12

Below are concrete templates intended to be copy/paste reusable. They assume you will run the agent in a tooling environment where it can (a) write files, (b) run unit tests/backtests, and (c) only call approved tools (never raw exchange APIs directly). citeturn21search14turn21search6

### Strategy ideation prompt

```text
SYSTEM:
You are a quantitative crypto trading researcher. You do NOT give financial advice.
You output research hypotheses, assumptions, and test plans, not “guaranteed” trades.

USER:
Goal: Propose 3 strategy hypotheses for {MARKET_TYPE} on {ASSET_UNIVERSE}, suitable for backtesting.
Constraints:
- Horizon: {HORIZON} (e.g., 5m–1h bars; or tick/order-book)
- Execution: {EXECUTION_TYPE} (e.g., maker-only; taker allowed; max orders/min)
- Risk: max drawdown target {MDD_TARGET}, max leverage {LEVERAGE}, max position notional {MAX_NOTIONAL}
- Data available: {DATA_SOURCES} (OHLCV, trades, L2 book, funding, OI, on-chain, sentiment)

Output format (JSON):
{
  "strategies": [
    {
      "name": "...",
      "thesis": "...",
      "required_data": ["..."],
      "features": ["..."],
      "signal_logic": "...",
      "risk_controls": ["..."],
      "backtest_plan": {
        "split_method": "...",
        "cost_model": "...",
        "metrics": ["..."],
        "ablation_tests": ["..."]
      },
      "failure_modes": ["..."],
      "monitoring": ["..."]
    }
  ]
}

Rules:
- Explicitly list assumptions and how to falsify them.
- Include at least one “negative control” test (should NOT work).
- Include at least one regime-shift test (walk-forward or rolling).
```

### Backtest code generation prompt (Python)

```text
SYSTEM:
You are a senior quant engineer. Generate Python that is reproducible and testable.
Never call live exchange endpoints. Use local CSV/parquet or mocked adapters.

USER:
Task: Implement a backtest for strategy spec below.
Strategy spec: {PASTE_JSON_FROM_IDEATION}

Requirements:
- Use {FRAMEWORK} = "vectorbt" OR "backtrader" OR "lean-like event loop"
- Data interface:
  - Input: OHLCV parquet at {PATHS}, one file per symbol
  - Output: metrics JSON + equity curve CSV + trades CSV
- Include:
  - transaction costs (maker/taker fees),
  - slippage model (at least: linear bps + volatility-scaled option),
  - position sizing (volatility targeting or fixed fractional),
  - risk controls (max leverage, stop loss, kill switch on API-like errors)
- Add unit tests for indicator calculations and order sizing.
- Provide a CLI entrypoint: `python -m backtest.run --config config.json`

Deliverables:
1) Code files list
2) The full source code
3) A short README explaining how to run

Output: First output the file tree, then each file content in separate fenced blocks.
```

### Live execution wrapper prompt (paper-first)

```text
SYSTEM:
You are an execution engineering assistant. You assume the deterministic core already exists.
You create wrappers that:
- support paper trading / test environments,
- enforce strict risk checks,
- implement rate-limit backoff,
- never store secrets in code.

USER:
Task: Generate a Python execution wrapper for {EXCHANGE_ADAPTER}.
Constraints:
- Environment: {TESTNET_OR_PAPER} first; production must be a flag requiring human confirmation.
- Rate limiting: implement exponential backoff on 429 and exchange-specific “too many requests”.
- Authentication: read keys from env vars or secret manager interface (stub ok).
- Risk gate: before placing ANY order, call `risk_check(order)` which enforces:
  - max notional, max qty, max leverage, staleness check on market data, and self-trade prevention config if supported.
- Audit: log every order intent and exchange response to an append-only ledger.

Output:
- Python module with:
  - ExchangeClient (thin),
  - ExecutionService (idempotent),
  - RiskCheck (deterministic),
  - Reconciler (positions & open orders),
  - CircuitBreaker (halts on anomalous behavior).
- Include a small example main() that runs in paper mode.
```

### Risk-checking prompt for an agent “second opinion”

```text
SYSTEM:
You are a risk officer agent. You do not write trading code. You enforce constraints.
You must be strict and conservative.

USER:
Given the proposed trade intent below, decide APPROVE / REJECT / ESCALATE.
Trade intent:
{ORDER_INTENT_JSON}

Current risk state snapshot:
{RISK_STATE_JSON}

Policy:
- Reject if any hard limit is exceeded.
- Escalate if:
  - new strategy or new symbol,
  - abnormal volatility,
  - drawdown > {DD_WARN},
  - recent error rate > {ERR_WARN}
- Approve only if all checks pass and market data age < {MAX_STALENESS_MS}.

Output JSON:
{
  "decision": "APPROVE|REJECT|ESCALATE",
  "reasons": ["..."],
  "required_changes": ["..."],
  "additional_checks": ["..."]
}
```

### Incident response prompt

```text
SYSTEM:
You are the on-call SRE for an automated trading system.
Your top priority: stop harm, preserve evidence, restore safely.

USER:
We observed an incident:
- Symptoms: {SYMPTOMS}
- Time window: {START}–{END}
- Recent deploys: {DEPLOYS}
- Key metrics: {METRICS_SNAPSHOT}
- Logs excerpt: {LOGS_SNIPPET}

Tasks:
1) Classify incident severity (SEV0–SEV3) and justify.
2) Immediate containment steps (in priority order).
3) Evidence to preserve (logs/ledgers/configs).
4) Hypotheses ranked by likelihood.
5) Decision tree for next 30 minutes.
6) Post-incident hardening actions.

Output must be an actionable checklist with owner roles:
- Trader-on-call
- SRE-on-call
- Security-on-call
- Engineering-on-call
```

## Backtesting, evaluation, deployment, and operations

### Backtesting frameworks and evaluation workflow

Common Python backtesting choices include:
- **Vectorbt**: vectorized, fast research loops; good for parameter sweeps and portfolio analytics. citeturn9search4  
- **Backtrader**: event-driven backtesting with a long history of use; supports live trading adapters patterns. citeturn9search5turn9search5  
- **QuantConnect LEAN**: open-source engine used both locally and in hosted environments; supports Python algorithms on a C# core. citeturn9search10turn9search2  

A rigorous evaluation pipeline typically includes:
- **Walk-forward / rolling splits** rather than a single holdout, plus “regime stress” slices.  
- **Costs and slippage** as first-class components; execution papers model costs as combinations of temporary/permanent impact and risk (e.g., optimal execution formulations). citeturn27view2  
- **Multiple-testing awareness**, including PBO-style diagnostics and deflated Sharpe-style adjustments when searching over many strategies. citeturn27view0turn27view1  

### Data sources for research and backtesting

For crypto, “clean” historical data is hard because of exchange outages, symbol changes, and timestamp misalignments. Common sources include: exchange bulk data exports (e.g., Binance’s public data collection directories), and specialized vendors offering consolidated feeds. citeturn39search3turn39search15turn39search8  Examples of data provider documentation and APIs include CryptoCompare/CoinDesk’s API documentation and CoinAPI’s market data docs. citeturn39search1turn39search5turn39search2

### Deployment and ops patterns

A production bot needs “boring” software engineering:
- **CI/CD** with deterministic backtests and unit tests (pin dependency versions; run replay backtests on golden datasets).  
- **Containerization** (Docker) and a clear separation of (a) strategy config, (b) execution code, (c) secrets. Many bot ecosystems explicitly support Docker-based deployments. citeturn14view0turn38view0  
- **Secrets management**: managed systems like AWS Secrets Manager support rotation and best-practice guidance; Vault provides encryption-as-a-service and transit engines for application-level encryption. citeturn24search3turn24search7turn24search2turn24search6  
- **Key management discipline** aligns with established guidance like NIST SP 800-57 for cryptographic key management. citeturn24search1  
- **Latency considerations**: run close to exchange endpoints for order-book strategies; but invest in reliability (multi-zone) where system downtime is unacceptable—cloud guidance explicitly frames tradeoffs among availability, complexity, latency, and cost. citeturn33search19turn33search11  

### Regulatory and compliance notes

Regulatory scope depends heavily on jurisdiction and whether you are (a) trading your own account, (b) managing third-party funds, or (c) offering “crypto-asset services.” In the EU context, MiCA introduces uniform market rules and includes a market abuse regime (Title VI) covering insider dealing, unlawful disclosure, and market manipulation, with reporting and controls expectations for professionals arranging or executing transactions. citeturn25search7turn29view4turn29view2  ESMA documentation also summarizes transitional “grandfathering” periods for certain providers, including that some service providers may continue until a date (e.g., July 2026) depending on member-state measures. citeturn29view0turn29view1  Separately, EU operational resilience requirements (DORA) apply from January 2025 and emphasize ICT risk and resiliency for covered financial entities. citeturn32search0turn32search4

## Security, ethics, and end-to-end example agent plans

### Adversarial and ethical risk landscape

**LLM-specific threats** include prompt injection, insecure output handling, tool misuse, and model DoS. OWASP explicitly categorizes prompt injection as a leading LLM application risk, and OpenAI’s guidance recommends constraining user input, limiting outputs, and validating/structuring tool outputs to reduce injection and misuse. citeturn21search3turn21search7turn21search2turn21search1

**Market integrity risks** include self-trading, wash trading, spoofing, and order-book manipulation. Regulators define spoofing as bidding/offering with intent to cancel before execution, including patterns like creating false market depth. citeturn31view0  Under MiCA, market manipulation and related abuses are explicitly in-scope for prevention/detection expectations in crypto markets. citeturn29view4turn29view3

A safe posture is to:
- enforce **self-trade prevention** settings where exchanges support them (or implement internal STP logic), citeturn34search10  
- limit order rates and implement **rate-limit discipline** to avoid bans and ensure fair use, citeturn34search0turn7search1turn8search0turn6search3  
- adopt **paper/test** environments before production, and keep an emergency “cancel-all + disable trading” workflow. citeturn38view0turn35search0turn36search0  

### Example agent plan: simple signal-based bot

**Goal:** trade a single symbol on bar data (e.g., 15m) using a transparent signal (EMA crossover + volatility filter), with conservative risk controls and a paper-first deployment.

**Component diagram**

```mermaid
flowchart LR
  DATA[OHLCV Bars] --> FEAT[Indicators: EMA, ATR]
  FEAT --> SIG[Signal Engine]
  SIG --> RISK[Risk Gate: limits + staleness]
  RISK --> EXEC[Order Executor]
  EXEC --> LEDGER[(Trades + Orders Ledger)]
  LEDGER --> MON[Monitoring + Alerts]
```

**Pseudocode (high level)**

```text
loop every bar close:
  bars = load_recent_ohlcv()
  features = compute_ema_atr(bars)
  desired_pos = signal(ema_fast, ema_slow, atr_filter)

  order_intent = position_to_orders(current_pos, desired_pos)
  if not risk_check(order_intent): abort

  place_orders(order_intent)   # paper/test first
  reconcile_positions()
  emit_metrics()
```

**Estimated resource needs**
- Compute: 1–2 vCPU, 1–2 GB RAM
- Storage: small (logs + OHLCV)
- Network: low
- LLM usage (optional): low-frequency (e.g., daily report generation), never in the execution path citeturn21search2turn21search1

**Recommended building blocks**
- Exchange abstraction: CCXT for unified REST trading where appropriate citeturn15view1turn12search11  
- Backtesting: vectorbt or backtrader for fast iteration citeturn9search4turn9search5  
- Paper/sandbox: venue-dependent (e.g., Gemini sandbox, Kraken futures demo; Coinbase static sandbox is format-only) citeturn7search5turn35search0turn7search3  

### Example agent plan: RL-based research agent

**Goal:** train and evaluate an RL policy in a *research environment*, producing reproducible experiments and avoiding premature live deployment.

**Component diagram**

```mermaid
flowchart TB
  HIST[Historical Data] --> SIM[Trading Simulator]
  SIM --> ENV[Gymnasium-compatible Env]
  ENV --> RL[RL Training Loop]
  RL --> EVAL[Walk-forward Evaluation]
  EVAL --> REPORT[Research Report + Artifacts]
```

**Pseudocode (high level)**

```text
data = load_tick_or_bar_data()
env = TradingEnv(data, cost_model, slippage_model, risk_penalties)

agent = PPO_or_SAC(policy_net)
for iteration in range(N):
  agent.collect_rollouts(env)
  agent.update()
  if iteration % eval_every == 0:
    metrics = evaluate(agent, walk_forward_splits)
    log(metrics)
save_checkpoint(agent)
export_report(metrics, ablations)
```

**Estimated resource needs**
- Compute: 8–32 vCPU for parallel rollouts; GPU optional but helpful for deep nets
- Storage: medium (datasets + checkpoints)
- LLM usage: helpful for experiment management (config generation, report writing), but model outputs must be schema-validated citeturn21search1turn21search12

**Recommended building blocks**
- RL: Stable Baselines3 or RLlib citeturn9search3turn10search3  
- Finance RL scaffolding: FinRL or TensorTrade for environment patterns and pipelines citeturn10search0turn10search1  
- Overfitting controls: incorporate PBO/selection-bias diagnostics when comparing many experiment variants citeturn27view0turn27view1

### Example agent plan: market-making agent

**Goal:** continuous quoting on a single venue with strict inventory and rate-limit controls; focuses on order-book data and execution correctness.

**Component diagram**

```mermaid
flowchart LR
  L2[Level 2 Order Book] --> MICRO[Microprice + Imbalance]
  MICRO --> QUOTE[Quote Model + Inventory Skew]
  QUOTE --> RISK[Risk: inventory caps, cancel/replace throttles]
  RISK --> OMS[Order Manager: place/amend/cancel]
  OMS --> EXCH[Exchange API]
  OMS --> MON[Fill stats, adverse selection, latency]
```

**Pseudocode (high level)**

```text
on every book update:
  mid = compute_midprice()
  skew = inventory_skew(current_inventory)
  spread = base_spread(volatility_estimate, fill_rates)

  bid, ask = compute_quotes(mid, spread, skew)
  desired_orders = make_orders(bid, ask, sizes)

  if not risk_check(desired_orders):
      cancel_all(); halt

  order_manager.requote(desired_orders, throttle_limits)
  reconcile_fills_and_inventory()
  if anomaly_detected(): cancel_all(); halt; alert
```

**Estimated resource needs**
- Compute: 2–4 vCPU, 4–8 GB RAM
- Network: stable low-latency link; WebSocket streaming
- Operational: strong telemetry; aggressive circuit breakers
- LLM usage: **monitoring/triage only** (never in quote loop) citeturn21search2turn21search0

**Theoretical grounding**
Inventory risk and bid/ask quoting under Poisson order arrivals is a classic “optimal market making” framing; the Avellaneda–Stoikov formulation explicitly models inventory risk and derives quoting procedures around mid-price, showing variance reduction vs naive symmetric strategies in simulations. citeturn27view3turn23search0

### Recommended primary sources and official documentation links

(Placed in code blocks to preserve exact URLs.)

```text
OpenAI / agent / Codex docs
- https://developers.openai.com/cookbook/examples/gpt-5/codex_prompting_guide/
- https://developers.openai.com/api/docs/guides/agents/
- https://developers.openai.com/api/docs/guides/agents-sdk/
- https://developers.openai.com/api/docs/guides/tools/
- https://developers.openai.com/api/docs/guides/structured-outputs/
- https://developers.openai.com/api/docs/guides/safety-best-practices/
- https://developers.openai.com/api/docs/guides/agent-builder-safety/
- https://developers.openai.com/codex/cli/

Major exchange API docs (start from “limits / auth / sandbox”)
- Binance limits: https://developers.binance.com/docs/binance-spot-api-docs/rest-api/limits
- Binance testnet: https://developers.binance.com/docs/binance-spot-api-docs/testnet
- Coinbase Advanced Trade: https://docs.cdp.coinbase.com/coinbase-app/advanced-trade-apis/overview
- Coinbase sandbox (static): https://docs.cdp.coinbase.com/coinbase-app/advanced-trade-apis/sandbox
- Coinbase Exchange REST rate limits: https://docs.cdp.coinbase.com/exchange/rest-api/rate-limits
- Kraken API center: https://docs.kraken.com/
- Kraken futures demo env: https://demo-futures.kraken.com/
- OKX API v5: https://www.okx.com/docs-v5/en/
- Bybit V5 guide: https://bybit-exchange.github.io/docs/v5/guide
- Bybit rate limits: https://bybit-exchange.github.io/docs/v5/rate-limit
- Deribit API docs: https://docs.deribit.com/
- BitMEX REST API: https://www.bitmex.com/app/restAPI
- Gemini API docs + sandbox: https://docs.gemini.com/ and https://docs.gemini.com/get-started/sandbox
- KuCoin API docs: https://www.kucoin.com/docs-new/introduction
- Bitfinex API docs: https://docs.bitfinex.com/

Trading bot frameworks / libraries
- Freqtrade: https://github.com/freqtrade/freqtrade
- Hummingbot: https://github.com/hummingbot/hummingbot
- CCXT: https://github.com/ccxt/ccxt
- Vectorbt: https://github.com/polakowo/vectorbt
- Backtrader: https://github.com/mementum/backtrader
- QuantConnect LEAN: https://github.com/QuantConnect/Lean

Security / risk references
- OWASP API Security Top 10 (2023): https://owasp.org/API-Security/editions/2023/en/0x11-t10/
- OWASP Top 10 for LLM Apps: https://owasp.org/www-project-top-10-for-large-language-model-applications/
- NIST SP 800-57 (Key management): https://csrc.nist.gov/pubs/sp/800/57/pt1/r5/final

Market microstructure / backtest overfitting foundations
- Avellaneda & Stoikov (limit order book market making): https://people.orie.cornell.edu/sfs33/LimitOrderBook.pdf
- Almgren & Chriss (optimal execution / impact): https://quantitativebrokers.com/s/Optimal-Execution-of-Portfolio-Transaction-_-AlmgrenChriss-1999.pdf
- Bailey et al. (probability of backtest overfitting): https://www.davidhbailey.com/dhbpapers/backtest-prob.pdf
- Bailey & López de Prado (deflated Sharpe): https://www.davidhbailey.com/dhbpapers/deflated-sharpe.pdf
```

