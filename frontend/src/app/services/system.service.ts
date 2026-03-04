import { Injectable } from '@angular/core';

import { ApiService } from './api.service';

@Injectable({ providedIn: 'root' })
export class SystemService {
  constructor(private readonly api: ApiService) {}

  capabilities() {
    return this.api.get<Record<string, unknown>>('/system/capabilities');
  }

  nav() {
    return this.api.get<Record<string, unknown>>('/system/nav');
  }

  institutional() {
    return this.api.get<Record<string, unknown>>('/system/institutional');
  }
}
