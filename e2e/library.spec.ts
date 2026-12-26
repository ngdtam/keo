import fs from 'node:fs';
import { expect, test, type Page } from '@playwright/test';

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

async function signIn(page: Page) {
  await page.goto('/');
  await expect(page).toHaveURL(/\/login$/);
  await page.locator('input[name="username"]').fill(readUsername());
  await page.locator('input[name="password"]').fill(readToken());
  await page.getByRole('button', { name: 'Sign in' }).click();
  await expect(page).toHaveURL(/\/$/);
}

test('library management improvements: artists, scoped counts, sort, album bulk & slideover actions', async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  const errors: string[] = [];
  page.on('pageerror', (err) => errors.push(`pageerror: ${err.message}`));
  page.on('console', (msg) => {
    if (msg.type() === 'error') errors.push(`console.error: ${msg.text()}`);
  });

  await signIn(page);
  await page.goto('/library');
  await expect(page.getByRole('button', { name: 'Rescan' })).toBeVisible();

  const allPill = page.getByRole('button', { name: /^All \(\d+\)$/ });
  await expect(allPill).toBeVisible();
  const globalAllText = (await allPill.textContent()) ?? '';
  const globalTotal = Number(globalAllText.match(/\((\d+)\)/)?.[1] ?? 0);

  // Artists tab & scoped counts on artist selection
  await page.getByRole('tab', { name: /^Artists/ }).click();
  await expect(page).toHaveURL(/view=artists/);
  const firstArtistCard = page.locator('#dashboard-panel-library .grid > div.group.cursor-pointer').first();
  await expect(firstArtistCard).toBeVisible();
  if ((await firstArtistCard.count()) > 0) {
    await firstArtistCard.click();
    await expect(page.getByRole('button', { name: 'Check artist releases' })).toBeVisible();
    await expect(page.getByRole('tab', { name: /^Artists/ })).toBeHidden();
    await expect(page.getByText('Artist:', { exact: true })).toBeHidden();
    const scopedAllText = (await allPill.textContent()) ?? '';
    const scopedTotal = Number(scopedAllText.match(/\((\d+)\)/)?.[1] ?? 0);
    if (globalTotal > 1) {
      expect(scopedTotal).toBeLessThan(globalTotal);
    }
    await page.getByRole('button', { name: 'Clear', exact: true }).click();
    await expect(page.getByRole('button', { name: 'Check artist releases' })).toBeHidden();
    await expect(page.getByRole('tab', { name: /^Artists/ })).toBeVisible();
  }

  // Sort direction toggle & Completion sort
  await page.getByRole('tab', { name: /^Albums/ }).click();
  await page.getByRole('button', { name: /Sort direction:/ }).click();
  await expect(page).toHaveURL(/order=desc/);

  await page.locator('#library-sort').click();
  await page.getByRole('option', { name: 'Completion' }).click();
  await expect(page).toHaveURL(/sort=completion/);

  // Albums List view progress bar & bulk selection bar
  await page.getByRole('button', { name: 'List view' }).click();
  const firstAlbumRow = page.locator('table tbody tr').first();
  if ((await firstAlbumRow.count()) > 0) {
    await firstAlbumRow.getByRole('checkbox').click();
    await expect(page.getByText('1 album(s) selected')).toBeVisible();
    await expect(page.getByRole('button', { name: 'Download missing', exact: true })).toBeVisible();
    await expect(page.getByRole('button', { name: 'Sync from Deezer', exact: true })).toBeVisible();
    await expect(page.getByRole('button', { name: 'Delete selected', exact: true })).toBeVisible();
    await page.getByRole('button', { name: 'Clear', exact: true }).click();
    await expect(page.getByText('1 album(s) selected')).toBeHidden();

    // Open album slideover (switch to desc completion so owned tracks appear on first album)
    await page.getByRole('button', { name: /Sort direction:/ }).click();
    await expect(page).toHaveURL(/order=desc/);
    await page.locator('table tbody tr').first().locator('td').nth(1).click();
    const dialog = page.getByRole('dialog');
    await expect(dialog).toBeVisible();
    const playBtn = dialog.getByRole('button', { name: /^Play / }).first();
    if ((await playBtn.count()) > 0) {
      await expect(playBtn).toBeVisible();
    }
    const actionsBtn = dialog.getByRole('button', { name: /^Actions for / }).first();
    if ((await actionsBtn.count()) > 0) {
      await expect(actionsBtn).toBeVisible();
    }
    await page.keyboard.press('Escape');
    await expect(dialog).toBeHidden();
  }

  expect(errors).toEqual([]);
});

