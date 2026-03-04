import { Injectable } from '@angular/core';

import { ApiService } from './api.service';
import { BacktestRun } from '../shared/models/backtest';

@Injectable({ providedIn: 'root' })
export class BacktestsService {
  constructor(private readonly api: ApiService) {}

  list() {
    return this.api.get<BacktestRun[]>('/backtests');
  }

  create(payload: unknown) {
    return this.api.post<BacktestRun>('/backtests', payload);
  }
}
