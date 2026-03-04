export interface Bot {
  id: string;
  name: string;
  status: string;
  enabled: boolean;
  exchange_name: string;
  symbols_json: string[];
  signal_sources_json: string[];
  min_confidence: number;
  execution_mode: 'paper' | 'live';
  order_type: 'market' | 'limit' | 'stop';
  order_notional_usd: number;
  last_error: string | null;
  last_seen_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface BotCreateRequest {
  name: string;
  enabled: boolean;
  exchange_name: string;
  symbols: string[];
  signal_sources: string[];
  min_confidence: number;
  execution_mode: 'paper' | 'live';
  order_type: 'market' | 'limit' | 'stop';
  order_notional_usd: number;
}

export interface BotUpdateRequest {
  name?: string;
  enabled?: boolean;
  exchange_name?: string;
  symbols?: string[];
  signal_sources?: string[];
  min_confidence?: number;
  execution_mode?: 'paper' | 'live';
  order_type?: 'market' | 'limit' | 'stop';
  order_notional_usd?: number;
}
