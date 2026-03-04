import { of } from 'rxjs';
import { TestBed } from '@angular/core/testing';

import { BotsComponent } from './bots.component';
import { BotsService } from '../../services/bots.service';
import { WebsocketService } from '../../services/websocket.service';


describe('BotsComponent', () => {
  it('should create payload from form and call create', () => {
    const createSpy = jasmine.createSpy('create').and.returnValue(of({}));
    const botsService = {
      list: () => of([]),
      create: createSpy,
      update: () => of({}),
      start: () => of({ id: '1', status: 'running' }),
      stop: () => of({ id: '1', status: 'stopped' }),
    };
    const websocketService = {
      connect: () => of({}),
    };

    TestBed.configureTestingModule({
      imports: [BotsComponent],
      providers: [
        { provide: BotsService, useValue: botsService },
        { provide: WebsocketService, useValue: websocketService },
      ],
    });

    const fixture = TestBed.createComponent(BotsComponent);
    const component = fixture.componentInstance;
    fixture.detectChanges();

    component.resetForm();
    component.saveBot();

    expect(createSpy).toHaveBeenCalled();
  });
});
