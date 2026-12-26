import fs from 'node:fs';
import { expect, test } from '@playwright/test';

function readUsername(): string {
  if (process.env.KEO_USERNAME) return process.env.KEO_USERNAME;
  const envText = fs.readFileSync('.env', 'utf8');
  const match = envText.match(/^KEO_USERNAME=(.+)$/m);
  return match ? match[1].trim() : 'admin';
}

function readToken(): string {
  if (process.env.KEO_TOKEN) return process.env.KEO_TOKEN;
  const envText = fs.readFileSync('.env', 'utf8');
  const match = envText.match(/^KEO_TOKEN=(.+)$/m);
  if (!match) throw new Error('KEO_TOKEN not found in environment or .env');
  return match[1].trim();
}

test('logs in and renders every deployed route without errors', async ({ page }) => {
  const errors: string[] = [];
  page.on('pageerror', (err) => errors.push(`pageerror: ${err.message}`));
  page.on('console', (msg) => {
    if (msg.type() === 'error') errors.push(`console.error: ${msg.text()}`);
  });

  await page.goto('/');
  await expect(page).toHaveURL(/\/login$/);
  await expect(page.locator('input[name="username"]')).toHaveValue('');
  await page.locator('input[name="username"]').fill(readUsername());
  await page.locator('input[name="password"]').fill(readToken());
  await page.getByRole('button', { name: 'Sign in' }).click();
  await expect(page).toHaveURL(/\/$/);

  const routes = [
    '/',
    '/library',
    '/library/trash',
    '/library/organize/preview',
    '/search',
    '/charts',
    '/moods',
    '/review',
    '/activity',
    '/settings',
    '/settings/general',
    '/settings/connections',
    '/settings/system',
    '/settings/security',
    '/system',
    '/system/status',
    '/system/tasks',
    '/system/backups',
    '/system/events',
    '/system/logs',
  ];

  for (const route of routes) {
    const res = await page.goto(route);
    expect(res?.status(), `HTTP status for ${route}`).toBeLessThan(400);
    await expect(page.locator('body')).not.toBeEmpty();
  }

  await page.goto('/');
  const home = page.locator('#dashboard-panel-home');
  await expect(home.getByText('Review', { exact: true })).toBeVisible();
  await expect(home.getByText('Library', { exact: true })).toBeVisible();
  await expect(home.getByText('Jobs', { exact: true })).toBeVisible();
  await expect(home.getByText('Missing', { exact: true })).toBeVisible();

  await page.goto('/library');
  await expect(page.getByRole('button', { name: 'Rescan' })).toBeVisible();

  await page.goto('/moods/ggMPOg1uX2RrdjJBOXNtbGE0');
  await expect(page.locator('a[href^="/playlists/"]').first()).toBeVisible();
  await expect(page.getByText('YouTube Music request failed')).toHaveCount(0);

  await page.goto('/settings');
  await expect(page.getByRole('heading', { name: 'Audio & Downloads' })).toBeVisible();
  await page.goto('/settings/connections');
  await expect(page.getByText('YouTube Music & Cookies')).toBeVisible();
  await page.goto('/settings/system');
  await expect(page).toHaveURL(/\/system\/status$/);
  await expect(page.getByText('Disk Space')).toBeVisible();
  await page.goto('/system/tasks');
  await expect(page.getByText('Scheduled tasks')).toBeVisible();
  await page.goto('/system/backups');
  await expect(page.getByRole('button', { name: 'Backup now' })).toBeVisible();
  await page.goto('/system/events');
  await expect(page.getByText(/Events \(/)).toBeVisible();
  await page.goto('/system/logs');
  await expect(page.getByText('Log files')).toBeVisible();
  await page.goto('/settings/security');
  await expect(page.getByRole('heading', { name: 'Security & API' })).toBeVisible();

  expect(errors).toEqual([]);
});
