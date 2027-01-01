import { expect, test } from '@playwright/test';

const PLAYER_URL = process.env.KEO_PLAYER_URL || 'http://localhost:8000';
const LISTENER_USER = process.env.KEO_LISTENER_USER || 'tam';
const LISTENER_PASS = process.env.KEO_LISTENER_PASS || 'player-test-pw';

async function runPlayerFlow(page: import('@playwright/test').Page, opts: { mobile: boolean }) {
  const errors: string[] = [];
  const sseRequests: string[] = [];
  const historyPosts: number[] = [];
  page.on('request', (req) => {
    if (req.url().includes('/api/events')) sseRequests.push(req.url());
  });
  page.on('response', (res) => {
    if (res.url().includes('/api/player/history') && res.request().method() === 'POST') {
      historyPosts.push(res.status());
    }
  });

  // PWA assets served cleanly
  const manifestRes = await page.request.get(`${PLAYER_URL}/manifest.webmanifest`);
  expect(manifestRes.status()).toBe(200);
  const manifest = await manifestRes.json();
  expect(manifest.start_url).toBe('/player');

  const swRes = await page.request.get(`${PLAYER_URL}/sw.js`);
  expect(swRes.status()).toBe(200);

  // Open /player and sign in as listener (before login, /api/player/auth/me intentionally returns 401)
  await page.goto(`${PLAYER_URL}/player`);
  await expect(page.locator('#player-username')).toBeVisible();
  page.on('pageerror', (err) => errors.push(`pageerror: ${err.message}`));
  page.on('console', (msg) => {
    if (msg.type() === 'error') errors.push(`console.error: ${msg.text()}`);
  });
  await page.locator('#player-username').fill(LISTENER_USER);
  await page.locator('#player-password').fill(LISTENER_PASS);
  await page.getByRole('button', { name: 'Sign in' }).click();
  await expect(page.getByText('Welcome back')).toBeVisible();

  // Play a track from Home
  await page.getByRole('button', { name: 'Play', exact: true }).click();
  if (opts.mobile) {
    await expect(page.getByTestId('player-mini-bar')).toBeVisible();
    await page.getByTestId('player-mini-bar').getByRole('button').first().click();
  } else {
    await expect(page.getByTestId('player-bottom-bar')).toBeVisible();
    await page.getByRole('link', { name: 'Now Playing', exact: true }).click();
  }

  // Now Playing & synced lyrics seek
  await expect(page.getByTestId('now-playing-view')).toBeVisible();
  if (opts.mobile) {
    await page.getByTestId('now-playing-view').getByRole('button', { name: 'Lyrics' }).click();
  }
  const lyricButtons = page.getByTestId('lyrics-container').locator('button[data-time]');
  await expect(lyricButtons.first()).toBeVisible();
  await lyricButtons.nth(1).click();
  // Let the 6s test track play from 5s to end so real history (completed: true) is recorded.
  await page.waitForTimeout(1800);

  // Queue controls (shuffle, repeat, next)
  await page.getByRole('button', { name: 'Toggle shuffle' }).first().click();
  await page.getByRole('button', { name: /Repeat:/ }).first().click();
  await page.getByRole('button', { name: 'Next track' }).first().click();

  // Ensure track starts unstarred so toggling always leaves it starred (tests share listener DB).
  const starBtn = page.getByRole('button', { name: 'Toggle favorite' }).first();
  await starBtn.click();
  if (opts.mobile) {
    await page.getByRole('link', { name: 'Favs' }).click();
  } else {
    await page.getByRole('link', { name: 'Favorites' }).click();
  }
  await expect(page.getByRole('heading', { name: 'Favorites', exact: true })).toBeVisible();
  if ((await page.getByRole('button', { name: 'Play all' }).count()) === 0) {
    // Track was already starred before desktop/mobile run; re-star it.
    await page.getByRole('link', { name: 'Home' }).first().click();
    await page.getByRole('button', { name: 'Toggle favorite' }).first().click();
    if (opts.mobile) {
      await page.getByRole('link', { name: 'Favs' }).click();
    } else {
      await page.getByRole('link', { name: 'Favorites' }).click();
    }
  }
  await expect(page.getByRole('button', { name: 'Play all' })).toBeVisible();

  // Create a playlist and add a track from Home
  const plName = opts.mobile ? 'Mobile Mix' : 'Desktop Mix';
  await page.getByRole('link', { name: 'Playlists' }).first().click();
  await page.getByRole('button', { name: 'New playlist' }).click();
  await page.locator('#new-playlist-name').fill(plName);
  await page.getByRole('button', { name: 'Create', exact: true }).click();
  await expect(page.getByRole('heading', { name: plName })).toBeVisible();

  await page.getByRole('link', { name: 'Home' }).first().click();
  await page.getByRole('button', { name: 'Add to playlist' }).first().click();
  await page.getByRole('dialog').getByRole('button', { name: plName }).click();
  await page.getByRole('link', { name: 'Playlists' }).first().click();
  await page.getByRole('link', { name: plName }).first().click();
  await expect(page.getByText('1 tracks')).toBeVisible();

  // Confirm real history recorded from playback appears in History view
  await page.getByRole('link', { name: 'History' }).first().click();
  await expect(page.getByRole('heading', { name: 'History', exact: true })).toBeVisible();
  await page.getByRole('button', { name: 'Play log' }).click();
  await expect(page.getByText(/completed|\d+s/).first()).toBeVisible({ timeout: 10000 });
  expect(historyPosts).toContain(200);

  // No manager SSE /api/events calls on /player
  expect(sseRequests).toEqual([]);
  expect(errors).toEqual([]);
}

test('desktop player flow (1280x800)', async ({ page }) => {
  await page.setViewportSize({ width: 1280, height: 800 });
  await runPlayerFlow(page, { mobile: false });
});

test('mobile player flow (390x844)', async ({ page }) => {
  await page.setViewportSize({ width: 390, height: 844 });
  await runPlayerFlow(page, { mobile: true });
});
