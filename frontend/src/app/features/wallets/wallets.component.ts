import { CommonModule } from '@angular/common';
import { Component, OnInit } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatCardModule } from '@angular/material/card';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatSelectModule } from '@angular/material/select';

import { PlatformService } from '../../services/platform.service';
import { ExchangeLink, Wallet } from '../../shared/models/platform';

@Component({
  selector: 'app-wallets',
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
        <h2>Portemonnees</h2>
        <p class="panel-subtitle">Demo wallet en beurskoppelingen beheren.</p>

        <form [formGroup]="demoForm" (ngSubmit)="createDemoWallet()" class="grid cards-3" style="margin-top: 12px;">
          <mat-form-field>
            <mat-label>Naam</mat-label>
            <input matInput formControlName="name" />
          </mat-form-field>
          <mat-form-field>
            <mat-label>Valuta</mat-label>
            <input matInput formControlName="currency" />
          </mat-form-field>
          <mat-form-field>
            <mat-label>Startkapitaal</mat-label>
            <input matInput type="number" formControlName="start_capital" />
          </mat-form-field>
          <div style="display:flex; align-items:center; gap:8px;">
            <button mat-raised-button color="primary" type="submit">Portemonnee aanmaken</button>
            <button mat-button type="button" (click)="resetDemoForm()">Formulier reset</button>
          </div>
        </form>
      </mat-card>

      <mat-card>
        <h3>Beurs wallet connect</h3>
        <form [formGroup]="connectForm" (ngSubmit)="connectWallet()" class="grid cards-3" style="margin-top: 12px;">
          <mat-form-field>
            <mat-label>Beurs</mat-label>
            <input matInput formControlName="exchange" />
          </mat-form-field>
          <mat-form-field>
            <mat-label>Accountlabel</mat-label>
            <input matInput formControlName="account_label" />
          </mat-form-field>
          <mat-form-field>
            <mat-label>Mode</mat-label>
            <mat-select formControlName="mode">
              <mat-option value="demo">Demo</mat-option>
              <mat-option value="live">Live</mat-option>
            </mat-select>
          </mat-form-field>
          <mat-form-field>
            <mat-label>API Key</mat-label>
            <input matInput formControlName="api_key" />
          </mat-form-field>
          <mat-form-field>
            <mat-label>API Secret</mat-label>
            <input matInput formControlName="api_secret" />
          </mat-form-field>
          <mat-form-field>
            <mat-label>Passphrase</mat-label>
            <input matInput formControlName="passphrase" />
          </mat-form-field>
          <mat-form-field>
            <mat-label>Vereist voor groen</mat-label>
            <mat-select formControlName="required_for_green">
              <mat-option [value]="true">Ja</mat-option>
              <mat-option [value]="false">Nee</mat-option>
            </mat-select>
          </mat-form-field>
          <div style="display:flex; align-items:center; gap:8px;">
            <button mat-raised-button color="primary" type="submit">Portemonnee koppelen</button>
            <button mat-button type="button" (click)="resetConnectForm()">Formulier reset</button>
          </div>
        </form>
      </mat-card>

      <mat-card>
        <div style="display:flex; justify-content:space-between; gap:12px; align-items:center;">
          <h3 style="margin:0;">Wallets</h3>
          <button mat-button type="button" (click)="resetAllDemoWallets()">Reset alle demo-wallets</button>
        </div>
        <div class="table-head" style="grid-template-columns: 1fr 1fr 1fr 1fr 1fr; min-width: 760px; margin-top: 12px;">
          <span>Naam</span>
          <span>Mode</span>
          <span>Valuta</span>
          <span>Balance</span>
          <span>Acties</span>
        </div>
        <div *ngFor="let row of wallets" class="table-row" style="grid-template-columns: 1fr 1fr 1fr 1fr 1fr; min-width: 760px;">
          <span>{{ row.name }}</span>
          <span>{{ row.mode }}</span>
          <span>{{ row.currency }}</span>
          <span>{{ row.balance | number: '1.2-2' }}</span>
          <span style="display:flex; gap:8px;">
            <button mat-button type="button" (click)="editWallet(row)">Bewerk</button>
            <button mat-button type="button" (click)="resetWallet(row)">Reset</button>
            <button mat-button type="button" (click)="deleteWallet(row)">Verwijder</button>
          </span>
        </div>
      </mat-card>

      <mat-card>
        <h3>Beurskoppelingen</h3>
        <div class="table-head" style="grid-template-columns: 1fr 1fr 1fr 1fr 1fr; min-width: 760px; margin-top: 12px;">
          <span>Beurs</span>
          <span>Label</span>
          <span>Mode</span>
          <span>Status</span>
          <span>Updated</span>
        </div>
        <div *ngFor="let row of exchangeLinks" class="table-row" style="grid-template-columns: 1fr 1fr 1fr 1fr 1fr; min-width: 760px;">
          <span>{{ row.exchange }}</span>
          <span>{{ row.account_label }}</span>
          <span>{{ row.mode }}</span>
          <span>{{ row.status }}</span>
          <span>{{ row.updated_at | date: 'short' }}</span>
        </div>
      </mat-card>
    </div>
  `,
})
export class WalletsComponent implements OnInit {
  wallets: Wallet[] = [];
  exchangeLinks: ExchangeLink[] = [];

  demoForm = this.fb.nonNullable.group({
    name: ['Demo Wallet', Validators.required],
    currency: ['USD', Validators.required],
    start_capital: [10000, [Validators.required, Validators.min(0)]],
  });

  connectForm = this.fb.nonNullable.group({
    exchange: ['binance', Validators.required],
    account_label: ['primary', Validators.required],
    mode: ['demo' as 'demo' | 'live', Validators.required],
    api_key: [''],
    api_secret: [''],
    passphrase: [''],
    required_for_green: [false],
  });

  constructor(
    private readonly fb: FormBuilder,
    private readonly platformService: PlatformService,
  ) {}

  ngOnInit(): void {
    this.load();
  }

  load(): void {
    this.platformService.listWallets().subscribe((response) => {
      this.wallets = response.wallets;
      this.exchangeLinks = response.exchange_links;
    });
  }

  createDemoWallet(): void {
    if (this.demoForm.invalid) {
      return;
    }
    this.platformService.createDemoWallet(this.demoForm.getRawValue()).subscribe(() => {
      this.resetDemoForm();
      this.load();
    });
  }

  connectWallet(): void {
    if (this.connectForm.invalid) {
      return;
    }
    const value = this.connectForm.getRawValue();
    this.platformService
      .connectWallet({
        ...value,
        passphrase: value.passphrase || null,
      })
      .subscribe(() => {
        this.resetConnectForm();
        this.load();
      });
  }

  editWallet(wallet: Wallet): void {
    const nextName = `${wallet.name}*`;
    this.platformService.updateWallet(wallet.id, { name: nextName }).subscribe(() => {
      this.load();
    });
  }

  resetWallet(wallet: Wallet): void {
    this.platformService.resetWallet(wallet.id).subscribe(() => {
      this.load();
    });
  }

  deleteWallet(wallet: Wallet): void {
    this.platformService.deleteWallet(wallet.id).subscribe(() => {
      this.load();
    });
  }

  resetAllDemoWallets(): void {
    this.platformService.resetDemoWallets().subscribe(() => {
      this.load();
    });
  }

  resetDemoForm(): void {
    this.demoForm.reset({
      name: 'Demo Wallet',
      currency: 'USD',
      start_capital: 10000,
    });
  }

  resetConnectForm(): void {
    this.connectForm.reset({
      exchange: 'binance',
      account_label: 'primary',
      mode: 'demo',
      api_key: '',
      api_secret: '',
      passphrase: '',
      required_for_green: false,
    });
  }
}
