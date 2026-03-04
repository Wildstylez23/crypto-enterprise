import { TestBed } from '@angular/core/testing';
import { HttpClientTestingModule, HttpTestingController } from '@angular/common/http/testing';

import { OrdersService } from './orders.service';


describe('OrdersService', () => {
  let service: OrdersService;
  let httpMock: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({
      imports: [HttpClientTestingModule],
    });
    service = TestBed.inject(OrdersService);
    httpMock = TestBed.inject(HttpTestingController);
  });

  afterEach(() => {
    httpMock.verify();
  });

  it('should call list orders endpoint', () => {
    service.list().subscribe();
    const req = httpMock.expectOne('/api/v1/orders');
    expect(req.request.method).toBe('GET');
    req.flush([]);
  });

  it('should call create order endpoint', () => {
    service
      .create({
        symbol: 'BTC/USDT',
        exchange_name: 'binance',
        side: 'buy',
        order_type: 'market',
        execution_mode: 'paper',
        quantity: 0.1,
        requested_price: 50000,
      })
      .subscribe();
    const req = httpMock.expectOne('/api/v1/orders');
    expect(req.request.method).toBe('POST');
    req.flush({});
  });
});
