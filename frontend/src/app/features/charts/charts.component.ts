import { CommonModule } from '@angular/common';
import { Component, OnInit } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatCardModule } from '@angular/material/card';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatSelectModule } from '@angular/material/select';

import { PlatformService } from '../../services/platform.service';
import { ChartOpportunity, ChartRecommendation } from '../../shared/models/platform';

@Component({
  selector: 'app-charts',
  standalone: true,
  imports: [
    CommonModule,
    ReactiveFormsModule,
    MatCardModule,
    MatButtonModule,
    MatFormFieldModule,
    MatInputModule,
    MatSelectModule,
  ],
  template: `
    <div class="page grid">
      <mat-card>
        <h2>Grafieken</h2>
        <p class="panel-subtitle">Advanced charts met analyse, replay en aanbevelingen.</p>

        <form [formGroup]="chartForm" (ngSubmit)="loadChart()" class="grid cards-3" style="margin-top: 12px;">
          <mat-form-field>
            <mat-label>Symbool</mat-label>
            <input matInput formControlName="symbol" />
          </mat-form-field>
          <mat-form-field>
            <mat-label>Beurs</mat-label>
            <mat-select formControlName="exchange">
              <mat-option value="binance">Binance</mat-option>
              <mat-option value="kraken">Kraken</mat-option>
              <mat-option value="coinbase">Coinbase</mat-option>
            </mat-select>
          </mat-form-field>
          <mat-form-field>
            <mat-label>Interval</mat-label>
            <mat-select formControlName="interval">
              <mat-option value="1m">1m</mat-option>
              <mat-option value="15m">15m</mat-option>
              <mat-option value="1h">1h</mat-option>
              <mat-option value="4h">4h</mat-option>
              <mat-option value="1d">1d</mat-option>
            </mat-select>
          </mat-form-field>
          <mat-form-field>
            <mat-label>Limiet</mat-label>
            <input matInput type="number" formControlName="limit" />
          </mat-form-field>
          <mat-form-field>
            <mat-label>Bucketgrootte</mat-label>
            <input matInput type="number" formControlName="bucket" />
          </mat-form-field>
          <mat-form-field>
            <mat-label>Analyse window</mat-label>
            <input matInput type="number" formControlName="analysis_window" />
          </mat-form-field>

          <div style="display:flex; gap:8px; align-items:center; flex-wrap: wrap; grid-column: 1 / -1;">
            <button mat-raised-button color="primary" type="submit">Grafiek Laden</button>
            <button mat-button type="button" (click)="setPreset(96)">4u snel</button>
            <button mat-button type="button" (click)="setPreset(240)">2d detail</button>
            <button mat-button type="button" (click)="setPreset(480)">2m overzicht</button>
            <button mat-button type="button" (click)="setPreset(24)">24u range</button>
            <button mat-button type="button" (click)="setPreset(168)">7d range</button>
            <button mat-button type="button" (click)="setPreset(720)">30d range</button>
            <button mat-button type="button" (click)="setPreset(2160)">90d range</button>
          </div>

          <div style="display:flex; gap:8px; align-items:center; flex-wrap: wrap; grid-column: 1 / -1;">
            <button mat-button type="button">Replay Start</button>
            <button mat-button type="button">Pauze</button>
            <button mat-button type="button">Stap +1</button>
            <button mat-button type="button">Reset</button>
            <button mat-button type="button">Volledige chart</button>
          </div>
        </form>
      </mat-card>

      <mat-card>
        <h3>Statistieken</h3>
        <div class="signal-stream">{{ analysis | json }}</div>
      </mat-card>

      <mat-card>
        <h3>Recente kansen</h3>
        <div class="table-head" style="grid-template-columns: 1fr 1fr 1fr; min-width: 460px; margin-top: 12px;">
          <span>Symbool</span>
          <span>Type</span>
          <span>Confidence</span>
        </div>
        <div *ngFor="let row of opportunities" class="table-row" style="grid-template-columns: 1fr 1fr 1fr; min-width: 460px;">
          <span>{{ row.symbol }}</span>
          <span>{{ row.type }}</span>
          <span>{{ row.confidence }}</span>
        </div>
      </mat-card>

      <mat-card>
        <h3>Aanbevolen instellingen per munt</h3>
        <div class="table-head" style="grid-template-columns: 1fr 1fr 1fr 1fr 1fr; min-width: 760px; margin-top: 12px;">
          <span>Symbool</span>
          <span>Buy threshold</span>
          <span>Sell threshold</span>
          <span>Momentum window</span>
          <span>Actie</span>
        </div>
        <div *ngFor="let row of recommendations" class="table-row" style="grid-template-columns: 1fr 1fr 1fr 1fr 1fr; min-width: 760px;">
          <span>{{ row.symbol }}</span>
          <span>{{ row.buy_threshold }}</span>
          <span>{{ row.sell_threshold }}</span>
          <span>{{ row.momentum_window }}</span>
          <span><button mat-button type="button">Toepassen</button></span>
        </div>
      </mat-card>
    </div>
  `,
})
export class ChartsComponent implements OnInit {
  candles: Array<{ ts: number; open: number; high: number; low: number; close: number; volume: number }> = [];
  analysis: Record<string, unknown> = {};
  opportunities: ChartOpportunity[] = [];
  recommendations: ChartRecommendation[] = [];

  chartForm = this.fb.nonNullable.group({
    symbol: ['BTC/USDT', Validators.required],
    exchange: ['binance', Validators.required],
    interval: ['1h', Validators.required],
    limit: [200, [Validators.required, Validators.min(1), Validators.max(500)]],
    bucket: [20, [Validators.required, Validators.min(1)]],
    analysis_window: [80, [Validators.required, Validators.min(5)]],
  });

  constructor(
    private readonly fb: FormBuilder,
    private readonly platformService: PlatformService,
  ) {}

  ngOnInit(): void {
    this.loadChart();
  }

  setPreset(limit: number): void {
    this.chartForm.patchValue({ limit });
    this.loadChart();
  }

  loadChart(): void {
    if (this.chartForm.invalid) {
      return;
    }
    const value = this.chartForm.getRawValue();

    this.platformService.chartCandles({ symbol: value.symbol, limit: Number(value.limit) }).subscribe((response) => {
      this.candles = response.items;
    });
    this.platformService.chartAnalysis().subscribe((response) => {
      this.analysis = response;
    });
    this.platformService.chartOpportunities().subscribe((response) => {
      this.opportunities = response.items;
    });
    this.platformService.chartRecommendedSettings().subscribe((response) => {
      this.recommendations = response.items;
    });
  }
}
