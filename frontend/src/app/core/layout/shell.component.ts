import { CommonModule } from '@angular/common';
import { Component } from '@angular/core';
import { RouterLink, RouterLinkActive, RouterOutlet } from '@angular/router';

interface NavItem {
  label: string;
  route: string;
  exact: boolean;
  icon: string;
}

@Component({
  selector: 'app-shell',
  standalone: true,
  imports: [CommonModule, RouterOutlet, RouterLink, RouterLinkActive],
  template: `
    <div class="ce-app-shell">
      <aside class="ce-sidebar">
        <div class="ce-brand">
          <div class="ce-brand-icon">CE</div>
          <div>
            <div class="ce-brand-title">CryptoEngine</div>
            <div class="ce-brand-subtitle">Desktop V2</div>
          </div>
        </div>

        <nav class="ce-nav">
          <a
            *ngFor="let item of mainNav"
            class="ce-nav-item"
            [routerLink]="item.route"
            routerLinkActive="is-active"
            [routerLinkActiveOptions]="{ exact: item.exact }"
          >
            <span class="ce-nav-icon">{{ item.icon }}</span>
            <span>{{ item.label }}</span>
          </a>
        </nav>

        <div class="ce-demo-card">
          <div class="ce-demo-badge">DEMO MODUS</div>
          <p>Live-wallets optioneel.</p>
          <p>Functieschakelaars beschermen tegen ongewenste live-acties.</p>
        </div>
      </aside>

      <main class="ce-main">
        <router-outlet />
      </main>
    </div>
  `,
})
export class ShellComponent {
  readonly mainNav: NavItem[] = [
    { label: 'Overzicht', route: '/', exact: true, icon: '>' },
    { label: 'Bots', route: '/bots', exact: false, icon: '>' },
    { label: 'Markten', route: '/markten', exact: false, icon: '>' },
    { label: 'Portemonnees', route: '/portemonnees', exact: false, icon: '>' },
    { label: 'Orders', route: '/orders', exact: false, icon: '>' },
    { label: 'AI', route: '/ai', exact: false, icon: '>' },
    { label: 'Nieuws', route: '/nieuws', exact: false, icon: '>' },
    { label: 'Grafieken', route: '/grafieken', exact: false, icon: '>' },
    { label: 'Portfolio', route: '/portfolio', exact: false, icon: '>' },
    { label: 'Risk & Limits', route: '/risk-limits', exact: false, icon: '>' },
    { label: 'Alerts', route: '/alerts', exact: false, icon: '>' },
    { label: 'Rapporten', route: '/rapporten', exact: false, icon: '>' },
    { label: 'Admin', route: '/admin', exact: false, icon: '>' },
    { label: 'Instellingen', route: '/instellingen', exact: false, icon: '>' },
  ];
}
