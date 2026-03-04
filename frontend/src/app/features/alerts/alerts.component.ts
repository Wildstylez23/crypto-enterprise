import { CommonModule } from '@angular/common';
import { Component, OnInit } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatCardModule } from '@angular/material/card';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatSelectModule } from '@angular/material/select';

import { PlatformService } from '../../services/platform.service';
import { AlertItem } from '../../shared/models/platform';

@Component({
  selector: 'app-alerts',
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
        <h2>Alerts</h2>
        <p class="panel-subtitle">Meldingen beheren en live event-triggers volgen.</p>
        <form [formGroup]="form" (ngSubmit)="create()" class="grid cards-3" style="margin-top: 12px;">
          <mat-form-field>
            <mat-label>Naam</mat-label>
            <input matInput formControlName="name" />
          </mat-form-field>
          <mat-form-field>
            <mat-label>Status</mat-label>
            <mat-select formControlName="status">
              <mat-option value="active">active</mat-option>
              <mat-option value="paused">paused</mat-option>
            </mat-select>
          </mat-form-field>
          <mat-form-field>
            <mat-label>Severity</mat-label>
            <mat-select formControlName="severity">
              <mat-option value="low">low</mat-option>
              <mat-option value="medium">medium</mat-option>
              <mat-option value="high">high</mat-option>
            </mat-select>
          </mat-form-field>
          <mat-form-field style="grid-column: 1 / -1;">
            <mat-label>Condition</mat-label>
            <input matInput formControlName="condition" />
          </mat-form-field>
          <div style="display:flex; gap:8px; align-items:center;">
            <button mat-raised-button color="primary" type="submit">Melding aanmaken</button>
          </div>
        </form>
      </mat-card>

      <mat-card class="table-panel">
        <div class="table-head" style="grid-template-columns: 1fr 1fr 1fr 2fr 1fr; min-width: 900px;">
          <span>Naam</span>
          <span>Status</span>
          <span>Severity</span>
          <span>Condition</span>
          <span>Acties</span>
        </div>
        <div *ngFor="let row of alerts" class="table-row" style="grid-template-columns: 1fr 1fr 1fr 2fr 1fr; min-width: 900px;">
          <span>{{ row.name }}</span>
          <span>{{ row.status }}</span>
          <span>{{ row.severity }}</span>
          <span>{{ row.condition }}</span>
          <span style="display:flex; gap:8px;">
            <button mat-button type="button" (click)="pause(row)">Pauze</button>
            <button mat-button type="button" (click)="remove(row)">Verwijder</button>
          </span>
        </div>
      </mat-card>
    </div>
  `,
})
export class AlertsComponent implements OnInit {
  alerts: AlertItem[] = [];

  form = this.fb.nonNullable.group({
    name: ['BTC breakout', Validators.required],
    status: ['active', Validators.required],
    severity: ['medium', Validators.required],
    condition: ['price > 50000', Validators.required],
  });

  constructor(
    private readonly fb: FormBuilder,
    private readonly platformService: PlatformService,
  ) {}

  ngOnInit(): void {
    this.load();
  }

  load(): void {
    this.platformService.listAlerts().subscribe((response) => {
      this.alerts = response.items;
    });
  }

  create(): void {
    if (this.form.invalid) {
      return;
    }
    this.platformService.createAlert(this.form.getRawValue()).subscribe(() => {
      this.load();
    });
  }

  pause(alert: AlertItem): void {
    this.platformService.updateAlert(alert.id, { status: 'paused' }).subscribe(() => {
      this.load();
    });
  }

  remove(alert: AlertItem): void {
    this.platformService.deleteAlert(alert.id).subscribe(() => {
      this.load();
    });
  }
}
