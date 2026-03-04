import { TestBed } from '@angular/core/testing';
import { HttpClientTestingModule, HttpTestingController } from '@angular/common/http/testing';

import { BotsService } from './bots.service';


describe('BotsService', () => {
  let service: BotsService;
  let httpMock: HttpTestingController;

  beforeEach(() => {
    TestBed.configureTestingModule({
      imports: [HttpClientTestingModule],
    });
    service = TestBed.inject(BotsService);
    httpMock = TestBed.inject(HttpTestingController);
  });

  afterEach(() => {
    httpMock.verify();
  });

  it('should call list bots endpoint', () => {
    service.list().subscribe();
    const req = httpMock.expectOne('/api/v1/bots');
    expect(req.request.method).toBe('GET');
    req.flush([]);
  });

  it('should call start endpoint', () => {
    service.start('bot-1').subscribe();
    const req = httpMock.expectOne('/api/v1/bots/bot-1/start');
    expect(req.request.method).toBe('POST');
    req.flush({ id: 'bot-1', status: 'running' });
  });
});
