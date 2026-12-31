# DaDa Memory Core — open-source release v0.1
A minimal, dependency-free evidence journal for evaluating persistent multi-agent research memories. It is a standalone implementation inspired by the experimental DaDa Cyrus Cognitive Memory Lab.
 
## Problem
Stateful AI systems need traceable, bounded evidence retrieval, not merely longer text histories. This prototype provides:
- role-isolated immutable records and deterministic verification;
- explicit as-of timestamps to avoid leaking later observations into earlier decisions;
- idempotent imports and conflicting duplicate rejection;
- first-class abstention, decision, outcome and reviewed lesson records.
 
## Use
```python
from memory_core import Memory
m = Memory(":memory:")
m.append("analyst-a", "demo-1", "ABSTENTION", "2020-01-01T00:00:00Z", {"reason": "synthetic example"})
print(m.recall("analyst-a", "2020-01-02T00:00:00Z"))
print(m.verify())
m.close()
```
Run `python -B -m unittest -v test_memory_core`.
 
## Limits
Research code only. Role partitioning is a retrieval policy, not a multi-tenant authentication boundary. Hash chains detect some changes but do not protect against privileged rewriting of the entire database. Timestamps must come from an independently trusted capture system; no real records included. No model API, market data, trading, execution or financial advice functionality.
 
## Roadmap
Signed external checkpoint receipts, dataset-independent prospective evaluation harness, fuzz testing, robust ingestion validation, documentation and reproducible release workflow. The funding request is for engineering, code review, regression and synthetic evaluation, not trading capital. The public component is deliberately separate from private user systems, market data, prompts and credentials.
 
License: MIT. See LICENSE.
