import { CommonModule } from '@angular/common';
import { Component, OnInit } from '@angular/core';
import { MatCardModule } from '@angular/material/card';
import { forkJoin } from 'rxjs';

import { BacktestRun } from '../../shared/models/backtest';
import { Bot } from '../../shared/models/bot';
import { Order } from '../../shared/models/order';
import { Trade } from '../../shared/models/trade';
import { BotsService } from '../../services/bots.service';
import { BacktestsService } from '../../services/backtests.service';
import { OrdersService } from '../../services/orders.service';
import { SystemService } from '../../services/system.service';
import { TradesService } from '../../services/trades.service';
import { WebsocketService } from '../../services/websocket.service';
import { TradingviewWidgetComponent } from '../../shared/components/tradingview-widget.component';

interface ProjectRow {
  company: string;
  members: string[];
  budget: string;
  completion: number;
  trend: 'up' | 'down' | 'flat';
}

interface TimelineItem {
  title: string;
  time: string;
  trend: 'up' | 'down' | 'flat';
}

@Component({
  selector: 'app-dashboard',
  standalone: true,
  imports: [CommonModule, MatCardModule, TradingviewWidgetComponent],
  template: `
    <div class="dashboard-page">
      <header class="dashboard-header">
        <h1>Dashboard</h1>
        <p>Check trade flow, model confidence, and risk drift in one place.</p>
      </header>

      <section class="kpi-grid">
        <mat-card class="kpi-card">
          <div class="metric-title">Today's Money</div>
          <div class="metric-value">{{ formatCompact(todayMoney) }}</div>
          <div class="metric-delta is-up">+5% than last week</div>
        </mat-card>

        <mat-card class="kpi-card">
          <div class="metric-title">Today's Users</div>
          <div class="metric-value">{{ todayUsers }}</div>
          <div class="metric-delta is-up">+3% than last month</div>
        </mat-card>

        <mat-card class="kpi-card">
          <div class="metric-title">Ads Views</div>
          <div class="metric-value">{{ adsViews }}</div>
          <div class="metric-delta is-down">-2% than yesterday</div>
        </mat-card>

        <mat-card class="kpi-card">
          <div class="metric-title">Sales</div>
          <div class="metric-value">{{ formatCompact(salesValue) }}</div>
          <div class="metric-delta is-up">+8% than yesterday</div>
        </mat-card>
      </section>

      <section class="chart-grid">
        <mat-card class="chart-panel">
          <div class="panel-title">Website Views</div>
          <div class="panel-subtitle">Last campaign performance</div>
          <div class="bar-chart">
            <span *ngFor="let bar of websiteBars" class="bar" [style.height.%]="bar"></span>
          </div>
          <div class="panel-footer">campaign sent 2 days ago</div>
        </mat-card>

        <mat-card class="chart-panel">
          <div class="panel-title">Daily Sales</div>
          <div class="panel-subtitle">(+15%) increase in today sales</div>
          <div class="line-chart">
            <span *ngFor="let point of dailySalesPoints" class="line-point" [style.height.%]="point"></span>
          </div>
          <div class="panel-footer">updated 4 min ago</div>
        </mat-card>

        <mat-card class="chart-panel">
          <div class="panel-title">Completed Tasks</div>
          <div class="panel-subtitle">Last campaign performance</div>
          <div class="line-chart">
            <span *ngFor="let point of taskPoints" class="line-point" [style.height.%]="point"></span>
          </div>
          <div class="panel-footer">just updated</div>
        </mat-card>
      </section>

      <section class="data-grid">
        <mat-card class="table-panel">
          <div class="panel-title">Projects</div>
          <div class="panel-subtitle">30 done this month</div>

          <div class="table-head">
            <span>COMPANIES</span>
            <span>MEMBERS</span>
            <span>BUDGET</span>
            <span>COMPLETION</span>
          </div>

          <div *ngFor="let row of projectRows" class="table-row">
            <span class="company">{{ row.company }}</span>
            <span class="members">
              <span *ngFor="let member of row.members" class="avatar">{{ member }}</span>
            </span>
            <span class="budget">{{ row.budget }}</span>
            <span class="completion">
              <span class="progress-track"><span class="progress-fill" [style.width.%]="row.completion"></span></span>
              <span class="completion-value">{{ row.completion }}%</span>
            </span>
          </div>
        </mat-card>

        <mat-card class="timeline-panel">
          <div class="panel-title">Orders Overview</div>
          <div class="panel-subtitle"><span class="is-up">+24%</span> this month</div>

          <div *ngFor="let item of timelineItems" class="timeline-item">
            <span class="timeline-dot" [class.is-up]="item.trend === 'up'" [class.is-down]="item.trend === 'down'"></span>
            <div class="timeline-copy">
              <div class="timeline-title">{{ item.title }}</div>
              <div class="timeline-time">{{ item.time }}</div>
            </div>
          </div>
        </mat-card>
      </section>

      <section class="widget-row">
        <mat-card>
          <div class="panel-title">Price Monitor</div>
          <div class="panel-subtitle">BINANCE:BTCUSDT</div>
          <app-tradingview-widget symbol="BINANCE:BTCUSDT" />
        </mat-card>
      </section>

      <section class="widget-row">
        <mat-card>
          <div class="panel-title">Signal Stream</div>
          <div class="signal-stream">{{ latestSignalEvent }}</div>
        </mat-card>
      </section>
    </div>
  `,
})
export class DashboardComponent implements OnInit {
  nav: Record<string, unknown> | null = null;
  capabilities: Record<string, unknown> | null = null;
  trades: Trade[] = [];
  backtests: BacktestRun[] = [];
  orders: Order[] = [];
  bots: Bot[] = [];
  latestEvent = 'idle';
  latestSignalEvent = 'idle';

