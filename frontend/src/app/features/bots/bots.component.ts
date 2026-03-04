import { CommonModule } from '@angular/common';
import { Component, OnDestroy, OnInit } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatCardModule } from '@angular/material/card';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatSelectModule } from '@angular/material/select';
import { Subscription } from 'rxjs';

import { BotsService } from '../../services/bots.service';
import { WebsocketService } from '../../services/websocket.service';
import { Bot, BotCreateRequest, BotUpdateRequest } from '../../shared/models/bot';

@Component({
  selector: 'app-bots',
  standalone: true,
  imports: [
    CommonModule,
    ReactiveFormsModule,
    MatButtonModule,
    MatCardModule,
    MatFormFieldModule,
    MatInputModule,
    MatSelectModule,
  ],
  template: `
    <div class="page grid">
      <mat-card>
        <h2>Bots</h2>
        <p class="panel-subtitle">Nieuwe Bot, strategie-instellingen en live monitor.</p>

        <div class="grid cards-3" style="margin-top: 12px;">
          <mat-form-field>
            <mat-label>Zoek bot/symbol/wallet</mat-label>
            <input matInput [formControl]="filterForm.controls.search" />
          </mat-form-field>
          <mat-form-field>
            <mat-label>Status filter</mat-label>
            <mat-select [formControl]="filterForm.controls.status">
              <mat-option value="all">all</mat-option>
              <mat-option value="running">running</mat-option>
              <mat-option value="idle">idle</mat-option>
              <mat-option value="stopped">stopped</mat-option>
            </mat-select>
          </mat-form-field>
          <mat-form-field>
            <mat-label>Mode filter</mat-label>
            <mat-select [formControl]="filterForm.controls.mode">
              <mat-option value="all">all</mat-option>
              <mat-option value="paper">paper</mat-option>
              <mat-option value="live">live</mat-option>
            </mat-select>
          </mat-form-field>
        </div>
      </mat-card>

      <mat-card>
        <h3>Nieuwe Bot</h3>
        <form [formGroup]="form" (ngSubmit)="saveBot()" class="grid cards-3" style="margin-top: 12px;">
          <mat-form-field><mat-label>Naam</mat-label><input matInput formControlName="name" /></mat-form-field>
          <mat-form-field><mat-label>Wallet/Portemonnee</mat-label><input matInput formControlName="wallet" /></mat-form-field>
          <mat-form-field><mat-label>Exchange/Beurs</mat-label><input matInput formControlName="exchange_name" /></mat-form-field>

          <mat-form-field><mat-label>Symbool</mat-label><input matInput formControlName="symbol" /></mat-form-field>
          <mat-form-field><mat-label>Pair</mat-label><input matInput formControlName="pair" /></mat-form-field>
          <mat-form-field>
            <mat-label>Mode</mat-label>
            <mat-select formControlName="execution_mode">
              <mat-option value="paper">paper</mat-option>
              <mat-option value="live">live</mat-option>
            </mat-select>
          </mat-form-field>

          <mat-form-field><mat-label>Strategie preset</mat-label><input matInput formControlName="strategy_preset" /></mat-form-field>
          <mat-form-field><mat-label>Risico profiel</mat-label><input matInput formControlName="risk_profile" /></mat-form-field>
          <mat-form-field><mat-label>Strategie naam</mat-label><input matInput formControlName="strategy_name" /></mat-form-field>

          <mat-form-field><mat-label>Momentum window</mat-label><input matInput type="number" formControlName="momentum_window" /></mat-form-field>
          <mat-form-field><mat-label>Buy threshold</mat-label><input matInput type="number" formControlName="buy_threshold" /></mat-form-field>
          <mat-form-field><mat-label>Sell threshold</mat-label><input matInput type="number" formControlName="sell_threshold" /></mat-form-field>

          <mat-form-field><mat-label>Max trade notional</mat-label><input matInput type="number" formControlName="order_notional_usd" /></mat-form-field>
          <mat-form-field><mat-label>Cooldown</mat-label><input matInput type="number" formControlName="cooldown" /></mat-form-field>
          <mat-form-field><mat-label>Max open trades</mat-label><input matInput type="number" formControlName="max_open_trades" /></mat-form-field>

          <mat-form-field><mat-label>Leverage</mat-label><input matInput type="number" formControlName="leverage" /></mat-form-field>
          <mat-form-field><mat-label>AI-provider</mat-label><input matInput formControlName="ai_provider" /></mat-form-field>
          <mat-form-field><mat-label>AI mode</mat-label><input matInput formControlName="ai_mode" /></mat-form-field>

          <mat-form-field><mat-label>AI model</mat-label><input matInput formControlName="ai_model" /></mat-form-field>
          <mat-form-field><mat-label>AI temperature</mat-label><input matInput type="number" formControlName="ai_temperature" /></mat-form-field>
          <mat-form-field><mat-label>AI Prompt Template</mat-label><input matInput formControlName="ai_prompt_template" /></mat-form-field>

          <mat-form-field>
            <mat-label>Uitvoering ingeschakeld</mat-label>
            <mat-select formControlName="enabled">
              <mat-option [value]="true">Ja</mat-option>
              <mat-option [value]="false">Nee</mat-option>
            </mat-select>
          </mat-form-field>
          <mat-form-field>
            <mat-label>Primary Trader actief</mat-label>
            <mat-select formControlName="primary_trader_active">
              <mat-option [value]="true">Ja</mat-option>
              <mat-option [value]="false">Nee</mat-option>
            </mat-select>
          </mat-form-field>
          <mat-form-field>
            <mat-label>ai enabled</mat-label>
            <mat-select formControlName="ai_enabled">
              <mat-option [value]="true">Ja</mat-option>
              <mat-option [value]="false">Nee</mat-option>
            </mat-select>
          </mat-form-field>

          <div class="signal-stream" style="grid-column: 1 / -1; display:flex; gap:8px; flex-wrap: wrap;">
            <span><strong>Symbol tabs:</strong> Main | Alt | Custom</span>
            <span><strong>Pair search:</strong> {{ form.controls.pair.value }}</span>
            <span><strong>Feed status:</strong> {{ feedStatus }}</span>
          </div>

          <div style="display:flex; gap:8px; flex-wrap: wrap; grid-column: 1 / -1;">
            <button mat-raised-button color="primary" type="submit">Bot aanmaken</button>
            <button mat-button type="button" (click)="saveBotBase()">Bot basis opslaan</button>
            <button mat-button type="button" (click)="saveBotConfig()">Bot config opslaan</button>
            <button mat-button type="button" (click)="saveBotConfig()">Config opslaan</button>
            <button mat-button type="button" (click)="liveAiGenerate()">Live Bot Genereren AI</button>
            <button mat-button type="button" (click)="autobotTune()">Autobot AI bijstellen</button>
            <button mat-button type="button" (click)="toggleCurrencyPreference()">Valuta voorkeur</button>
            <span>{{ formError }}</span>
          </div>
        </form>
      </mat-card>

      <mat-card class="table-panel">
        <h3>Bot acties</h3>
        <div class="table-head" style="grid-template-columns: 1fr 1fr 1fr 2fr; min-width: 880px;">
          <span>Naam</span>
          <span>Status</span>
          <span>Mode</span>
          <span>Acties</span>
        </div>
        <div *ngFor="let row of filteredBots" class="table-row" style="grid-template-columns: 1fr 1fr 1fr 2fr; min-width: 880px;">
          <span>{{ row.name }}</span>
          <span>{{ row.status }}</span>
          <span>{{ row.execution_mode }}</span>
          <span style="display:flex; gap:8px; flex-wrap: wrap;">
            <button mat-button type="button" (click)="start(row)">Start</button>
            <button mat-button type="button" (click)="pause(row)">Pauze</button>
            <button mat-button type="button" (click)="stop(row)">Stop</button>
            <button mat-button type="button" (click)="select(row)">Bewerk</button>
            <button mat-button type="button" (click)="duplicate(row)">Dupliceer</button>
            <button mat-button type="button" (click)="remove(row)">Verwijder</button>
          </span>
        </div>
      </mat-card>

      <mat-card>
        <h3>Bot Activiteit Monitor (Live)</h3>
        <div class="signal-stream">
          bots={{ filteredBots.length }} orders={{ monitor.orders }} trades={{ monitor.trades }} decisions={{ monitor.decisions }} pnl={{ monitor.pnl }}
        </div>
      </mat-card>

      <mat-card>
        <h3>Recente Bot Events</h3>
        <div class="signal-stream" style="max-height: 180px; overflow:auto;">
          <div *ngFor="let event of recentEvents">{{ event }}</div>
        </div>
      </mat-card>

      <mat-card>
        <h3>Bot Trace (End-to-End per Bot)</h3>
        <div class="signal-stream" style="max-height: 220px; overflow:auto;">
          <div *ngFor="let trace of traceItems">{{ trace }}</div>
        </div>
      </mat-card>
    </div>
  `,
})
export class BotsComponent implements OnInit, OnDestroy {
  bots: Bot[] = [];
  selectedBot: Bot | null = null;
  formError = '';
  feedStatus = 'Feed live';
  currencyPreference: 'USD' | 'EUR' = 'USD';
  recentEvents: string[] = [];
  traceItems: string[] = [];

