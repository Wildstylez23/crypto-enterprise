import { AfterViewInit, Component, ElementRef, Input } from '@angular/core';

@Component({
  selector: 'app-tradingview-widget',
  standalone: true,
  template: '<div class="tv-widget" style="min-height: 420px;"></div>',
})
export class TradingviewWidgetComponent implements AfterViewInit {
  @Input() symbol = 'BINANCE:BTCUSDT';

  constructor(private readonly host: ElementRef<HTMLElement>) {}

  ngAfterViewInit(): void {
    const container = this.host.nativeElement.querySelector('.tv-widget');
    if (!container) {
      return;
    }

    const script = document.createElement('script');
    script.src = 'https://s3.tradingview.com/external-embedding/embed-widget-advanced-chart.js';
    script.async = true;
    script.type = 'text/javascript';
    script.innerHTML = JSON.stringify({
      autosize: true,
      symbol: this.symbol,
      interval: '60',
      timezone: 'Etc/UTC',
      theme: 'dark',
      style: '1',
      locale: 'en',
      allow_symbol_change: true,
      withdateranges: true,
      hide_top_toolbar: false,
      save_image: false
    });
    container.appendChild(script);
  }
}
