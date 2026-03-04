import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';
import { FormBuilder, ReactiveFormsModule, Validators } from '@angular/forms';
import { MatButtonModule } from '@angular/material/button';
import { MatCardModule } from '@angular/material/card';
import { MatFormFieldModule } from '@angular/material/form-field';
import { MatInputModule } from '@angular/material/input';
import { MatSelectModule } from '@angular/material/select';

import { SignalsService } from '../../services/signals.service';

@Component({
  selector: 'app-ai',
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
        <h2>AI</h2>
        <p class="panel-subtitle">AI Agent, smart detection en auto-profielen.</p>
        <form [formGroup]="agentForm" class="grid cards-3" style="margin-top: 12px;">
          <mat-form-field>
            <mat-label>Provider</mat-label>
            <mat-select formControlName="provider">
              <mat-option value="openai">OpenAI</mat-option>
              <mat-option value="local">Local</mat-option>
            </mat-select>
          </mat-form-field>
          <mat-form-field>
            <mat-label>Model</mat-label>
            <input matInput formControlName="model" />
          </mat-form-field>
          <mat-form-field>
            <mat-label>Vraag</mat-label>
            <input matInput formControlName="question" />
          </mat-form-field>
          <div style="display:flex; gap:8px; align-items:center; flex-wrap: wrap; grid-column: 1 / -1;">
            <button mat-raised-button color="primary" type="button" (click)="askAgent()">Vraag AI Agent</button>
            <button mat-button type="button" (click)="makePlan()">Maak Actieplan</button>
            <button mat-button type="button" (click)="loadRecommendations()">Laad Aanbevelingen</button>
            <button mat-button type="button" (click)="clearConversation()">Gesprek wissen</button>
            <button mat-button type="button" (click)="runAutomode()">Run Automode Nu</button>
          </div>
        </form>
      </mat-card>

      <mat-card>
        <h3>AI Smart Detection</h3>
        <div class="table-head" style="grid-template-columns: 1fr 1fr 1fr 1fr 1fr; min-width: 760px; margin-top: 12px;">
          <span>Bot</span>
          <span>Prompt</span>
          <span>Injection</span>
          <span>Confidence</span>
          <span>Policy</span>
        </div>
        <div *ngFor="let row of smartDetection" class="table-row" style="grid-template-columns: 1fr 1fr 1fr 1fr 1fr; min-width: 760px;">
          <span>{{ row.bot }}</span>
          <span>{{ row.prompt }}</span>
          <span>{{ row.injection }}</span>
          <span>{{ row.confidence }}</span>
          <span>{{ row.policy }}</span>
        </div>
      </mat-card>

      <mat-card>
        <h3>JS-events log</h3>
        <div class="signal-stream" style="max-height: 260px; overflow:auto;">
          <div *ngFor="let row of logs">{{ row }}</div>
        </div>
      </mat-card>

      <mat-card>
        <h3>Auto profile cards per coin</h3>
        <div class="grid" style="grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); margin-top: 12px;">
          <div *ngFor="let coin of ['BTC', 'ETH', 'SOL', 'XRP']" class="signal-stream">
            <div><strong>{{ coin }}</strong></div>
            <div>Bot AI-config aanpassen</div>
            <div>Mode: adaptive</div>
          </div>
        </div>
      </mat-card>
    </div>
  `,
})
export class AiComponent {
  logs: string[] = ['AI initialized'];
  smartDetection = [
    { bot: 'Momentum-1', prompt: 'ok', injection: 'clean', confidence: '0.82', policy: 'allow' },
    { bot: 'Scalper-2', prompt: 'warn', injection: 'low', confidence: '0.64', policy: 'review' },
  ];

  agentForm = this.fb.nonNullable.group({
    provider: ['openai', Validators.required],
    model: ['gpt-5-mini', Validators.required],
    question: ['Analyseer BTC momentum', Validators.required],
  });

  constructor(
    private readonly fb: FormBuilder,
    private readonly signalsService: SignalsService,
  ) {}

  askAgent(): void {
    if (this.agentForm.invalid) {
      return;
    }
    const value = this.agentForm.getRawValue();
    const length = value.question.length;
    const featureA = Number((length / 100).toFixed(4));
    const featureB = Number((Math.min(length, 60) / 60).toFixed(4));

    this.signalsService
      .queueAI({
        symbol: 'BTC/USDT',
        features: [featureA, featureB, 0.21, 0.44],
        confidence_floor: 0,
        payload: { provider: value.provider, model: value.model, question: value.question },
      })
      .subscribe(() => {
        this.logs.unshift(`[${new Date().toISOString()}] Vraag AI Agent uitgevoerd (${value.model})`);
      });
  }

  makePlan(): void {
    this.logs.unshift(`[${new Date().toISOString()}] Actieplan gegenereerd`);
  }

  loadRecommendations(): void {
    this.logs.unshift(`[${new Date().toISOString()}] Aanbevelingen geladen`);
  }

  clearConversation(): void {
    this.logs = ['Gesprek gewist'];
  }

  runAutomode(): void {
    this.logs.unshift(`[${new Date().toISOString()}] Automode run gestart`);
  }
}
