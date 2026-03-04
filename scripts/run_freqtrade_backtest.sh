#!/usr/bin/env bash
set -euo pipefail

mkdir -p freqtrade/user_data/strategies

echo "Running Freqtrade shell backtest..."
docker compose run --rm freqtrade backtesting   --config /freqtrade/user_data/config.json   --strategy-path /freqtrade/user_data/strategies   --strategy EnterpriseTraderStrategy   --timeframe 1h
