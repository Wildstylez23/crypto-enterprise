import { CommonModule } from '@angular/common';
import { Component, OnInit } from '@angular/core';
import { MatButtonModule } from '@angular/material/button';
import { MatCardModule } from '@angular/material/card';

import { PlatformService } from '../../services/platform.service';
import { NewsItem } from '../../shared/models/platform';

@Component({
  selector: 'app-news',
  standalone: true,
  imports: [CommonModule, MatCardModule, MatButtonModule],
  template: `
    <div class="page grid">
      <mat-card>
        <div style="display:flex; justify-content:space-between; align-items:center; gap:12px;">
          <div>
            <h2>Nieuws</h2>
            <p class="panel-subtitle">Realtime crypto headlines met bron en timestamp.</p>
          </div>
          <button mat-raised-button color="primary" type="button" (click)="refresh()">Vernieuwen</button>
        </div>

        <div class="grid" style="margin-top: 12px;">
          <a
            *ngFor="let item of items"
            [href]="item.url"
            target="_blank"
            rel="noreferrer noopener"
            class="signal-stream"
            style="text-decoration: none; color: inherit;"
          >
            <div><strong>{{ item.title }}</strong></div>
            <div>{{ item.source }}</div>
            <div>{{ item.published_at | date: 'short' }}</div>
          </a>
        </div>
      </mat-card>
    </div>
  `,
})
export class NewsComponent implements OnInit {
  items: NewsItem[] = [];

  constructor(private readonly platformService: PlatformService) {}

  ngOnInit(): void {
    this.refresh();
  }

  refresh(): void {
    this.platformService.refreshNews(30).subscribe((response) => {
      this.items = response.items;
    });
  }
}
