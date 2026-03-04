export interface Order {
  id: string;
  bot_id: string | null;
  symbol: string;
  exchange_name: string;
  side: 'buy' | 'sell';
  order_type: 'market' | 'limit' | 'stop';
  status: string;
  execution_mode: 'paper' | 'live';
  quantity: number;
  requested_price: number;
  limit_price: number | null;
  stop_price: number | null;
  filled_quantity: number;
  filled_price: number | null;
  exchange_order_id: string | null;
  risk_snapshot: Record<string, unknown>;
  compliance_snapshot: Record<string, unknown>;
  metadata_json: Record<string, unknown>;
  error_message: string | null;
  created_at: string;
  updated_at: string;
}

export interface OrderCreateRequest {
  symbol: string;
  exchange_name: string;
  side: 'buy' | 'sell';
  order_type: 'market' | 'limit' | 'stop';
  execution_mode: 'paper' | 'live';
  quantity: number;
  requested_price: number;
  limit_price?: number | null;
  stop_price?: number | null;
  bot_id?: string | null;
  metadata_json?: Record<string, unknown>;
}

export interface OrderCancelResponse {
  id: string;
  status: string;
}
