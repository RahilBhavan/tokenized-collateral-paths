# Tokenized-stock collateral: who can move the price

Question: for every lending market that accepts a tokenized stock as collateral (Morpho on Base and Ethereum, Kamino on Solana for xStocks, Aave if listed, Coinbase's Base stock tokens, others found), what is the full price path (oracle x wrapper exchange rate x multiplier), who can change each input, whether jumps are capped, and what the timelock is? Reference incidents: Edel Finance wGOOGLx (about 2026-07, wrapper exchange rate manipulated while the oracle was right; news-only, verify) and Ostium (oracle signer compromise, Galaxy write-up). Build: read-only Foundry/viem scripts per market, a trust-assumption table, one diagram per pattern, and the two incidents as reference cases. Kill test: if fewer than 5 such markets exist, do one in-depth review of Coinbase Base stock tokens instead. HARD GATE: if you find a live exploitable flaw, stop public work on it, write it only to a private ignored file data/PRIVATE-DISCLOSURE.md, and flag it for Rahil; never put it in docs, posts or commits. No mainnet or fork transactions that touch value; local fork simulation is allowed.

## Shared rules (all six RWA A-tier projects)

Origin: Rahil asked on 2026-11-26 for each A-tier RWA/tokenization idea to be built as its own project. GPT-6.2 Astra orchestrates; GPT-6.2 Sol builds through the approved delegation workflow. Document everything. Those sources came from snippet-level search: re-verify every number, date and quote against the primary source before relying on it.

Purpose: a public-quality, reproducible finding Rahil can post on X (RWA & tokenization lane) and show to RWA/crypto employers (Coinbase tokenization/RWA first). It is mechanism analysis, not investment, legal or tax advice.

Authority:
- Allowed: local code, local git commits, keyless public RPC reads (PublicNode, chain public endpoints), public web pages and filings, read-only copies of approved internal research data.
- GitHub publication of this project is authorized only for Astra after all publication gates pass. If anything concerning or uncertain turns up in the passive publication security check, flag it privately to Rahil and hold publication. The implementation role may prepare local commits and rewrite unpublished history for that gate. This authority applies only to publication of this project.
- Separate approval from Rahil is required for X posting or scheduling, outreach, transactions, paid APIs or keys, and timers. Read-only scripts may run manually in a bounded session. This slice has no such approval.
- Approved internal research copies are read only. Copy the SQLite database into ignored `data/` before querying. Leave the source database and timers untouched. Paid tracing is outside this project's authority.
- Heavy test suites or long data pulls: use the shared workload scheduler for local validation.
- Keep large scratch work on disk in a task-specific directory. Delete only the directory created for the task.

Process:
1. Week-1 kill test first. If it fails, write the narrower finding (or why to drop) in `docs/RESULTS.md`, and stop.
2. Build in small vertical slices, with tests for observable behaviour. Pin blocks, dates and source snapshots so results reproduce.
3. Separate five evidence layers on every claim: issuer statement, legal or offering terms, arithmetic, onchain fact, interpretation.
4. One independent review of the finished result by a different model family from the builder (e.g. Claude Sonnet or Opus via `delegate_task`), checking the numbers and the code. Repair limit: 1 round.

Required documentation (keep current, commit as you go):
- `README.md`: question, one-line answer, how to reproduce, limits.
- `docs/METHOD.md`: data sources, contracts and addresses (with issuer-doc citations), classification rules, pinned blocks and dates.
- `docs/RESULTS.md`: findings with numbers, each traced to a command or source; what is unknown.
- `docs/SOURCES.md`: every source URL, access date, which claim it supports, primary/secondary.
- `docs/DECISIONS.md`: dated decisions and why, including dead ends.
- `STATE.md`: next action first, under 3,000 characters, rewritten in place.
- `posts/DRAFTS.md`: 3–5 draft X posts (text, at most 20 words on any card image, the point visible at a glance), each number linked to RESULTS. Drafts only; Rahil posts.
- `HANDOFF.md` at the end: DONE / PARTLY DONE / NOT DONE, what was proven and how, what was not checked, and Rahil's decisions.

Stopping: stop at HANDOFF.md, or when blocked on something only Rahil can do. Report the blocker once.
