import fs from 'node:fs';
import { expect, test, type Page } from '@playwright/test';

function readToken(): string {
  if (process.env.KEO_TOKEN) return process.env.KEO_TOKEN;
  const envText = fs.readFileSync('.env', 'utf8');
  const match = envText.match(/^KEO_TOKEN=(.+)$/m);
  if (!match) throw new Error('KEO_TOKEN not found in environment or .env');
  return match[1].trim();
}

async function signIn(page: Page) {
  await page.goto('/');
  await expect(page).toHaveURL(/\/login$/);
  await page.locator('input[name="password"]').fill(readToken());
  await page.getByRole('button', { name: 'Sign in' }).click();
  await expect(page).toHaveURL(/\/$/);
}

async function assertNoHorizontalOverflow(page: Page, route: string) {
  const overflow = await page.evaluate(() => ({
    scrollWidth: document.documentElement.scrollWidth,
    innerWidth: window.innerWidth,
  }));
  expect(
    overflow.scrollWidth,
    `Horizontal overflow on ${route} (${overflow.scrollWidth} > ${overflow.innerWidth})`,
  ).toBeLessThanOrEqual(overflow.innerWidth + 1);
}

test('desktop UI polish across core views', async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  const errors: string[] = [];
  page.on('pageerror', (err) => errors.push(`pageerror: ${err.message}`));
  page.on('console', (msg) => {
    if (msg.type() === 'error') errors.push(`console.error: ${msg.text()}`);
  });

  await signIn(page);

  // Home: Jobs card links to /activity + floating search modal + bottom user menu
  const home = page.locator('#dashboard-panel-home');
  await expect(home.getByRole('link', { name: 'Open activity' })).toHaveAttribute('href', '/activity');
  await expect(page.getByRole('button', { name: /User menu/ })).toBeVisible();
  await page.getByRole('button', { name: 'Search library and new songs' }).click();
  const searchDialog = page.getByRole('dialog');
  await expect(searchDialog).toBeVisible();
  await expect(searchDialog.getByPlaceholder('Search your library or new songs, artists, albums...')).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(searchDialog).toBeHidden();
  await assertNoHorizontalOverflow(page, '/');

  // Library: toolbar, dropdown, tabs, grid/list toggle, slideover
  await page.goto('/library');
  await expect(page.getByRole('button', { name: 'Rescan' })).toBeVisible();
  await assertNoHorizontalOverflow(page, '/library');

  await page.getByRole('button', { name: 'Library actions' }).click();
  await expect(page.getByRole('menuitem', { name: 'Preview rename' })).toBeVisible();
  await expect(page.getByRole('menuitem', { name: 'Organize library' })).toBeVisible();
  await expect(page.getByRole('menuitem', { name: 'Trash' })).toBeVisible();
  await page.keyboard.press('Escape');

  await page.getByRole('tab', { name: /Non-albums/ }).click();
  await expect(page).toHaveURL(/view=non-albums/);

  await page.getByRole('button', { name: 'List view' }).click();
  const nonAlbumRowCount = await page.locator('table tbody tr').count();
  if (nonAlbumRowCount > 0) {
    await expect(page.locator('table')).toBeVisible();
  }

  // Switch back to Albums grid and open album slideover if albums exist
  await page.getByRole('tab', { name: /^Albums/ }).click();
  await page.getByRole('button', { name: 'Grid view' }).click();
  const albumCard = page.locator('#dashboard-panel-library .grid > div').first();
  if ((await albumCard.count()) > 0) {
    await albumCard.click();
    const dialog = page.getByRole('dialog');
    await expect(dialog).toBeVisible();
    await expect(dialog.getByRole('button', { name: 'Sync from Deezer' })).toBeVisible();
    await page.keyboard.press('Escape');
    await expect(dialog).toBeHidden();
  }

  // Song detail: breadcrumb, audio details, More dropdown -> confirmation modal (cancel)
  await page.goto('/library?view=non-albums');
  const songLink = page.locator('#dashboard-panel-library a[href^="/library/"]').first();
  if ((await songLink.count()) > 0) {
    await songLink.click();
    await expect(page).toHaveURL(/\/library\/(spotify|video|song)\//);
    await expect(page.getByRole('navigation', { name: 'breadcrumb' })).toBeVisible();
    await expect(page.getByRole('heading', { name: 'Audio details' })).toBeVisible();
    await assertNoHorizontalOverflow(page, page.url());

    const moreBtn = page.getByRole('button', { name: 'More actions' });
    if ((await moreBtn.count()) > 0) {
      await moreBtn.click();
      await page.getByRole('menuitem', { name: 'Remove file' }).click();
      const confirmDialog = page.getByRole('dialog', { name: 'Remove audio file?' });
      await expect(confirmDialog).toBeVisible();
      await confirmDialog.getByRole('button', { name: 'Cancel' }).click();
      await expect(confirmDialog).toBeHidden();
    }
  }

  // Search: renders SongList or empty state
  await page.goto('/search');
  await assertNoHorizontalOverflow(page, '/search');

  // Settings: multi-section tabs + UFileUpload on Connections
  await page.goto('/settings/general');
  await expect(page.getByRole('heading', { name: 'Audio & Downloads' })).toBeVisible();
  await assertNoHorizontalOverflow(page, '/settings/general');

  await page.goto('/settings/connections');
  await expect(page.getByText('YouTube Music & Cookies')).toBeVisible();
  await expect(page.getByText('Select cookies.txt')).toBeVisible();
  await assertNoHorizontalOverflow(page, '/settings/connections');

  await page.goto('/system/status');
  await expect(page.getByText('Disk Space')).toBeVisible();
  await assertNoHorizontalOverflow(page, '/system/status');

  await page.goto('/system/tasks');
  await expect(page.getByText('Scheduled tasks')).toBeVisible();
  await assertNoHorizontalOverflow(page, '/system/tasks');

  await page.goto('/settings/security');
  await expect(page.getByRole('heading', { name: 'Security & API' })).toBeVisible();
  await assertNoHorizontalOverflow(page, '/settings/security');

  // Trash, Activity, Review
  for (const route of ['/library/trash', '/activity', '/review']) {
    await page.goto(route);
    await expect(page.locator('body')).not.toBeEmpty();
    await assertNoHorizontalOverflow(page, route);
  }

  expect(errors).toEqual([]);
});

test('mobile viewport has no horizontal overflow across core views', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  const errors: string[] = [];
  page.on('pageerror', (err) => errors.push(`pageerror: ${err.message}`));
  page.on('console', (msg) => {
    if (msg.type() === 'error') errors.push(`console.error: ${msg.text()}`);
  });

  await signIn(page);

  for (const route of ['/', '/library', '/search', '/settings/general', '/settings/connections', '/settings/security', '/system/status', '/system/tasks', '/system/backups', '/system/events', '/system/logs', '/library/trash', '/activity', '/review']) {
    await page.goto(route);
    await expect(page.locator('body')).not.toBeEmpty();
    await assertNoHorizontalOverflow(page, route);
  }

  expect(errors).toEqual([]);
});
