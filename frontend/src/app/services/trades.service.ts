import { Injectable } from '@angular/core';

import { ApiService } from './api.service';
import { Trade } from '../shared/models/trade';

@Injectable({ providedIn: 'root' })
export class TradesService {
  constructor(private readonly api: ApiService) {}

  list() {
    return this.api.get<Trade[]>('/trades');
  }
}
