import { CommonModule } from '@angular/common';
import { Component, OnInit } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatCardModule } from '@angular/material/card';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatTableModule } from '@angular/material/table';

import { BacktestsService } from '../../services/backtests.service';
import { BacktestRun } from '../../shared/models/backtest';

@Component({
  selector: 'app-backtests',
  standalone: true,
  imports: [
    CommonModule,
    ReactiveFormsModule,
    MatButtonModule,
    MatCardModule,
    MatFormFieldModule,
    MatInputModule,
    MatTableModule,
  ],
  template: `
    <div class="page">
      <mat-card>
        <mat-card-title>Submit backtest</mat-card-title>
        <mat-card-content>
          <form [formGroup]="form" (ngSubmit)="submit()" class="grid cards-3">
            <mat-form-field>
              <mat-label>Strategy name</mat-label>
              <input matInput formControlName="strategy_name" />
            </mat-form-field>

            <mat-form-field>
              <mat-label>Symbol</mat-label>
              <input matInput formControlName="symbol" />
            </mat-form-field>

            <mat-form-field>
              <mat-label>Timeframe</mat-label>
              <input matInput formControlName="timeframe" />
            </mat-form-field>

            <mat-form-field>
              <mat-label>Start date</mat-label>
              <input matInput type="datetime-local" formControlName="start_date" />
            </mat-form-field>

            <mat-form-field>
              <mat-label>End date</mat-label>
              <input matInput type="datetime-local" formControlName="end_date" />
            </mat-form-field>

            <div style="display:flex;align-items:center;">
              <button mat-raised-button color="primary" type="submit">Queue backtest</button>
            </div>
          </form>
        </mat-card-content>
      </mat-card>

      <mat-card class="table-card" style="margin-top: 16px;">
        <mat-card-title>Backtest runs</mat-card-title>
        <table mat-table [dataSource]="runs">
          <ng-container matColumnDef="strategy_name">
            <th mat-header-cell *matHeaderCellDef>Strategy</th>
            <td mat-cell *matCellDef="let row">{{ row.strategy_name }}</td>
          </ng-container>

          <ng-container matColumnDef="symbol">
            <th mat-header-cell *matHeaderCellDef>Symbol</th>
            <td mat-cell *matCellDef="let row">{{ row.symbol }}</td>
          </ng-container>

          <ng-container matColumnDef="timeframe">
            <th mat-header-cell *matHeaderCellDef>Timeframe</th>
            <td mat-cell *matCellDef="let row">{{ row.timeframe }}</td>
          </ng-container>

          <ng-container matColumnDef="status">
            <th mat-header-cell *matHeaderCellDef>Status</th>
            <td mat-cell *matCellDef="let row">{{ row.status }}</td>
          </ng-container>

          <tr mat-header-row *matHeaderRowDef="columns"></tr>
          <tr mat-row *matRowDef="let row; columns: columns"></tr>
        </table>
      </mat-card>
    </div>
  `,
})
export class BacktestsComponent implements OnInit {
  columns = ['strategy_name', 'symbol', 'timeframe', 'status'];
  runs: BacktestRun[] = [];

  form = this.fb.nonNullable.group({
    strategy_name: ['EnterpriseTraderStrategy', Validators.required],
    symbol: ['BTC/USDT', Validators.required],
    timeframe: ['1h', Validators.required],
    start_date: ['2025-01-01T00:00', Validators.required],
    end_date: ['2025-12-31T00:00', Validators.required],
  });

  constructor(private readonly fb: FormBuilder, private readonly backtestsService: BacktestsService) {}

  ngOnInit(): void {
    this.load();
  }

  load(): void {
    this.backtestsService.list().subscribe((runs) => (this.runs = runs));
  }

  submit(): void {
    if (this.form.invalid) {
      return;
    }

    const value = this.form.getRawValue();
    this.backtestsService
      .create({
        ...value,
        start_date: new Date(value.start_date).toISOString(),
        end_date: new Date(value.end_date).toISOString(),
        parameters: { source: 'angular-ui' },
      })
      .subscribe(() => this.load());
  }
}
