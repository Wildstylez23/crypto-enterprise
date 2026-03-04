export interface Trade {
  id: string;
  symbol: string;
  side: string;
  quantity: number;
  price: number;
  source: string;
  metadata_json: Record<string, unknown>;
  order_id?: string | null;
  bot_id?: string | null;
  execution_mode?: string | null;
  exchange_name?: string | null;
  created_at: string;
}
