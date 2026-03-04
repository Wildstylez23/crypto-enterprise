import { Injectable } from '@angular/core';

import { ApiService } from './api.service';
import { SignalQueueResponse } from '../shared/models/signal';

@Injectable({ providedIn: 'root' })
export class SignalsService {
  constructor(private readonly api: ApiService) {}

  queueTradingView(payload: Record<string, unknown>) {
    return this.api.post<SignalQueueResponse>('/signals/tradingview', payload);
  }

  queueAI(payload: Record<string, unknown>) {
    return this.api.post<SignalQueueResponse>('/signals/ai', payload);
  }
}