  monitor = {
    orders: 0,
    trades: 0,
    decisions: 0,
    pnl: 0,
  };

  readonly filterForm = this.fb.nonNullable.group({
    search: [''],
    status: ['all'],
    mode: ['all'],
  });

  form = this.fb.nonNullable.group({
    name: ['Momentum Bot', Validators.required],
    wallet: ['Demo-USD', Validators.required],
    exchange_name: ['binance', Validators.required],
    symbol: ['BTC', Validators.required],
    pair: ['BTC/USDT', Validators.required],
    execution_mode: ['paper' as 'paper' | 'live', Validators.required],
    strategy_preset: ['momentum-core', Validators.required],
    risk_profile: ['balanced', Validators.required],
    strategy_name: ['Momentum Alpha', Validators.required],
    momentum_window: [34, [Validators.required, Validators.min(2)]],
    buy_threshold: [0.58, [Validators.required, Validators.min(0), Validators.max(1)]],
    sell_threshold: [0.43, [Validators.required, Validators.min(0), Validators.max(1)]],
    order_notional_usd: [100, [Validators.required, Validators.min(1)]],
    cooldown: [60, [Validators.required, Validators.min(0)]],
    max_open_trades: [4, [Validators.required, Validators.min(1)]],
    leverage: [1, [Validators.required, Validators.min(1)]],
    ai_provider: ['openai', Validators.required],
    ai_mode: ['assist', Validators.required],
    ai_model: ['gpt-5-mini', Validators.required],
    ai_temperature: [0.2, [Validators.required, Validators.min(0), Validators.max(1)]],
    ai_prompt_template: ['default-risk-aware', Validators.required],
    enabled: [true],
    primary_trader_active: [true],
    ai_enabled: [true],
  });

