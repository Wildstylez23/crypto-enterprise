import { Routes } from '@angular/router';

import { ShellComponent } from './core/layout/shell.component';
import { BacktestsComponent } from './features/backtests/backtests.component';
import { BotsComponent } from './features/bots/bots.component';
import { ChartsComponent } from './features/charts/charts.component';
import { DashboardComponent } from './features/dashboard/dashboard.component';
import { MarketsComponent } from './features/markets/markets.component';
import { NewsComponent } from './features/news/news.component';
import { OrdersComponent } from './features/orders/orders.component';
import { PortfolioComponent } from './features/portfolio/portfolio.component';
import { AdminComponent } from './features/admin/admin.component';
import { AlertsComponent } from './features/alerts/alerts.component';
import { ReportsComponent } from './features/reports/reports.component';
import { RiskLimitsComponent } from './features/risk-limits/risk-limits.component';
import { AiComponent } from './features/ai/ai.component';
import { SettingsComponent } from './features/settings/settings.component';
import { TradesComponent } from './features/trades/trades.component';
import { WalletsComponent } from './features/wallets/wallets.component';

export const routes: Routes = [
  {
    path: '',
    component: ShellComponent,
    children: [
      { path: '', component: DashboardComponent },
      { path: 'overzicht', redirectTo: '', pathMatch: 'full' },
      { path: 'backtests', component: BacktestsComponent },
      { path: 'trades', component: TradesComponent },
      { path: 'orders', component: OrdersComponent },
      { path: 'bots', component: BotsComponent },
      { path: 'markten', component: MarketsComponent },
      { path: 'portemonnees', component: WalletsComponent },
      { path: 'ai', component: AiComponent },
      { path: 'nieuws', component: NewsComponent },
      { path: 'grafieken', component: ChartsComponent },
      { path: 'portfolio', component: PortfolioComponent },
      { path: 'risk-limits', component: RiskLimitsComponent },
      { path: 'alerts', component: AlertsComponent },
      { path: 'rapporten', component: ReportsComponent },
      { path: 'admin', component: AdminComponent },
      { path: 'instellingen', component: SettingsComponent },
      { path: 'settings', redirectTo: 'instellingen', pathMatch: 'full' },
    ],
  },
];
