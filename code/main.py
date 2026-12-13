"""CampaignIQ entry point; run from checkout root."""
import shutil
from pathlib import Path
from campaigniq_baseline import main

if __name__ == '__main__':
    main()
    # Default invocation generates the official root-level CSV from the actual run.
    import sys
    if len(sys.argv)==1:
        shutil.copy2(Path('build/campaigniq/baseline_output.csv'), Path('output.csv'))
