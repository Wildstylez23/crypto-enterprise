import { CommonModule } from '@angular/common';
import { Component, OnDestroy, OnInit } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatCardModule } from '@angular/material/card';
import { Subscription } from 'rxjs';

import { PlatformService } from '../../services/platform.service';
import { WebsocketService } from '../../services/websocket.service';
import { MarketRow } from '../../shared/models/platform';

@Component({
  selector: 'app-markets',
  standalone: true,
  imports: [CommonModule, MatCardModule, MatButtonModule],
  template: `
    <div class="page grid">
      <mat-card>
        <h2>Markten</h2>
        <p class="panel-subtitle">Real-time markttabel met sterkste bewegingen.</p>
        <div class="grid" style="grid-template-columns: repeat(auto-fit, minmax(240px, 1fr)); margin-top: 12px;">
          <div *ngFor="let item of movers" class="signal-stream">
            <div><strong>{{ item.symbol }}</strong></div>
            <div>{{ item.exchange }} · {{ item.source }}</div>
            <div [class.is-up]="item.pct_24h >= 0" [class.is-down]="item.pct_24h < 0">{{ item.pct_24h }}%</div>
          </div>
        </div>
        <div style="margin-top: 12px; display:flex; gap:8px;">
          <button mat-raised-button color="primary" type="button" (click)="refresh()">Vernieuwen</button>
          <button mat-button type="button" (click)="useExchange('binance')">Binance</button>
          <button mat-button type="button" (click)="useExchange('kraken')">Kraken</button>
          <button mat-button type="button" (click)="useExchange('coinbase')">Coinbase</button>
        </div>
      </mat-card>

      <mat-card class="table-panel">
        <div class="table-head" style="grid-template-columns: 1fr 1fr 1fr 1fr 1fr 1fr 1fr; min-width: 980px;">
          <span>Exchange</span>
          <span>Symbol</span>
          <span>Price</span>
          <span>24h %</span>
          <span>Volume</span>
          <span>Source</span>
          <span>Update</span>
        </div>
        <div
          *ngFor="let row of markets"
          class="table-row"
          style="grid-template-columns: 1fr 1fr 1fr 1fr 1fr 1fr 1fr; min-width: 980px;"
        >
          <span>{{ row.exchange }}</span>
          <span>{{ row.symbol }}</span>
          <span>{{ row.price | number: '1.2-6' }}</span>
          <span [class.is-up]="row.pct_24h >= 0" [class.is-down]="row.pct_24h < 0">{{ row.pct_24h }}%</span>
          <span>{{ row.volume_24h | number: '1.0-2' }}</span>
          <span>{{ row.source }}</span>
          <span>{{ row.updated_at | date: 'shortTime' }}</span>
        </div>
      </mat-card>
    </div>
  `,
})
export class MarketsComponent implements OnInit, OnDestroy {
  markets: MarketRow[] = [];
  movers: MarketRow[] = [];
  exchange = 'binance';

  private readonly subscriptions = new Subscription();

  constructor(
    private readonly platformService: PlatformService,
    private readonly websocketService: WebsocketService,
  ) {}

  ngOnInit(): void {
    this.refresh();
    this.subscriptions.add(
      this.websocketService.connect('markets').subscribe(() => {
        this.refresh();
      }),
    );
  }

  ngOnDestroy(): void {
    this.subscriptions.unsubscribe();
  }

  useExchange(exchange: string): void {
    this.exchange = exchange;
    this.refresh();
  }

  refresh(): void {
    this.platformService.marketSnapshot(this.exchange, 60).subscribe((response) => {
      this.markets = response.items;
    });
    this.platformService.marketMovers(this.exchange, 6).subscribe((response) => {
      this.movers = response.items;
    });
  }
}