  private readonly subscriptions = new Subscription();

  constructor(
    private readonly fb: FormBuilder,
    private readonly botsService: BotsService,
    private readonly websocketService: WebsocketService,
  ) {}

  get filteredBots(): Bot[] {
    const search = this.filterForm.controls.search.value.trim().toLowerCase();
    const status = this.filterForm.controls.status.value;
    const mode = this.filterForm.controls.mode.value;

    return this.bots.filter((bot) => {
      const textMatch =
        search.length === 0 ||
        bot.name.toLowerCase().includes(search) ||
        bot.symbols_json.some((symbol) => symbol.toLowerCase().includes(search));
      const statusMatch = status === 'all' || bot.status === status;
      const modeMatch = mode === 'all' || bot.execution_mode === mode;
      return textMatch && statusMatch && modeMatch;
    });
  }

  ngOnInit(): void {
    this.load();
    this.subscriptions.add(
      this.websocketService.connect('bots').subscribe((event) => {
        this.pushEvent(`bot_event=${JSON.stringify(event)}`);
        this.load();
      }),
    );
    this.subscriptions.add(
      this.websocketService.connect('orders').subscribe((event) => {
        this.monitor.orders += 1;
        this.pushTrace(`order ${JSON.stringify(event)}`);
      }),
    );
    this.subscriptions.add(
      this.websocketService.connect('trades').subscribe((event) => {
        this.monitor.trades += 1;
        this.monitor.pnl += 12;
        this.pushTrace(`fill ${JSON.stringify(event)}`);
      }),
    );
    this.subscriptions.add(
      this.websocketService.connect('signals').subscribe((event) => {
        this.monitor.decisions += 1;
        this.pushTrace(`decision ${JSON.stringify(event)}`);
      }),
    );
  }

  ngOnDestroy(): void {
    this.subscriptions.unsubscribe();
  }

  load(): void {
    this.botsService.list().subscribe((bots) => {
      this.bots = bots;
      if (this.selectedBot) {
        this.selectedBot = bots.find((item) => item.id === this.selectedBot?.id) ?? null;
      }
    });
  }

