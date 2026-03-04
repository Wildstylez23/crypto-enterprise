import { CommonModule } from '@angular/common';
import { Component, OnInit } from '@angular/core';
import { MatCardModule } from '@angular/material/card';
import { MatTableModule } from '@angular/material/table';

import { TradesService } from '../../services/trades.service';
import { Trade } from '../../shared/models/trade';

@Component({
  selector: 'app-trades',
  standalone: true,
  imports: [CommonModule, MatCardModule, MatTableModule],
  template: `
    <div class="page">
      <mat-card class="table-card">
        <mat-card-title>Trades</mat-card-title>
        <table mat-table [dataSource]="trades">
          <ng-container matColumnDef="symbol">
            <th mat-header-cell *matHeaderCellDef>Symbol</th>
            <td mat-cell *matCellDef="let row">{{ row.symbol }}</td>
          </ng-container>

          <ng-container matColumnDef="side">
            <th mat-header-cell *matHeaderCellDef>Side</th>
            <td mat-cell *matCellDef="let row">{{ row.side }}</td>
          </ng-container>

          <ng-container matColumnDef="quantity">
            <th mat-header-cell *matHeaderCellDef>Qty</th>
            <td mat-cell *matCellDef="let row">{{ row.quantity }}</td>
          </ng-container>

          <ng-container matColumnDef="price">
            <th mat-header-cell *matHeaderCellDef>Price</th>
            <td mat-cell *matCellDef="let row">{{ row.price }}</td>
          </ng-container>

          <ng-container matColumnDef="source">
            <th mat-header-cell *matHeaderCellDef>Source</th>
            <td mat-cell *matCellDef="let row">{{ row.source }}</td>
          </ng-container>

          <tr mat-header-row *matHeaderRowDef="columns"></tr>
          <tr mat-row *matRowDef="let row; columns: columns"></tr>
        </table>
      </mat-card>
    </div>
  `,
})
export class TradesComponent implements OnInit {
  columns = ['symbol', 'side', 'quantity', 'price', 'source'];
  trades: Trade[] = [];

  constructor(private readonly tradesService: TradesService) {}

  ngOnInit(): void {
    this.tradesService.list().subscribe((trades) => (this.trades = trades));
  }
}
