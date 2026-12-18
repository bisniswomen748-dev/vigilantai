name: Auto Update VigilantAI
on:
  schedule:
    - cron: '0 */2 * * *'
  workflow_dispatch:

permissions:
  contents: write

jobs:
  update-data:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: '3.11'
      - run: pip install requests
      - run: python update_500.py
      - run: python update_global.py
      - run: python vigilant_intelligence.py
      - run: |
          git config user.name "VigilantAI Bot"
          git config user.email "bot@vigilantai.com"
          git add vigilant_feed.json vigilant_feed.csv vigilant_global.json vigilant_12_intelligence.json
          git commit -m "Update otomatis data SEC, Global & 12-Layer Intelligence" || exit 0
          git push
