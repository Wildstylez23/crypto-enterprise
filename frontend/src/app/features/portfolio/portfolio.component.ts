import { CommonModule } from '@angular/common';
import { Component, OnInit } from '@angular/core';
import { MatCardModule } from '@angular/material/card';

import { PlatformService } from '../../services/platform.service';
import { PortfolioBreakdownRow, PortfolioFx, PortfolioValue } from '../../shared/models/platform';

@Component({
  selector: 'app-portfolio',
  standalone: true,
  imports: [CommonModule, MatCardModule],
  template: `
    <div class="page grid">
      <mat-card>
        <h2>Portfolio</h2>
        <p class="panel-subtitle">Portfolio Waarde & Conversie (Live).</p>
        <div class="kpi-grid" style="margin-top: 12px; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));">
          <div class="signal-stream">
            <div>USD</div>
            <div><strong>{{ value?.value_usd | currency: 'USD' }}</strong></div>
          </div>
          <div class="signal-stream">
            <div>EUR</div>
            <div><strong>{{ value?.value_eur | currency: 'EUR' }}</strong></div>
          </div>
          <div class="signal-stream">
            <div>FX bron</div>
            <div><strong>{{ fx?.source }}</strong></div>
          </div>
          <div class="signal-stream">
            <div>FX bijgewerkt</div>
            <div><strong>{{ fx?.updated_at | date: 'short' }}</strong></div>
          </div>
        </div>
      </mat-card>

      <mat-card>
        <h3>Coverage cards</h3>
        <div class="kpi-grid" style="margin-top: 12px; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));">
          <div class="signal-stream">
            <div>Wallet dekking</div>
            <div><strong>{{ coverage?.wallet_coverage_pct }}%</strong></div>
          </div>
          <div class="signal-stream">
            <div>Positie dekking</div>
            <div><strong>{{ coverage?.position_coverage_pct }}%</strong></div>
          </div>
          <div class="signal-stream">
            <div>FX EUR->USD</div>
            <div><strong>{{ fx?.eur_to_usd }}</strong></div>
          </div>
          <div class="signal-stream">
            <div>FX USD->EUR</div>
            <div><strong>{{ fx?.usd_to_eur }}</strong></div>
          </div>
        </div>
      </mat-card>

      <mat-card class="table-panel">
        <h3>Portfolio breakdown</h3>
        <div class="table-head" style="grid-template-columns: 1fr 1fr 1fr 1fr 1fr 1fr; min-width: 900px; margin-top: 12px;">
          <span>Type</span>
          <span>Source</span>
          <span>Value USD</span>
          <span>Value EUR</span>
          <span>Mark price</span>
          <span>Update</span>
        </div>
        <div *ngFor="let row of breakdown" class="table-row" style="grid-template-columns: 1fr 1fr 1fr 1fr 1fr 1fr; min-width: 900px;">
          <span>{{ row.type }}</span>
          <span>{{ row.source }}</span>
          <span>{{ row.value_usd }}</span>
          <span>{{ row.value_eur }}</span>
          <span>{{ row.mark_price }}</span>
          <span>{{ row.updated_at | date: 'short' }}</span>
        </div>
      </mat-card>
    </div>
  `,
})
export class PortfolioComponent implements OnInit {
  value: PortfolioValue | null = null;
  fx: PortfolioFx | null = null;
  coverage: { wallet_coverage_pct: number; position_coverage_pct: number } | null = null;
  breakdown: PortfolioBreakdownRow[] = [];

  constructor(private readonly platformService: PlatformService) {}

  ngOnInit(): void {
    this.platformService.portfolioValue().subscribe((response) => {
      this.value = response;
    });
    this.platformService.portfolioFx().subscribe((response) => {
      this.fx = response;
    });
    this.platformService.portfolioCoverage().subscribe((response) => {
      this.coverage = response;
    });
    this.platformService.portfolioBreakdown().subscribe((response) => {
      this.breakdown = response.items;
    });
  }
}
