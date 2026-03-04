import { Injectable } from '@angular/core';

import { ApiService } from './api.service';
import { Bot, BotCreateRequest, BotUpdateRequest } from '../shared/models/bot';

@Injectable({ providedIn: 'root' })
export class BotsService {
  constructor(private readonly api: ApiService) {}

  list() {
    return this.api.get<Bot[]>('/bots');
  }

  get(id: string) {
    return this.api.get<Bot>(`/bots/${id}`);
  }

  create(payload: BotCreateRequest) {
    return this.api.post<Bot>('/bots', payload);
  }

  update(id: string, payload: BotUpdateRequest) {
    return this.api.patch<Bot>(`/bots/${id}`, payload);
  }

  start(id: string) {
    return this.api.post<{ id: string; status: string }>(`/bots/${id}/start`, {});
  }

  stop(id: string) {
    return this.api.post<{ id: string; status: string }>(`/bots/${id}/stop`, {});
  }
}
