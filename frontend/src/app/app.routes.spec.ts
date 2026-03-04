import { routes } from './app.routes';


describe('app routes', () => {
  it('should include Dutch enterprise routes', () => {
    const root = routes.find((route) => route.path === '');
    const children = root?.children ?? [];
    const paths = children.map((route) => route.path);

    expect(paths).toContain('orders');
    expect(paths).toContain('bots');
    expect(paths).toContain('markten');
    expect(paths).toContain('portemonnees');
    expect(paths).toContain('rapporten');
  });
});