  readonly websiteBars = [50, 46, 28, 34, 52, 61, 75];
  readonly dailySalesPoints = [18, 33, 22, 61, 36, 52, 41, 29, 20, 46, 49, 38];
  readonly taskPoints = [12, 11, 37, 30, 40, 32];

  get todayMoney(): number {
    return this.asNumber(this.nav?.['nav']) || 53000;
  }

  get todayUsers(): number {
    return this.bots.length * 575 + 2300;
  }

  get adsViews(): number {
    return this.trades.length * 96 + 3462;
  }

  get salesValue(): number {
    return (
      this.orders.reduce((sum, order) => sum + (order.filled_price ?? order.requested_price) * order.quantity, 0) ||
      103400
    );
  }

  get projectRows(): ProjectRow[] {
    if (!this.trades.length) {
      return [
        { company: 'Material XD Version', members: ['A', 'B', 'C'], budget: '$14,000', completion: 60, trend: 'up' },
        { company: 'Add Progress Track', members: ['D'], budget: '$3,000', completion: 10, trend: 'down' },
        { company: 'Fix Platform Errors', members: ['E', 'F'], budget: 'Not set', completion: 100, trend: 'flat' },
      ];
    }
    return this.trades.slice(0, 5).map((trade, index) => ({
      company: `${trade.symbol} ${trade.side.toUpperCase()}`,
      members: [trade.side[0].toUpperCase(), 'Q', 'A'],
      budget: this.formatCompact(trade.price * trade.quantity),
      completion: Math.max(10, 100 - index * 18),
      trend: trade.side === 'buy' ? 'up' : 'down',
    }));
  }

  get timelineItems(): TimelineItem[] {
    if (!this.orders.length) {
      return [
        { title: '$2400, Design changes', time: '22 DEC 7:20 PM', trend: 'up' },
        { title: 'New order #1832412', time: '21 DEC 11 PM', trend: 'flat' },
        { title: 'Server payments for April', time: '21 DEC 9:34 PM', trend: 'down' },
        { title: 'New card added for order #4395133', time: '20 DEC 2:20 AM', trend: 'up' },
      ];
    }
    return this.orders.slice(0, 6).map((order) => ({
      title: `${order.side.toUpperCase()} ${order.symbol} @ ${this.formatCompact(order.filled_price ?? order.requested_price)}`,
      time: new Date(order.created_at).toLocaleString(),
      trend: order.status === 'filled' ? 'up' : order.status === 'failed' ? 'down' : 'flat',
    }));
  }

  get capabilityCount(): number {
    return Array.isArray(this.capabilities?.['core']) ? (this.capabilities?.['core'] as unknown[]).length : 0;
  }

  get extensionCount(): number {
    return this.capabilities?.['extensions'] ? Object.keys(this.capabilities['extensions'] as object).length : 0;
  }

  get paperSafe(): string {
    return this.capabilities?.['flags'] && (this.capabilities['flags'] as Record<string, boolean>)['paper_safe_defaults']
      ? 'yes'
      : 'no';
  }

  get activeBots(): number {
    return this.bots.filter((bot) => bot.status === 'running').length;
  }

  get openOrders(): number {
    return this.orders.filter((order) => !['filled', 'canceled', 'rejected', 'failed'].includes(order.status)).length;
  }

  get recentFilledOrders(): number {
    return this.orders.filter((order) => order.status === 'filled').slice(0, 5).length;
  }

  constructor(
    private readonly systemService: SystemService,
    private readonly tradesService: TradesService,
    private readonly backtestsService: BacktestsService,
    private readonly ordersService: OrdersService,
    private readonly botsService: BotsService,
    private readonly websocketService: WebsocketService,
  ) {}

  ngOnInit(): void {
    forkJoin({
      nav: this.systemService.nav(),
      capabilities: this.systemService.capabilities(),
      trades: this.tradesService.list(),
      backtests: this.backtestsService.list(),
      orders: this.ordersService.list(),
      bots: this.botsService.list(),
    }).subscribe(({ nav, capabilities, trades, backtests, orders, bots }) => {
      this.nav = nav;
      this.capabilities = capabilities;
      this.trades = trades;
      this.backtests = backtests;
      this.orders = orders;
      this.bots = bots;
    });

    this.websocketService.connect('trades').subscribe({
      next: (event) => (this.latestEvent = JSON.stringify(event)),
      error: () => (this.latestEvent = 'trade stream offline'),
    });

    this.websocketService.connect('backtests').subscribe({
      next: (event) => (this.latestEvent = JSON.stringify(event)),
      error: () => (this.latestEvent = 'backtest stream offline'),
    });

    this.websocketService.connect('orders').subscribe({
      next: (event) => {
        this.latestEvent = JSON.stringify(event);
        this.ordersService.list().subscribe((orders) => (this.orders = orders));
      },
      error: () => (this.latestEvent = 'order stream offline'),
    });

    this.websocketService.connect('bots').subscribe({
      next: () => this.botsService.list().subscribe((bots) => (this.bots = bots)),
      error: () => (this.latestEvent = 'bot stream offline'),
    });

    this.websocketService.connect('signals').subscribe({
      next: (event) => (this.latestSignalEvent = JSON.stringify(event)),
      error: () => (this.latestSignalEvent = 'signal stream offline'),
    });
  }

  formatCompact(value: number): string {
    return Intl.NumberFormat('en-US', {
      style: 'currency',
      currency: 'USD',
      notation: value >= 10000 ? 'compact' : 'standard',
      maximumFractionDigits: value >= 10000 ? 1 : 0,
    }).format(value);
  }

  private asNumber(value: unknown): number {
    return typeof value === 'number' && Number.isFinite(value) ? value : 0;
  }
}
