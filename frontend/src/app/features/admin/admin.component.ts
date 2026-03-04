import { CommonModule } from '@angular/common';
import { Component, OnInit } from '@angular/core';
import { MatCardModule } from '@angular/material/card';

import { PlatformService } from '../../services/platform.service';

@Component({
  selector: 'app-admin',
  standalone: true,
  imports: [CommonModule, MatCardModule],
  template: `
    <div class="page grid">
      <mat-card>
        <h2>Admin</h2>
        <p class="panel-subtitle">Gebruikers, API keys, accountkoppelingen en systeemstatus.</p>
      </mat-card>

      <mat-card>
        <h3>Systeemstatus</h3>
        <div class="signal-stream">{{ health | json }}</div>
      </mat-card>

      <mat-card>
        <h3>Users</h3>
        <div class="signal-stream">{{ users | json }}</div>
      </mat-card>

      <mat-card>
        <h3>API Keys</h3>
        <div class="signal-stream">{{ apiKeys | json }}</div>
      </mat-card>

      <mat-card>
        <h3>Exchange Accounts</h3>
        <div class="signal-stream">{{ exchangeAccounts | json }}</div>
      </mat-card>

      <mat-card>
        <h3>Logs</h3>
        <div class="signal-stream">{{ logs | json }}</div>
      </mat-card>
    </div>
  `,
})
export class AdminComponent implements OnInit {
  users: Array<Record<string, unknown>> = [];
  apiKeys: Array<Record<string, unknown>> = [];
  exchangeAccounts: Array<Record<string, unknown>> = [];
  logs: Array<Record<string, unknown>> = [];
  health: Record<string, unknown> = {};

  constructor(private readonly platformService: PlatformService) {}

  ngOnInit(): void {
    this.platformService.adminUsers().subscribe((response) => {
      this.users = response.items;
    });
    this.platformService.adminApiKeys().subscribe((response) => {
      this.apiKeys = response.items;
    });
    this.platformService.adminExchangeAccounts().subscribe((response) => {
      this.exchangeAccounts = response.items;
    });
    this.platformService.adminSystemHealth().subscribe((response) => {
      this.health = response;
    });
    this.platformService.adminLogs().subscribe((response) => {
      this.logs = response.items;
    });
  }
}
