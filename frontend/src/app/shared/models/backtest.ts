export interface BacktestRun {
  id: string;
  strategy_name: string;
  symbol: string;
  timeframe: string;
  status: string;
  engine: string;
  start_date: string;
  end_date: string;
  parameters: Record<string, unknown>;
  result_summary?: Record<string, unknown> | null;
  error_message?: string | null;
  created_at: string;
  updated_at: string;
}
