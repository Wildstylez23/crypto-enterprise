export interface EngineStatus {
  running: boolean;
  ai_enabled: boolean;
  kill_switch_active: boolean;
  last_action: string;
  updated_at: string;
}

export interface MarketRow {
  exchange: string;
  symbol: string;
  price: number;
  pct_24h: number;
  volume_24h: number;
  source: string;
  updated_at: string;
}

export interface NewsItem {
  title: string;
  url: string;
  source: string;
  published_at: string;
}

export interface Wallet {
  id: string;
  name: string;
  currency: string;
  mode: string;
  balance: number;
  created_at: string;
  updated_at?: string;
}

export interface ExchangeLink {
  id: string;
  exchange: string;
  account_label: string;
  mode: string;
  required_for_green: boolean;
  has_key: boolean;
  has_secret: boolean;
  has_passphrase: boolean;
  status: string;
  updated_at: string;
}

export interface AlertItem {
  id: string;
  name: string;
  status: string;
  severity: string;
  condition: string;
  created_at: string;
  updated_at?: string;
}

export interface PortfolioValue {
  value_usd: number;
  value_eur: number;
  fx_source: string;
  updated_at: string;
}

export interface PortfolioFx {
  eur_to_usd: number;
  usd_to_eur: number;
  source: string;
  updated_at: string;
}

export interface PortfolioBreakdownRow {
  type: string;
  source: string;
  value_usd: number;
  value_eur: number;
  mark_price: number;
  updated_at: string;
}

export interface ReportRow {
  id: string;
  name: string;
  status: string;
  generated_at: string;
}

export interface ChartOpportunity {
  symbol: string;
  type: string;
  confidence: number;
}

export interface ChartRecommendation {
  symbol: string;
  buy_threshold: number;
  sell_threshold: number;
  momentum_window: number;
}
