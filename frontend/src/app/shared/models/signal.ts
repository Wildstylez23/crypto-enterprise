export interface SignalEvent {
  signal_id: string;
  source: string;
  symbol: string;
  direction: string;
  confidence: number;
  price: number;
  metadata?: Record<string, unknown>;
  created_at?: string;
}

export interface SignalQueueResponse {
  signal_id: string;
  queued: boolean;
}
