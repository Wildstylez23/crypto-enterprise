import { Injectable } from '@angular/core';
import { Observable, Subject } from 'rxjs';

import { environment } from '../../environments/environment';

export type WebsocketChannel = 'trades' | 'backtests' | 'orders' | 'bots' | 'signals' | 'markets';

interface SocketState {
  channel: WebsocketChannel;
  subject: Subject<unknown>;
  socket: WebSocket | null;
  reconnectAttempts: number;
  manuallyClosed: boolean;
}

@Injectable({ providedIn: 'root' })
export class WebsocketService {
  private states = new Map<WebsocketChannel, SocketState>();

  connect(channel: WebsocketChannel): Observable<unknown> {
    let state = this.states.get(channel);
    if (!state) {
      state = {
        channel,
        subject: new Subject<unknown>(),
        socket: null,
        reconnectAttempts: 0,
        manuallyClosed: false,
      };
      this.states.set(channel, state);
      this.openSocket(state);
    }
    return state.subject.asObservable();
  }

  disconnect(channel: WebsocketChannel): void {
    const state = this.states.get(channel);
    if (!state) {
      return;
    }
    state.manuallyClosed = true;
    state.socket?.close();
    state.socket = null;
    state.subject.complete();
    this.states.delete(channel);
  }

  private openSocket(state: SocketState): void {
    const protocol = window.location.protocol === 'https:' ? 'wss' : 'ws';
    const socket = new WebSocket(`${protocol}://${window.location.host}${environment.wsBasePath}/${state.channel}`);
    state.socket = socket;

    socket.onopen = () => {
      state.reconnectAttempts = 0;
    };

    socket.onmessage = (event) => {
      try {
        state.subject.next(JSON.parse(event.data));
      } catch {
        state.subject.next(event.data);
      }
    };

    socket.onerror = () => {
      state.subject.next({ channel: state.channel, type: 'error', detail: 'socket_error' });
    };

    socket.onclose = () => {
      state.socket = null;
      if (state.manuallyClosed) {
        return;
      }
      const backoffMs = Math.min(10000, 500 * Math.pow(2, state.reconnectAttempts));
      state.reconnectAttempts += 1;
      setTimeout(() => {
        if (!state.manuallyClosed) {
          this.openSocket(state);
        }
      }, backoffMs);
    };
  }
}
