import { expect, test } from '@playwright/test';
import path from 'node:path';

const PLAYER_URL = process.env.KEO_PLAYER_URL || 'http://localhost:8000';
const LISTENER_USER = process.env.KEO_LISTENER_USER || 'tam';
const LISTENER_PASS = process.env.KEO_LISTENER_PASS || 'player-test-pw';
const SCREENSHOT_DIR = process.env.KEO_SCREENSHOT_DIR || '';

async function saveShot(page: import('@playwright/test').Page, name: string) {
  if (!SCREENSHOT_DIR) return;
  await page.screenshot({ path: path.join(SCREENSHOT_DIR, name) });
}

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

  // Open /player and clear localStorage so initial volume defaults cleanly (Item 3)
  await page.goto(`${PLAYER_URL}/player`);
  await page.evaluate(() => localStorage.clear());
  await page.reload();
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
    // Item 3: initial volume > 0 on fresh localStorage
    const barVol = page.getByRole('slider', { name: 'Volume (Player bar)' });
    await expect(barVol).toBeVisible();
    const volNow = Number(await barVol.getAttribute('aria-valuenow'));
    expect(volNow).toBeGreaterThan(0);
    await page.getByRole('link', { name: 'Now Playing', exact: true }).click();
  }

  // Now Playing & synced lyrics seek
  const np = page.getByTestId('now-playing-view');
  await expect(np).toBeVisible();

  if (opts.mobile) {
    await saveShot(page, 'now-playing-mobile.png');
    await np.getByRole('button', { name: 'Lyrics' }).click();
    await expect(page.getByTestId('lyrics-container')).toBeVisible();
  } else {
    // Item 1: desktop 1280x800 cover + controls + lyrics fit cleanly inside viewport above bottom bar
    const bottomBarBox = await page.getByTestId('player-bottom-bar').boundingBox();
    const coverBox = await page.getByTestId('now-playing-cover').boundingBox();
    const controlsBox = await page.getByTestId('now-playing-controls').boundingBox();
    const lyricsBox = await page.getByTestId('lyrics-container').boundingBox();
    expect(bottomBarBox).not.toBeNull();
    expect(coverBox).not.toBeNull();
    expect(controlsBox).not.toBeNull();
    expect(lyricsBox).not.toBeNull();
    expect(coverBox!.y).toBeGreaterThanOrEqual(0);
    expect(controlsBox!.y + controlsBox!.height).toBeLessThanOrEqual(bottomBarBox!.y + 2);
    expect(lyricsBox!.y + lyricsBox!.height).toBeLessThanOrEqual(bottomBarBox!.y + 2);

    // Distinct slider aria-labels (Item 8)
    await expect(page.getByRole('slider', { name: 'Seek track (Now Playing)' })).toBeVisible();
    await expect(page.getByRole('slider', { name: 'Volume (Now Playing)' })).toBeVisible();
    await expect(page.getByRole('slider', { name: 'Seek track (Player bar)' })).toBeVisible();
    await expect(page.getByRole('slider', { name: 'Volume (Player bar)' })).toBeVisible();
  }

  const lyricsContainer = page.getByTestId('lyrics-container');
  const lyricButtons = lyricsContainer.locator('button[data-time]');
  await expect(lyricButtons.first()).toBeVisible();
  const count = await lyricButtons.count();
  const targetLyricIdx = count >= 18 ? 17 : Math.min(1, count - 1);
  await lyricButtons.nth(targetLyricIdx).click();
  // Wait for smooth scroll + ignoreScrollUntil window to finish
  await page.waitForTimeout(950);

  if (!opts.mobile) {
    await saveShot(page, 'now-playing-desktop-lyrics.png');

    // Item 2: manual scroll reveals clickable Sync button inside viewport above bottom bar
    const scrollInfo = await lyricsContainer.evaluate((el) => ({
      scrollHeight: el.scrollHeight,
      clientHeight: el.clientHeight,
      scrollTop: el.scrollTop,
    }));
    if (scrollInfo.scrollHeight > scrollInfo.clientHeight + 20) {
      await lyricsContainer.evaluate((el) => {
        el.scrollTop = 0;
        el.dispatchEvent(new Event('scroll'));
      });
      const syncBtn = page.getByTestId('lyrics-sync-btn');
      await expect(syncBtn).toBeVisible();
      const syncBox = await syncBtn.boundingBox();
      const barBox = await page.getByTestId('player-bottom-bar').boundingBox();
      expect(syncBox).not.toBeNull();
      expect(syncBox!.y + syncBox!.height).toBeLessThanOrEqual(barBox!.y);
      await syncBtn.click();
      await page.waitForTimeout(500);
      const afterSyncTop = await lyricsContainer.evaluate((el) => el.scrollTop);
      expect(afterSyncTop).toBeGreaterThan(0);

      // Item 2: Queue -> Lyrics retains/centers active line instead of resetting to 0
      await np.getByRole('button', { name: /Queue \(/ }).click();
      await saveShot(page, 'now-playing-desktop-queue.png');
      const queueControlsBox = await page.getByTestId('now-playing-controls').boundingBox();
      expect(queueControlsBox!.y + queueControlsBox!.height).toBeLessThanOrEqual(barBox!.y + 2);
      await np.getByRole('button', { name: 'Lyrics' }).click();
      await page.waitForTimeout(300);
      const afterSwitchTop = await lyricsContainer.evaluate((el) => el.scrollTop);
      expect(afterSwitchTop).toBeGreaterThan(0);
    }

    // Item 1: tall desktop check (~950px)
    await page.setViewportSize({ width: 1280, height: 950 });
    await page.waitForTimeout(250);
    await saveShot(page, 'now-playing-desktop-tall-lyrics.png');
    const tallBarBox = await page.getByTestId('player-bottom-bar').boundingBox();
    const tallControlsBox = await page.getByTestId('now-playing-controls').boundingBox();
    expect(tallControlsBox!.y + tallControlsBox!.height).toBeLessThanOrEqual(tallBarBox!.y + 2);
    await page.setViewportSize({ width: 1280, height: 800 });
    await page.waitForTimeout(150);
  }

  // Let test track record real history (>= 5s played threshold)
  if (historyPosts.length === 0) {
    await page.waitForTimeout(opts.mobile ? 5200 : 1500);
  }

  // Item 3: next/prev while paused keeps paused state
  const npControls = opts.mobile ? np : page.getByTestId('now-playing-controls');
  const pauseBtn = npControls.getByRole('button', { name: 'Pause' });
  if (await pauseBtn.isVisible().catch(() => false)) {
    await pauseBtn.click();
    await expect(npControls.getByRole('button', { name: 'Play', exact: true })).toBeVisible();
    await npControls.getByRole('button', { name: 'Next track' }).click();
    await page.waitForTimeout(200);
    await expect(npControls.getByRole('button', { name: 'Play', exact: true })).toBeVisible();
    await npControls.getByRole('button', { name: 'Previous track' }).click();
    await page.waitForTimeout(200);
    await expect(npControls.getByRole('button', { name: 'Play', exact: true })).toBeVisible();
  }

  // Queue controls (shuffle, repeat, next)
  await np.getByRole('button', { name: 'Toggle shuffle' }).first().click();
  await np.getByRole('button', { name: /Repeat:/ }).first().click();
  await np.getByRole('button', { name: 'Next track' }).first().click();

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
    await page.getByRole('link', { name: 'Home' }).first().click();
    await page.getByRole('button', { name: 'Toggle favorite' }).first().click();
    if (opts.mobile) {
      await page.getByRole('link', { name: 'Favs' }).click();
    } else {
      await page.getByRole('link', { name: 'Favorites' }).click();
    }
  }
  await expect(page.getByRole('button', { name: 'Play all' })).toBeVisible();

  // Item 5: Search autofocus and no false "No matches found" flash
  await page.getByRole('link', { name: 'Search' }).first().click();
  const searchInput = page.locator('#player-search-input');
  await expect(searchInput).toBeFocused();
  await searchInput.fill('Test');
  expect(await page.getByText('No matches found').count()).toBe(0);
  await expect(page.getByRole('heading', { name: 'Tracks' })).toBeVisible({ timeout: 5000 });
  expect(await page.getByText('No matches found').count()).toBe(0);

  // Item 6: Create & add disabled when empty in Add to playlist modal
  await page.getByRole('link', { name: 'Home' }).first().click();
  await page.getByRole('button', { name: 'Add to playlist' }).first().click();
  const dialog = page.getByRole('dialog');
  const createAndAddBtn = dialog.getByRole('button', { name: 'Create & add' });
  await expect(createAndAddBtn).toBeDisabled();
  const disabledStyle = await createAndAddBtn.evaluate((el) => {
    const cs = window.getComputedStyle(el);
    return { opacity: Number(cs.opacity), cursor: cs.cursor };
  });
  expect(disabledStyle.opacity).toBeLessThanOrEqual(0.5);
  expect(disabledStyle.cursor).toBe('not-allowed');
  if (!opts.mobile) {
    await saveShot(page, 'modal-add-playlist-empty.png');
  }
  await dialog.locator('#quick-playlist-name').fill('Temp Check');
  await expect(createAndAddBtn).toBeEnabled();
  const enabledOpacity = await createAndAddBtn.evaluate((el) => Number(window.getComputedStyle(el).opacity));
  expect(enabledOpacity).toBe(1);
  if (!opts.mobile) {
    await saveShot(page, 'modal-add-playlist-filled.png');
  }
  await page.keyboard.press('Escape');
  await expect(dialog).toBeHidden();

  // Create a playlist and add a track from Home
  const plName = opts.mobile ? 'Mobile Mix' : 'Desktop Mix';
  await page.getByRole('link', { name: 'Playlists' }).first().click();
  await page.getByRole('button', { name: 'New playlist' }).click();
  await expect(page.locator('#new-playlist-name')).toBeFocused();
  await page.locator('#new-playlist-name').fill(plName);
  await page.getByRole('button', { name: 'Create', exact: true }).click();
  await expect(page.getByRole('heading', { name: plName })).toBeVisible();

  await page.getByRole('link', { name: 'Home' }).first().click();
  await page.getByRole('button', { name: 'Add to playlist' }).first().click();
  await page.getByRole('dialog').getByRole('button', { name: plName }).click();
  await page.getByRole('link', { name: 'Playlists' }).first().click();
  await page.getByRole('link', { name: plName }).first().click();
  await expect(page.getByText('1 track', { exact: true })).toBeVisible();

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
