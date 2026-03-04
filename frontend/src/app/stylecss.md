. Project Structure (Recommended)
src/
 ├ styles/
 │   ├ _tokens.scss
 │   ├ _theme.scss
 │   ├ _dark-theme.scss
 │   ├ _components.scss
 │
 ├ app/
 │   ├ dashboard/
 │   │   ├ dashboard.component.ts
 │   │   ├ dashboard.component.html
 │   │   ├ dashboard.component.scss
 │
 ├ styles.scss
3. Material 3 Design Tokens

styles/_tokens.scss

@use '@angular/material' as mat;

/* Base color palettes */

$primary-palette: mat.$azure-palette;
$secondary-palette: mat.$rose-palette;
$neutral-palette: mat.$neutral-palette;

/* Typography tokens */

$typography-config: mat.define-typography-config(
  $font-family: 'Inter, Roboto, Arial',
  $headline-large: mat.define-typography-level(32px, 40px, 700),
  $headline-medium: mat.define-typography-level(28px, 36px, 600),
  $title-large: mat.define-typography-level(20px, 28px, 600),
  $body-large: mat.define-typography-level(16px, 24px, 400),
  $body-medium: mat.define-typography-level(14px, 20px, 400)
);

/* Density token */

$density-config: 0;
4. Material 3 Theme Definition

styles/_theme.scss

@use '@angular/material' as mat;
@use './tokens' as tokens;

/* Light Theme */

$light-theme: mat.define-theme(
  (
    color: (
      theme-type: light,
      primary: tokens.$primary-palette,
      secondary: tokens.$secondary-palette,
    ),

    typography: tokens.$typography-config,

    density: tokens.$density-config,
  )
);
5. Dark Theme

styles/_dark-theme.scss

@use '@angular/material' as mat;
@use './tokens' as tokens;

$dark-theme: mat.define-theme(
  (
    color: (
      theme-type: dark,
      primary: tokens.$primary-palette,
      secondary: tokens.$secondary-palette,
    ),

    typography: tokens.$typography-config,

    density: tokens.$density-config,
  )
);
6. Global Styles

styles.scss

@use '@angular/material' as mat;
@use './styles/theme' as light;
@use './styles/dark-theme' as dark;

@include mat.core();

/* Apply default theme */

:root {
  @include mat.all-component-themes(light.$light-theme);
}

/* Dark theme */

.dark-theme {
  @include mat.all-component-colors(dark.$dark-theme);
}
7. Theme Toggle (Angular)

app.component.ts

import { Component } from '@angular/core';

@Component({
  selector: 'app-root',
  template: `
    <button mat-raised-button (click)="toggleTheme()">
      Toggle Theme
    </button>

    <app-dashboard></app-dashboard>
  `
})
export class AppComponent {

  isDark = false;

  toggleTheme() {
    this.isDark = !this.isDark;

    if (this.isDark) {
      document.body.classList.add('dark-theme');
    } else {
      document.body.classList.remove('dark-theme');
    }
  }
}
8. Dashboard Layout (Angular Material)

dashboard.component.html

<div class="dashboard-container">

  <mat-sidenav-container>

    <mat-sidenav mode="side" opened>

      <h3>Creative Tim</h3>

      <mat-nav-list>
        <a mat-list-item>Dashboard</a>
        <a mat-list-item>Tables</a>
        <a mat-list-item>Billing</a>
        <a mat-list-item>Notifications</a>
      </mat-nav-list>

    </mat-sidenav>

    <mat-sidenav-content>

      <div class="dashboard-content">

        <!-- KPI Cards -->

        <div class="kpi-row">

          <mat-card class="kpi-card">
            <mat-card-title>Today's Money</mat-card-title>
            <h2>$53k</h2>
            <span class="positive">+55% than last week</span>
          </mat-card>

          <mat-card class="kpi-card">
            <mat-card-title>Today's Users</mat-card-title>
            <h2>2300</h2>
            <span class="positive">+3% than last month</span>
          </mat-card>

          <mat-card class="kpi-card">
            <mat-card-title>Ads Views</mat-card-title>
            <h2>3,462</h2>
            <span class="negative">-2% than yesterday</span>
          </mat-card>

          <mat-card class="kpi-card">
            <mat-card-title>Sales</mat-card-title>
            <h2>$103,430</h2>
            <span class="positive">+5% than yesterday</span>
          </mat-card>

        </div>

        <!-- Charts -->

        <div class="charts-row">

          <mat-card>
            <mat-card-title>Website Views</mat-card-title>
            <canvas id="chart1"></canvas>
          </mat-card>

          <mat-card>
            <mat-card-title>Daily Sales</mat-card-title>
            <canvas id="chart2"></canvas>
          </mat-card>

          <mat-card>
            <mat-card-title>Completed Tasks</mat-card-title>
            <canvas id="chart3"></canvas>
          </mat-card>

        </div>

      </div>

    </mat-sidenav-content>

  </mat-sidenav-container>

</div>
9. Dashboard Layout Styling

dashboard.component.scss

.dashboard-container {
  height: 100vh;
}

.dashboard-content {
  padding: 24px;
}

.kpi-row {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 16px;
}

.kpi-card {
  padding: 16px;
}

.positive {
  color: #4caf50;
}

.negative {
  color: #f44336;
}

.charts-row {
  margin-top: 24px;
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 16px;
}
10. Import Angular Material Modules

app.module.ts

import { MatCardModule } from '@angular/material/card';
import { MatButtonModule } from '@angular/material/button';
import { MatSidenavModule } from '@angular/material/sidenav';
import { MatListModule } from '@angular/material/list';

@NgModule({
  imports: [
    MatCardModule,
    MatButtonModule,
    MatSidenavModule,
    MatListModule
  ]
})
export class AppModule {}
11. What Material 3 Tokens Angular Generates

Angular Material internally generates tokens like:

--md-sys-color-primary
--md-sys-color-surface
--md-sys-color-background
--md-sys-color-outline

Components automatically use these tokens.

Example card styles:

mat-card
 ├ container-color → surface
 ├ text-color → on-surface
 └ elevation → level1