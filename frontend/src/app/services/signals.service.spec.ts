import { TestBed } from '@angular/core/testing';
import { HttpClientTestingModule, HttpTestingController } from '@angular/common/http/testing';

import { SignalsService } from './signals.service';


describe('SignalsService', () => {
  let service: SignalsService;
  let httpMock: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({
      imports: [HttpClientTestingModule],
    });
    service = TestBed.inject(SignalsService);
    httpMock = TestBed.inject(HttpTestingController);
  });

  afterEach(() => {
    httpMock.verify();
  });

  it('should queue tradingview signal', () => {
    service.queueTradingView({ symbol: 'BTC/USDT' }).subscribe();
    const req = httpMock.expectOne('/api/v1/signals/tradingview');
    expect(req.request.method).toBe('POST');
    req.flush({ signal_id: 'sig-1', queued: true });
  });

  it('should queue ai signal', () => {
    service.queueAI({ symbol: 'BTC/USDT', features: [0.1] }).subscribe();
    const req = httpMock.expectOne('/api/v1/signals/ai');
    expect(req.request.method).toBe('POST');
    req.flush({ signal_id: 'sig-2', queued: true });
  });
});