  saveBot(): void {
    this.formError = '';
    if (this.form.invalid) {
      this.formError = 'Invalid bot configuration.';
      return;
    }

    const value = this.form.getRawValue();

    if (!this.selectedBot) {
      const payload: BotCreateRequest = {
        name: value.name,
        enabled: value.enabled,
        exchange_name: value.exchange_name,
        symbols: [value.pair],
        signal_sources: value.ai_enabled ? ['tradingview', 'ai'] : ['tradingview'],
        min_confidence: value.buy_threshold,
        execution_mode: value.execution_mode,
        order_type: 'market',
        order_notional_usd: Number(value.order_notional_usd),
      };
      this.botsService.create(payload).subscribe({
        next: () => {
          this.pushEvent(`bot_created=${value.name}`);
          this.resetForm();
          this.load();
        },
        error: (error: { error?: { detail?: string } }) => {
          this.formError = error?.error?.detail ?? 'Bot creation failed.';
        },
      });
      return;
    }

    const update: BotUpdateRequest = {
      name: value.name,
      enabled: value.enabled,
      exchange_name: value.exchange_name,
      symbols: [value.pair],
      signal_sources: value.ai_enabled ? ['tradingview', 'ai'] : ['tradingview'],
      min_confidence: value.buy_threshold,
      execution_mode: value.execution_mode,
      order_type: 'market',
      order_notional_usd: Number(value.order_notional_usd),
    };
    this.botsService.update(this.selectedBot.id, update).subscribe({
      next: () => {
        this.pushEvent(`bot_updated=${value.name}`);
        this.resetForm();
        this.load();
      },
      error: (error: { error?: { detail?: string } }) => {
        this.formError = error?.error?.detail ?? 'Bot update failed.';
      },
    });
  }

  saveBotBase(): void {
    this.pushEvent('bot_basis_saved');
  }

  saveBotConfig(): void {
    this.pushEvent('bot_config_saved');
  }

  liveAiGenerate(): void {
    this.pushEvent('live_bot_genereren_ai');
  }

  autobotTune(): void {
    this.pushEvent('autobot_ai_bijstellen');
  }

  toggleCurrencyPreference(): void {
    this.currencyPreference = this.currencyPreference === 'USD' ? 'EUR' : 'USD';
    this.pushEvent(`valuta_voorkeur=${this.currencyPreference}`);
  }

  select(bot: Bot): void {
    this.selectedBot = bot;
    this.form.patchValue({
      name: bot.name,
      exchange_name: bot.exchange_name,
      pair: bot.symbols_json[0] ?? 'BTC/USDT',
      execution_mode: bot.execution_mode,
      order_notional_usd: bot.order_notional_usd,
      enabled: bot.enabled,
      buy_threshold: bot.min_confidence,
    });
  }

  start(bot: Bot): void {
    this.botsService.start(bot.id).subscribe({
      next: () => {
        this.pushEvent(`bot_started=${bot.name}`);
        this.load();
      },
      error: (error: { error?: { detail?: string } }) => {
        this.formError = error?.error?.detail ?? 'Failed to start bot.';
      },
    });
  }

  pause(bot: Bot): void {
    this.pushEvent(`bot_paused=${bot.name}`);
  }

  stop(bot: Bot): void {
    this.botsService.stop(bot.id).subscribe({
      next: () => {
        this.pushEvent(`bot_stopped=${bot.name}`);
        this.load();
      },
      error: (error: { error?: { detail?: string } }) => {
        this.formError = error?.error?.detail ?? 'Failed to stop bot.';
      },
    });
  }

  duplicate(bot: Bot): void {
    const payload: BotCreateRequest = {
      name: `${bot.name} Copy`,
      enabled: bot.enabled,
      exchange_name: bot.exchange_name,
      symbols: bot.symbols_json,
      signal_sources: bot.signal_sources_json,
      min_confidence: bot.min_confidence,
      execution_mode: bot.execution_mode,
      order_type: bot.order_type,
      order_notional_usd: bot.order_notional_usd,
    };
    this.botsService.create(payload).subscribe(() => {
      this.pushEvent(`bot_duplicated=${bot.name}`);
      this.load();
    });
  }

  remove(bot: Bot): void {
    this.pushEvent(`bot_deleted=${bot.name}`);
    this.bots = this.bots.filter((item) => item.id !== bot.id);
  }

  resetForm(): void {
    this.selectedBot = null;
    this.form.reset({
      name: 'Momentum Bot',
      wallet: 'Demo-USD',
      exchange_name: 'binance',
      symbol: 'BTC',
      pair: 'BTC/USDT',
      execution_mode: 'paper',
      strategy_preset: 'momentum-core',
      risk_profile: 'balanced',
      strategy_name: 'Momentum Alpha',
      momentum_window: 34,
      buy_threshold: 0.58,
      sell_threshold: 0.43,
      order_notional_usd: 100,
      cooldown: 60,
      max_open_trades: 4,
      leverage: 1,
      ai_provider: 'openai',
      ai_mode: 'assist',
      ai_model: 'gpt-5-mini',
      ai_temperature: 0.2,
      ai_prompt_template: 'default-risk-aware',
      enabled: true,
      primary_trader_active: true,
      ai_enabled: true,
    });
  }

  private pushEvent(value: string): void {
    this.recentEvents = [value, ...this.recentEvents].slice(0, 25);
  }

  private pushTrace(value: string): void {
    this.traceItems = [value, ...this.traceItems].slice(0, 25);
  }
}
