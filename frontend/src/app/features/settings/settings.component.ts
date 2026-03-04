import { CommonModule } from '@angular/common';
import { Component, OnInit } from '@angular/core';
import { MatCardModule } from '@angular/material/card';

import { SystemService } from '../../services/system.service';

@Component({
  selector: 'app-settings',
  standalone: true,
  imports: [CommonModule, MatCardModule],
  template: `
    <div class="page">
      <mat-card>
        <mat-card-title>Institutional extension status</mat-card-title>
        <mat-card-content>
          <pre>{{ institutional | json }}</pre>
        </mat-card-content>
      </mat-card>
    </div>
  `,
})
export class SettingsComponent implements OnInit {
  institutional: Record<string, unknown> | null = null;

  constructor(private readonly systemService: SystemService) {}

  ngOnInit(): void {
    this.systemService.institutional().subscribe((value) => (this.institutional = value));
  }
}
