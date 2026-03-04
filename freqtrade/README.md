# Freqtrade Workspace

This directory holds Freqtrade-specific artifacts.

Expected layout:

```text
freqtrade/
└── user_data/
    ├── config.json
    └── strategies/
```

Use the official container to initialize config and strategies:

```bash
make freqtrade-init
```

Then adapt `user_data/config.json` and strategy files to your exchange, pairlist, timeframe, and risk settings.
