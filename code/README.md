# CampaignIQ
Evidence-backed deterministic campaign decision agent, Python 3.12, no runtime model API dependencies.

From the repository root run:
    python code/main.py

This generates output.csv and build/campaigniq/ with scored traces and review flags.
For a clean extracted code.zip, place its contents in code/ next to the supplied dataset/ and use the same command.

Run independent audit:
    python code/campaigniq_evaluate.py --output output.csv

Worked-example benchmark:
    python code/campaigniq_baseline.py --requests sample_marketing_requests.csv --out build/sample
    python code/campaigniq_benchmark.py

The agent joins case-specific scopes, delivery records and latest visible outcome/secondary snapshots. It ranks confirmed eligible placements by qualifying yield or contribution, respecting known caps and signed booking constraints. Completed comparisons are reconstructed by assigned delivery IDs; descriptive evidence does not establish causal isolation. Pending outcomes are distinct from confirmed zero.

Limitations: creative copy and segment measurements are available, but visual content is not comprehensively verified. Special request constraints and semantic correctness are not fully evaluated. The local evaluator is not official HackerRank scoring. No runtime model calls; deterministic output given identical inputs and Python environment. Do not treat candidate archives as final until reviewed.
