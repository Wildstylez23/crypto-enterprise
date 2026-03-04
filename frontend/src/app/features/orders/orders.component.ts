import { CommonModule } from '@angular/common';
import { Component, OnDestroy, OnInit } from '@angular/core';
import { FormsModule } from '@angular/forms';
import { Router } from '@angular/router';
import { Subscription, forkJoin } from 'rxjs';

import { OrdersService } from '../../services/orders.service';
import { PlatformService } from '../../services/platform.service';
import { TradesService } from '../../services/trades.service';
import { WebsocketService } from '../../services/websocket.service';
import { Order } from '../../shared/models/order';
import { EngineStatus } from '../../shared/models/platform';
import { Trade } from '../../shared/models/trade';

@Component({
  selector: 'app-orders',
  standalone: true,
  imports: [CommonModule, FormsModule],
  template: `
    <div class="orders-screen">
      <section class="orders-title-card">
        <div>
          <h1>Orders</h1>
          <p>Engine actief op http://127.0.0.1:18000 (browser) | MCP gestopt</p>
        </div>
        <div class="title-actions">
          <button type="button" class="btn btn-muted" (click)="engineRefresh()">Vernieuwen</button>
          <button type="button" class="btn btn-primary" (click)="engineStart()">Engine Starten</button>
          <button type="button" class="btn btn-danger" (click)="engineStop()">Engine Stoppen</button>
        </div>
      </section>

      <section class="orders-filter-card">
        <div class="filter-field">
          <label>Scope</label>
          <select [(ngModel)]="scope">
            <option value="all">Alle exchanges</option>
            <option value="binance">Binance</option>
            <option value="kraken">Kraken</option>
            <option value="coinbase">Coinbase</option>
          </select>
        </div>

        <div class="filter-field">
          <label>Search</label>
          <input [(ngModel)]="search" type="text" placeholder="Zoek bot/symbool/event" />
        </div>

        <div class="filter-field">
          <label>Van</label>
          <input [(ngModel)]="dateFrom" type="text" placeholder="dd-mm-jjjj" />
        </div>

        <div class="filter-field">
          <label>Tot</label>
          <input [(ngModel)]="dateTo" type="text" placeholder="dd-mm-jjjj" />
        </div>

        <div class="currency-toggle">
          <button type="button" [class.is-active]="currency === 'USD'" (click)="setCurrency('USD')">USD</button>
          <button type="button" [class.is-active]="currency === 'EUR'" (click)="setCurrency('EUR')">EUR</button>
        </div>

        <button type="button" class="shortcut-btn" (click)="search = ''">Ctrl+K</button>
      </section>

      <section class="orders-actions">
        <button type="button" class="btn btn-wide btn-muted" (click)="navigate('/bots')">Create Bot</button>
        <button type="button" class="btn btn-wide btn-muted" (click)="navigate('/alerts')">Create Alert</button>
        <button type="button" class="btn btn-wide btn-muted" (click)="navigate('/rapporten')">Exports</button>
        <button type="button" class="btn btn-wide btn-danger" (click)="killSwitch()">Kill Switch</button>
      </section>

      <div class="orders-banner" [class.is-danger]="bannerType === 'danger'">{{ bannerMessage }}</div>

      <section class="orders-panel">
        <h2>Orders</h2>
        <ng-container *ngIf="filteredOrders.length > 0; else noOrders">
          <table>
            <thead>
              <tr>
                <th>Symbool</th>
                <th>Side</th>
                <th>Type</th>
                <th>Status</th>
                <th>Prijs</th>
              </tr>
            </thead>
            <tbody>
              <tr *ngFor="let order of filteredOrders">
                <td>{{ order.symbol }}</td>
                <td>{{ order.side }}</td>
                <td>{{ order.order_type }}</td>
                <td>{{ order.status }}</td>
                <td>{{ order.filled_price ?? order.requested_price }}</td>
              </tr>
            </tbody>
          </table>
        </ng-container>
        <ng-template #noOrders>
          <p class="empty-state">Nog geen data beschikbaar.</p>
        </ng-template>
      </section>

      <section class="orders-panel">
        <h2>Fills</h2>
        <ng-container *ngIf="fills.length > 0; else noFills">
          <table>
            <thead>
              <tr>
                <th>Symbool</th>
                <th>Side</th>
                <th>Prijs</th>
                <th>Bron</th>
              </tr>
            </thead>
            <tbody>
              <tr *ngFor="let fill of fills">
                <td>{{ fill.symbol }}</td>
                <td>{{ fill.side }}</td>
                <td>{{ fill.price }}</td>
                <td>{{ fill.source }}</td>
              </tr>
            </tbody>
          </table>
        </ng-container>
        <ng-template #noFills>
          <p class="empty-state">Nog geen data beschikbaar.</p>
        </ng-template>
      </section>
    </div>
  `,
})
export class OrdersComponent implements OnInit, OnDestroy {
  scope = 'all';
  search = '';
  dateFrom = '';
  dateTo = '';
  currency: 'USD' | 'EUR' = 'USD';

