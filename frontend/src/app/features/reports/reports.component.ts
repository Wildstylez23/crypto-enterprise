import { CommonModule } from '@angular/common';
import { Component, OnInit } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatCardModule } from '@angular/material/card';

import { PlatformService } from '../../services/platform.service';
import { ReportRow } from '../../shared/models/platform';

@Component({
  selector: 'app-reports',
  standalone: true,
  imports: [CommonModule, MatCardModule, MatButtonModule],
  template: `
    <div class="page grid">
      <mat-card>
        <h2>Rapporten</h2>
        <p class="panel-subtitle">Exports en rapportjobs voor operations en audit.</p>
        <div style="display:flex; gap:8px; margin-top: 12px; flex-wrap: wrap;">
          <button mat-raised-button color="primary" type="button" (click)="export('portfolio', 'csv')">Exports</button>
          <button mat-button type="button" (click)="export('risk', 'json')">Risk export</button>
          <button mat-button type="button" (click)="export('trades', 'csv')">Trade export</button>
        </div>
      </mat-card>

      <mat-card class="table-panel">
        <div class="table-head" style="grid-template-columns: 1fr 1fr 1fr 1fr; min-width: 760px;">
          <span>ID</span>
          <span>Naam</span>
          <span>Status</span>
          <span>Generated</span>
        </div>
        <div *ngFor="let row of reports" class="table-row" style="grid-template-columns: 1fr 1fr 1fr 1fr; min-width: 760px;">
          <span>{{ row.id }}</span>
          <span>{{ row.name }}</span>
          <span>{{ row.status }}</span>
          <span>{{ row.generated_at | date: 'short' }}</span>
        </div>
      </mat-card>

      <mat-card *ngIf="lastExportJob" class="signal-stream">Laatste exportjob: {{ lastExportJob | json }}</mat-card>
    </div>
  `,
})
export class ReportsComponent implements OnInit {
  reports: ReportRow[] = [];
  lastExportJob: Record<string, unknown> | null = null;

  constructor(private readonly platformService: PlatformService) {}

  ngOnInit(): void {
    this.load();
  }

  load(): void {
    this.platformService.listReports().subscribe((response) => {
      this.reports = response.items;
    });
  }

  export(reportType: string, format: string): void {
    this.platformService.exportReport({ report_type: reportType, format }).subscribe((response) => {
      this.lastExportJob = response;
    });
  }
}
