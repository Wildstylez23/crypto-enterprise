import { Injectable } from '@angular/core';

import { ApiService } from './api.service';
import {
  AlertItem,
  ChartOpportunity,
  ChartRecommendation,
  EngineStatus,
  ExchangeLink,
  MarketRow,
  NewsItem,
  PortfolioBreakdownRow,
  PortfolioFx,
  PortfolioValue,
  ReportRow,
  Wallet,
} from '../shared/models/platform';

@Injectable({ providedIn: 'root' })
export class PlatformService {
  constructor(private readonly api: ApiService) {}

  engineStatus() {
    return this.api.get<EngineStatus>('/engine/status');
  }

  engineStart(actor_role: string) {
    return this.api.post<EngineStatus>('/engine/start', { actor_role });
  }

  engineStop(actor_role: string) {
    return this.api.post<EngineStatus>('/engine/stop', { actor_role });
  }

  engineRefresh(actor_role: string) {
    return this.api.post<EngineStatus>('/engine/refresh', { actor_role });
  }

  engineKillSwitch(actor_role: string) {
    return this.api.post<EngineStatus>('/engine/kill-switch', { actor_role });
  }

  engineAiKillSwitch(actor_role: string) {
    return this.api.post<EngineStatus>('/engine/ai-kill-switch', { actor_role });
  }

  engineResetKillSwitch(actor_role: string) {
    return this.api.post<EngineStatus>('/engine/reset-kill-switch', { actor_role });
  }

  marketSnapshot(exchange?: string, limit = 100) {
    const query = new URLSearchParams({ limit: String(limit) });
    if (exchange) {
      query.set('exchange', exchange);
    }
    return this.api.get<{ items: MarketRow[] }>(`/markets?${query.toString()}`);
  }

  marketMovers(exchange?: string, limit = 5) {
    const query = new URLSearchParams({ limit: String(limit) });
    if (exchange) {
      query.set('exchange', exchange);
    }
    return this.api.get<{ items: MarketRow[] }>(`/markets/movers?${query.toString()}`);
  }

  listNews(limit = 30) {
    return this.api.get<{ items: NewsItem[]; last_refresh_at: string | null; source: string }>(`/news?limit=${limit}`);
  }

  refreshNews(limit = 30) {
    return this.api.post<{ items: NewsItem[]; last_refresh_at: string | null; source: string }>(`/news/refresh?limit=${limit}`, {});
  }

  createDemoWallet(payload: { name: string; currency: string; start_capital: number }) {
    return this.api.post<Wallet>('/wallets/demo', payload);
  }

  connectWallet(payload: {
    exchange: string;
    account_label: string;
    mode: 'live' | 'demo';
    api_key: string;
    api_secret: string;
    passphrase?: string | null;
    required_for_green: boolean;
  }) {
    return this.api.post<ExchangeLink>('/wallets/connect', payload);
  }

  listWallets() {
    return this.api.get<{ wallets: Wallet[]; exchange_links: ExchangeLink[] }>('/wallets');
  }

  updateWallet(walletId: string, payload: { name?: string; currency?: string }) {
    return this.api.patch<Wallet>(`/wallets/${walletId}`, payload);
  }

  resetWallet(walletId: string) {
    return this.api.post<Wallet>(`/wallets/${walletId}/reset`, {});
  }

  deleteWallet(walletId: string) {
    return this.api.delete<{ deleted: boolean }>(`/wallets/${walletId}`);
  }

  resetDemoWallets() {
    return this.api.post<{ ok: boolean; updated: number }>('/wallets/demo/reset-all', {});
  }

  walletPositions(walletId?: string) {
    const query = walletId ? `?wallet_id=${encodeURIComponent(walletId)}` : '';
    return this.api.get<{ items: Array<Record<string, unknown>> }>(`/wallets/positions${query}`);
  }

  portfolioValue() {
    return this.api.get<PortfolioValue>('/portfolio/value');
  }

  portfolioFx() {
    return this.api.get<PortfolioFx>('/portfolio/fx');
  }

  portfolioCoverage() {
    return this.api.get<{ wallet_coverage_pct: number; position_coverage_pct: number }>('/portfolio/coverage');
  }

  portfolioBreakdown() {
    return this.api.get<{ items: PortfolioBreakdownRow[] }>('/portfolio/breakdown');
  }

  getRiskLimits() {
    return this.api.get<Record<string, unknown>>('/risk/limits');
  }

  setRiskLimits(payload: Record<string, unknown>) {
    return this.api.put<Record<string, unknown>>('/risk/limits', payload);
  }

  riskExposure() {
    return this.api.get<Record<string, unknown>>('/risk/exposure');
  }

  createAlert(payload: { name: string; status: string; severity: string; condition: string }) {
    return this.api.post<AlertItem>('/alerts', payload);
  }

  listAlerts() {
    return this.api.get<{ items: AlertItem[] }>('/alerts');
  }

  updateAlert(alertId: string, payload: Partial<AlertItem>) {
    return this.api.patch<AlertItem>(`/alerts/${alertId}`, payload);
  }

  deleteAlert(alertId: string) {
    return this.api.delete<{ deleted: boolean }>(`/alerts/${alertId}`);
  }

  listReports() {
    return this.api.get<{ items: ReportRow[] }>('/reports');
  }

  exportReport(payload: { report_type: string; format: string }) {
    return this.api.post<Record<string, unknown>>('/reports/export', payload);
  }

  adminUsers() {
    return this.api.get<{ items: Array<Record<string, unknown>> }>('/admin/users');
  }

  adminApiKeys() {
    return this.api.get<{ items: Array<Record<string, unknown>> }>('/admin/api-keys');
  }

  adminExchangeAccounts() {
    return this.api.get<{ items: Array<Record<string, unknown>> }>('/admin/exchange-accounts');
  }

  adminSystemHealth() {
    return this.api.get<Record<string, unknown>>('/admin/system-health');
  }

  adminLogs() {
    return this.api.get<{ items: Array<Record<string, unknown>> }>('/admin/logs');
  }

  chartCandles(payload: { symbol: string; limit: number }) {
    return this.api.post<{
      items: Array<{ ts: number; open: number; high: number; low: number; close: number; volume: number }>;
    }>('/charts/candles', payload);
  }

  chartAnalysis() {
    return this.api.get<Record<string, unknown>>('/charts/analysis');
  }

  chartOpportunities() {
    return this.api.get<{ items: ChartOpportunity[] }>('/charts/opportunities');
  }

  chartRecommendedSettings() {
    return this.api.get<{ items: ChartRecommendation[] }>('/charts/recommended-settings');
  }
}