test('slideover audio preview does not show Failed to play on pause and replay', async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  const errors: string[] = [];
  page.on('pageerror', (err) => errors.push(`pageerror: ${err.message}`));
  page.on('console', (msg) => {
    if (msg.type() === 'error') errors.push(`console.error: ${msg.text()}`);
  });

  await signIn(page);
  await page.goto('/library?view=albums&sort=completion&order=desc');
  await expect(page.getByRole('button', { name: 'Rescan' })).toBeVisible();

  await page.getByRole('button', { name: 'List view' }).click();
  const firstAlbumTitle = page.locator('table tbody tr').first().locator('td').nth(1);
  await expect(firstAlbumTitle).toBeVisible();
  await firstAlbumTitle.click();

  const dialog = page.getByRole('dialog');
  await expect(dialog).toBeVisible();

  const playBtn = dialog.getByRole('button', { name: /^Play / }).first();
  await expect(playBtn).toBeVisible();
  await playBtn.click();

  const pauseBtn = dialog.getByRole('button', { name: /^Pause / }).first();
  await expect(pauseBtn).toBeVisible();
  await page.waitForTimeout(500);

  await pauseBtn.click();
  await expect(playBtn).toBeVisible();
  await page.waitForTimeout(500);
  expect(await page.getByText(/Failed to play/).count()).toBe(0);

  await playBtn.click();
  await page.waitForTimeout(500);
  expect(await page.getByText(/Failed to play/).count()).toBe(0);

  if ((await pauseBtn.count()) > 0) {
    await pauseBtn.click();
  }
  expect(errors).toEqual([]);
});

test('library list view keeps table column layout fixed while scrolling across tabs', async ({ page }) => {
  await page.setViewportSize({ width: 1440, height: 900 });
  const errors: string[] = [];
  page.on('pageerror', (err) => errors.push(`pageerror: ${err.message}`));
  page.on('console', (msg) => {
    if (msg.type() === 'error') errors.push(`console.error: ${msg.text()}`);
  });

  await signIn(page);
  await page.goto('/library');
  await expect(page.getByRole('button', { name: 'Rescan' })).toBeVisible();
  await page.getByRole('button', { name: 'List view' }).click();

  const tabPatterns = [/^Albums/, /^Non-albums/, /^Artists/];
  for (const pattern of tabPatterns) {
    await page.getByRole('tab', { name: pattern }).click();
    const table = page.locator('table').first();
    await expect(table).toBeVisible();

    const rowCount = await table.locator('tbody tr').count();
    if (rowCount === 0) continue;

    const tableLayout = await table.evaluate((el) => getComputedStyle(el).tableLayout);
    expect(tableLayout).toBe('fixed');

    const measureHeaders = async () =>
      table.locator('thead th').evaluateAll((ths) =>
        ths.map((th) => {
          const r = th.getBoundingClientRect();
          return { left: r.left, width: r.width };
        }),
      );

    const setScrollRatio = async (ratio: number) =>
      table.evaluate((el, r) => {
        let cur: HTMLElement | null = el.parentElement;
        while (cur) {
          const oy = getComputedStyle(cur).overflowY;
          if (oy === 'auto' || oy === 'scroll') {
            const max = Math.max(0, cur.scrollHeight - cur.clientHeight);
            cur.scrollTop = Math.round(max * r);
            return max;
          }
          cur = cur.parentElement;
        }
        const max = Math.max(0, document.documentElement.scrollHeight - window.innerHeight);
        window.scrollTo(0, Math.round(max * r));
        return max;
      }, ratio);

    await setScrollRatio(0);
    await page.waitForTimeout(150);
    const baseline = await measureHeaders();
    expect(baseline.length).toBeGreaterThan(0);

    for (const ratio of [0.35, 0.7, 0]) {
      await setScrollRatio(ratio);
      await page.waitForTimeout(150);
      const current = await measureHeaders();
      expect(current.length).toBe(baseline.length);
      for (let i = 0; i < baseline.length; i += 1) {
        expect(Math.abs(current[i].left - baseline[i].left)).toBeLessThanOrEqual(1);
        expect(Math.abs(current[i].width - baseline[i].width)).toBeLessThanOrEqual(1);
      }
    }
  }

  expect(errors).toEqual([]);
});
