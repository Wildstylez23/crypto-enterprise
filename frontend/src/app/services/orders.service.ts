import { Injectable } from '@angular/core';

import { ApiService } from './api.service';
import { Order, OrderCancelResponse, OrderCreateRequest } from '../shared/models/order';

@Injectable({ providedIn: 'root' })
export class OrdersService {
  constructor(private readonly api: ApiService) {}

  list() {
    return this.api.get<Order[]>('/orders');
  }

  get(id: string) {
    return this.api.get<Order>(`/orders/${id}`);
  }

  create(payload: OrderCreateRequest) {
    return this.api.post<Order>('/orders', payload);
  }

  cancel(id: string) {
    return this.api.post<OrderCancelResponse>(`/orders/${id}/cancel`, {});
  }
}
