import { CommonModule } from '@angular/common';
import { Component, OnInit } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatCardModule } from '@angular/material/card';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';

import { PlatformService } from '../../services/platform.service';

@Component({
  selector: 'app-risk-limits',
  standalone: true,
  imports: [CommonModule, ReactiveFormsModule, MatCardModule, MatButtonModule, MatFormFieldModule, MatInputModule],
  template: `
    <div class="page grid">
      <mat-card>
        <h2>Risk & Limits</h2>
        <p class="panel-subtitle">Position limits, exposure checks en drawdown regels.</p>
        <form [formGroup]="limitsForm" (ngSubmit)="save()" class="grid cards-3" style="margin-top: 12px;">
          <mat-form-field>
            <mat-label>Max trade notional</mat-label>
            <input matInput type="number" formControlName="max_trade_notional" />
          </mat-form-field>
          <mat-form-field>
            <mat-label>Max open trades</mat-label>
            <input matInput type="number" formControlName="max_open_trades" />
          </mat-form-field>
          <mat-form-field>
            <mat-label>Daily loss cap</mat-label>
            <input matInput type="number" formControlName="daily_loss_cap" />
          </mat-form-field>
          <div style="display:flex; gap:8px; align-items:center;">
            <button mat-raised-button color="primary" type="submit">Config opslaan</button>
          </div>
        </form>
      </mat-card>

      <mat-card>
        <h3>Exposure</h3>
        <div class="signal-stream">{{ exposure | json }}</div>
      </mat-card>
    </div>
  `,
})
export class RiskLimitsComponent implements OnInit {
  exposure: Record<string, unknown> = {};

  limitsForm = this.fb.nonNullable.group({
    max_trade_notional: [50000, [Validators.required, Validators.min(1)]],
    max_open_trades: [15, [Validators.required, Validators.min(1)]],
    daily_loss_cap: [10000, [Validators.required, Validators.min(1)]],
  });

  constructor(
    private readonly fb: FormBuilder,
    private readonly platformService: PlatformService,
  ) {}

  ngOnInit(): void {
    this.platformService.getRiskLimits().subscribe((response) => {
      this.limitsForm.patchValue({
        max_trade_notional: Number(response['max_trade_notional'] ?? 50000),
        max_open_trades: Number(response['max_open_trades'] ?? 15),
        daily_loss_cap: Number(response['daily_loss_cap'] ?? 10000),
      });
    });
    this.platformService.riskExposure().subscribe((response) => {
      this.exposure = response;
    });
  }

  save(): void {
    if (this.limitsForm.invalid) {
      return;
    }
    this.platformService.setRiskLimits(this.limitsForm.getRawValue()).subscribe((response) => {
      this.exposure = { ...this.exposure, limits: response };
    });
  }
}
