import { of } from 'rxjs';
import { TestBed } from '@angular/core/testing';

import { OrdersComponent } from './orders.component';
import { OrdersService } from '../../services/orders.service';
import { WebsocketService } from '../../services/websocket.service';


describe('OrdersComponent', () => {
  it('should require limit price for limit orders', () => {
    const ordersService = {
      list: () => of([]),
      create: () => of({}),
      cancel: () => of({ id: '1', status: 'canceled' }),
    };
    const websocketService = {
      connect: () => of({}),
    };

    TestBed.configureTestingModule({
      imports: [OrdersComponent],
      providers: [
        { provide: OrdersService, useValue: ordersService },
        { provide: WebsocketService, useValue: websocketService },
      ],
    });

    const fixture = TestBed.createComponent(OrdersComponent);
    const component = fixture.componentInstance;
    fixture.detectChanges();

    component.form.patchValue({ order_type: 'limit', limit_price: null, requested_price: 50000 });
    component.submit();

    expect(component.formError.length).toBeGreaterThan(0);
  });
});
