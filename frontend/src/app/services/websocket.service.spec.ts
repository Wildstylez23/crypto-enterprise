import { fakeAsync, TestBed, tick } from '@angular/core/testing';

import { WebsocketService } from './websocket.service';


describe('WebsocketService', () => {
  let originalWebSocket: typeof window.WebSocket;

  beforeEach(() => {
    originalWebSocket = window.WebSocket;
  });

  afterEach(() => {
    window.WebSocket = originalWebSocket;
  });

  it('should connect to a channel and receive messages', fakeAsync(() => {
    const messageHandlers: Array<(event: MessageEvent) => void> = [];

    class FakeSocket {
      onopen: (() => void) | null = null;
      onmessage: ((event: MessageEvent) => void) | null = null;
      onerror: (() => void) | null = null;
      onclose: (() => void) | null = null;

      constructor(_: string) {
        setTimeout(() => this.onopen?.(), 0);
        messageHandlers.push((event: MessageEvent) => this.onmessage?.(event));
      }

      close() {
        this.onclose?.();
      }
    }

    // eslint-disable-next-line @typescript-eslint/no-explicit-any
    window.WebSocket = FakeSocket as any;

    TestBed.configureTestingModule({});
    const service = TestBed.inject(WebsocketService);

    let payload: unknown;
    service.connect('orders').subscribe((event) => {
      payload = event;
    });

    tick(1);
    messageHandlers[0](new MessageEvent('message', { data: JSON.stringify({ hello: 'world' }) }));
    expect(payload).toEqual({ hello: 'world' });
  }));
});
