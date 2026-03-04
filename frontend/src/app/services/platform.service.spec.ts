import { TestBed } from '@angular/core/testing';
import { HttpClientTestingModule, HttpTestingController } from '@angular/common/http/testing';

import { PlatformService } from './platform.service';

describe('PlatformService', () => {
  let service: PlatformService;
  let httpMock: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({
      imports: [HttpClientTestingModule],
    });
    service = TestBed.inject(PlatformService);
    httpMock = TestBed.inject(HttpTestingController);
  });

  afterEach(() => {
    httpMock.verify();
  });

  it('should call engine status endpoint', () => {
    service.engineStatus().subscribe();
    const req = httpMock.expectOne('/api/v1/engine/status');
    expect(req.request.method).toBe('GET');
    req.flush({
      running: false,
      ai_enabled: true,
      kill_switch_active: false,
      last_action: 'initialized',
      updated_at: new Date().toISOString(),
    });
  });

  it('should call markets snapshot endpoint', () => {
    service.marketSnapshot('binance', 10).subscribe();
    const req = httpMock.expectOne('/api/v1/markets?limit=10&exchange=binance');
    expect(req.request.method).toBe('GET');
    req.flush({ items: [] });
  });
});