  orders: Order[] = [];
  fills: Trade[] = [];
  engine: EngineStatus | null = null;

  bannerMessage = 'Engine gestart.';
  bannerType: 'success' | 'danger' = 'success';

  private readonly subscriptions = new Subscription();

  constructor(
    private readonly router: Router,
    private readonly ordersService: OrdersService,
    private readonly tradesService: TradesService,
    private readonly platformService: PlatformService,
    private readonly websocketService: WebsocketService,
  ) {}

  get filteredOrders(): Order[] {
    return this.orders.filter((order) => {
      const scopeMatch = this.scope === 'all' || order.exchange_name.toLowerCase() === this.scope;
      const searchValue = this.search.trim().toLowerCase();
      const searchMatch =
        searchValue.length === 0 ||
        order.symbol.toLowerCase().includes(searchValue) ||
        order.side.toLowerCase().includes(searchValue) ||
        order.order_type.toLowerCase().includes(searchValue) ||
        order.status.toLowerCase().includes(searchValue);
      return scopeMatch && searchMatch;
    });
  }

  ngOnInit(): void {
    this.load();

    this.subscriptions.add(
      this.websocketService.connect('orders').subscribe(() => {
        this.loadOrders();
      }),
    );

    this.subscriptions.add(
      this.websocketService.connect('trades').subscribe(() => {
        this.loadFills();
      }),
    );
  }

  ngOnDestroy(): void {
    this.subscriptions.unsubscribe();
  }

  navigate(path: string): void {
    void this.router.navigateByUrl(path);
  }

  setCurrency(currency: 'USD' | 'EUR'): void {
    this.currency = currency;
  }

  engineRefresh(): void {
    this.platformService.engineRefresh('operator').subscribe({
      next: (status) => {
        this.engine = status;
        this.setBanner('Engine vernieuwd.', 'success');
      },
      error: () => this.setBanner('Engine refresh mislukt.', 'danger'),
    });
  }

  engineStart(): void {
    this.platformService.engineStart('operator').subscribe({
      next: (status) => {
        this.engine = status;
        this.setBanner('Engine gestart.', 'success');
      },
      error: () => this.setBanner('Engine starten mislukt.', 'danger'),
    });
  }

  engineStop(): void {
    this.platformService.engineStop('operator').subscribe({
      next: (status) => {
        this.engine = status;
        this.setBanner('Engine gestopt.', 'danger');
      },
      error: () => this.setBanner('Engine stoppen mislukt.', 'danger'),
    });
  }

  killSwitch(): void {
    this.platformService.engineKillSwitch('operator').subscribe({
      next: (status) => {
        this.engine = status;
        this.setBanner('Kill switch geactiveerd.', 'danger');
      },
      error: () => this.setBanner('Kill switch actie mislukt.', 'danger'),
    });
  }

  private load(): void {
    this.subscriptions.add(
      forkJoin({
        orders: this.ordersService.list(),
        fills: this.tradesService.list(),
        engine: this.platformService.engineStatus(),
      }).subscribe({
        next: ({ orders, fills, engine }) => {
          this.orders = orders;
          this.fills = fills;
          this.engine = engine;
          if (engine.running) {
            this.setBanner('Engine gestart.', 'success');
          }
        },
        error: () => {
          this.setBanner('Data laden mislukt.', 'danger');
        },
      }),
    );
  }

  private loadOrders(): void {
    this.subscriptions.add(
      this.ordersService.list().subscribe((orders) => {
        this.orders = orders;
      }),
    );
  }

  private loadFills(): void {
    this.subscriptions.add(
      this.tradesService.list().subscribe((fills) => {
        this.fills = fills;
      }),
    );
  }

  private setBanner(message: string, type: 'success' | 'danger'): void {
    this.bannerMessage = message;
    this.bannerType = type;
  }
}
