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
    // Item 3: initial volume > 0 on fresh localStorage + distinct bottom-bar slider aria-labels
    const barVol = page.getByRole('slider', { name: 'Volume (Player bar)' });
    await expect(barVol).toBeVisible();
    await expect(page.getByRole('slider', { name: 'Seek track (Player bar)' })).toBeVisible();
    const volNow = Number(await barVol.getAttribute('aria-valuenow'));
    expect(volNow).toBeGreaterThan(0);
    await page.getByRole('link', { name: 'Now Playing', exact: true }).click();
  }

  // Now Playing & synced lyrics seek
  const np = page.getByTestId('now-playing-view');
  await expect(np).toBeVisible();

  if (opts.mobile) {
    await saveShot(page, 'now-playing-mobile.png');
    await np.getByRole('button', { name: 'Lyrics', exact: true }).click();
    await expect(page.getByTestId('lyrics-container')).toBeVisible();
  } else {
    // Item 1 + Batch 4.1: desktop 1280x800 Now Playing hides duplicate bottom bar & fits cleanly in viewport
    await expect(page.getByTestId('player-bottom-bar')).toBeHidden();
    const coverBox = await page.getByTestId('now-playing-cover').boundingBox();
    const controlsBox = await page.getByTestId('now-playing-controls').boundingBox();
    const lyricsBox = await page.getByTestId('lyrics-container').boundingBox();
    expect(coverBox).not.toBeNull();
    expect(controlsBox).not.toBeNull();
    expect(lyricsBox).not.toBeNull();
    expect(coverBox!.y).toBeGreaterThanOrEqual(0);
    expect(controlsBox!.y + controlsBox!.height).toBeLessThanOrEqual(800);
    expect(lyricsBox!.y + lyricsBox!.height).toBeLessThanOrEqual(800);

    // Distinct slider aria-labels (Item 8)
    await expect(page.getByRole('slider', { name: 'Seek track (Now Playing)' })).toBeVisible();
    await expect(page.getByRole('slider', { name: 'Volume (Now Playing)' })).toBeVisible();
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
      expect(syncBox).not.toBeNull();
      expect(syncBox!.y + syncBox!.height).toBeLessThanOrEqual(800);
      await syncBtn.click();
      await page.waitForTimeout(500);
      const afterSyncTop = await lyricsContainer.evaluate((el) => el.scrollTop);
      expect(afterSyncTop).toBeGreaterThan(0);

      // Item 2: Queue -> Lyrics retains/centers active line instead of resetting to 0
      await np.getByRole('button', { name: /Queue \(/ }).click();
      await saveShot(page, 'now-playing-desktop-queue.png');
      const queueControlsBox = await page.getByTestId('now-playing-controls').boundingBox();
      expect(queueControlsBox!.y + queueControlsBox!.height).toBeLessThanOrEqual(800);
      await np.getByRole('button', { name: 'Lyrics', exact: true }).click();
      await page.waitForTimeout(300);
      const afterSwitchTop = await lyricsContainer.evaluate((el) => el.scrollTop);
      expect(afterSwitchTop).toBeGreaterThan(0);
    }

    // Item 1: tall desktop check (~950px)
    await page.setViewportSize({ width: 1280, height: 950 });
    await page.waitForTimeout(250);
    await saveShot(page, 'now-playing-desktop-tall-lyrics.png');
    const tallControlsBox = await page.getByTestId('now-playing-controls').boundingBox();
    expect(tallControlsBox!.y + tallControlsBox!.height).toBeLessThanOrEqual(950);
    await page.setViewportSize({ width: 1280, height: 800 });
    await page.waitForTimeout(150);
  }

  // Let test track record real history (>= 5s played threshold)
  if (historyPosts.length === 0) {
    await page.waitForTimeout(opts.mobile ? 5200 : 4500);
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

test('batch 1 reliability fixes (desktop 1280x800 + mobile 390x844)', async ({ browser }) => {
  test.setTimeout(60000);
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 } });
  const page = await ctx.newPage();

  // A1: force 404 on cover endpoints to verify clean fallback on every screen
  await page.route('**/api/player/tracks/*/cover', (route) => route.fulfill({ status: 404, body: '' }));

  await page.goto(`${PLAYER_URL}/player`);
  await page.evaluate(() => localStorage.clear());
  await page.reload();
  await page.locator('#player-username').fill(LISTENER_USER);
  await page.locator('#player-password').fill(LISTENER_PASS);
  await page.getByRole('button', { name: 'Sign in' }).click();
  await expect(page.getByText('Welcome back')).toBeVisible();
  await page.waitForTimeout(300);

  // A1: zero broken <img> elements on Home after 404
  const homeBroken = await page.evaluate(() =>
    Array.from(document.querySelectorAll('img')).filter((img) => img.complete && img.naturalWidth === 0).length,
  );
  expect(homeBroken).toBe(0);
  await saveShot(page, 'batch1-home-cover-fallback.png');

  // Start playing track 1 ("giá như" — synced LRC with [offset:+500])
  await page.locator('main button').filter({ hasText: 'giá như' }).first().click();
  await expect(page.getByTestId('player-bottom-bar')).toBeVisible();
  await page.waitForTimeout(250);

  // A1: bottom bar cover fallback + A12: aria-label on bottom bar cover button
  const bottomBroken = await page.evaluate(() =>
    Array.from(document.querySelectorAll('img')).filter((img) => img.complete && img.naturalWidth === 0).length,
  );
  expect(bottomBroken).toBe(0);
  await expect(page.getByRole('button', { name: 'Open Now Playing', exact: true })).toBeVisible();

  // A3: Now Playing synced LRC offset applied ([00:00.20] -> 0, [00:02.00] -> 1.5 with offset:+500)
  await page.getByRole('link', { name: 'Now Playing', exact: true }).click();
  await expect(page.getByTestId('lyrics-container')).toBeVisible();
  const times = await page
    .getByTestId('lyrics-container')
    .locator('button[data-time]')
    .evaluateAll((els) => els.slice(0, 2).map((el) => Number(el.getAttribute('data-time'))));
  if (times.length === 2 && process.env.KEO_BATCH1_OFFSET_TEST === '1') {
    expect(times[0]).toBe(0);
    expect(Math.abs(times[1] - 1.5)).toBeLessThan(0.01);
  }
  await saveShot(page, 'batch1-now-playing-cover-fallback.png');

  // A5: Fisher-Yates shuffle visits all tracks in queue without repeats; prev() walks back; toggle off restores order
  await page.getByRole('link', { name: 'Home', exact: true }).click();
  await page.getByRole('button', { name: 'Play', exact: true }).click();
  await page.getByRole('link', { name: 'Now Playing', exact: true }).click();
  await expect(page.getByTestId('now-playing-view')).toBeVisible();
  const np = page.getByTestId('now-playing-view');
  const queueCountText = await np.getByRole('button', { name: /Queue \(/ }).textContent();
  const queueLen = Number((queueCountText || '').match(/\d+/)?.[0] || 0);
  const currentTitle = async () => (await np.locator('h2').textContent() || '').trim();
  if (queueLen >= 3) {
    const first = await currentTitle();
    await np.getByRole('button', { name: 'Toggle shuffle' }).first().click();
    const visited = [first];
    // Step through full first cycle PLUS one track into the next shuffle cycle
    for (let i = 1; i <= queueLen; i += 1) {
      await np.getByRole('button', { name: 'Next track' }).first().click();
      await page.waitForTimeout(120);
      visited.push(await currentTitle());
    }
    expect(new Set(visited.slice(0, queueLen)).size).toBe(queueLen);
    expect(visited[queueLen]).not.toBe(visited[queueLen - 1]);

    // Pause and walk ALL the way back across the cycle boundary to index 0
    await np.getByRole('button', { name: 'Pause' }).first().click({ timeout: 1000 }).catch(() => undefined);
    for (let k = queueLen - 1; k >= 0; k -= 1) {
      await np.getByRole('button', { name: 'Previous track' }).first().click();
      await page.waitForTimeout(120);
      expect(await currentTitle()).toBe(visited[k]);
    }

    // Walk forward again -> must replay exact history before drawing a new shuffle order
    for (let k = 1; k <= queueLen; k += 1) {
      await np.getByRole('button', { name: 'Next track' }).first().click();
      await page.waitForTimeout(120);
      expect(await currentTitle()).toBe(visited[k]);
    }

    // Disable shuffle -> current track stays valid in original queue
    await np.getByRole('button', { name: 'Toggle shuffle' }).first().click();
    await page.waitForTimeout(100);
    const savedState = await page.evaluate(() => JSON.parse(localStorage.getItem('keo_player_state_v1') || '{}'));
    expect(savedState.shuffle).toBe(false);
    expect(savedState.queue.length).toBe(queueLen);
  }

  // A6: real UI reload preserves queue/track/paused/repeat; fresh tab with tombstone drops 404 UUID
  await np.getByRole('button', { name: /Repeat:/ }).first().click();
  await page.waitForTimeout(100);
  const liveStateBefore = await page.evaluate(() => JSON.parse(localStorage.getItem('keo_player_state_v1') || '{}'));
  expect(liveStateBefore.repeat).toBe('all');
  await page.reload();
  await expect(page.getByTestId('now-playing-controls').getByRole('button', { name: 'Play', exact: true })).toBeVisible({ timeout: 10000 });
  const afterState = await page.evaluate(() => JSON.parse(localStorage.getItem('keo_player_state_v1') || '{}'));
  expect(afterState.queue.length).toBe(liveStateBefore.queue.length);
  expect(afterState.repeat).toBe('all');
  await page.getByRole('link', { name: 'Home', exact: true }).click();
  await expect(page.getByTestId('player-bottom-bar')).toBeVisible({ timeout: 10000 });
  await expect(page.getByTestId('player-bottom-bar').getByRole('button', { name: 'Play', exact: true })).toBeVisible();

  // Tombstone recovery: seed state with deleted UUID in a fresh tab before app boots
  const expectedQueueBefore = afterState.queue.length;
  const tombstoneState = {
    ...afterState,
    queue: [
      {
        track_uuid: '00000000-0000-4000-8000-deadbeef0000',
        title: 'Deleted Tombstone',
        artist: 'Ghost',
        album: '',
        album_artist: '',
        album_id: '',
        artist_id: '',
        track_number: null,
        disc_number: null,
        year: '',
        genre: '',
        duration: 10,
        cover_url: '',
        stream_url: '/api/player/tracks/00000000-0000-4000-8000-deadbeef0000/stream',
        starred: false,
      },
      ...afterState.queue,
    ],
    currentIndex: 0,
    currentTime: 12,
  };
  const tombPage = await ctx.newPage();
  await tombPage.route('**/api/player/tracks/*/cover', (route) => route.fulfill({ status: 404, body: '' }));
  await tombPage.addInitScript((state) => {
    localStorage.setItem('keo_player_state_v1', JSON.stringify(state));
  }, tombstoneState);
  await tombPage.goto(`${PLAYER_URL}/player`);
  await expect(tombPage.getByTestId('player-bottom-bar')).toBeVisible({ timeout: 10000 });
  const restoredTitle = (await tombPage.getByTestId('player-bottom-bar').locator('button').nth(1).textContent() || '').trim();
  expect(restoredTitle).not.toBe('Deleted Tombstone');
  const tombAfter = await tombPage.evaluate(() => JSON.parse(localStorage.getItem('keo_player_state_v1') || '{}'));
  expect(tombAfter.queue.length).toBe(expectedQueueBefore);
  expect(tombAfter.currentTime).toBe(0);
  await tombPage.close();

  // A12: Space ignored while modal is open (Reka UI marks background aria-hidden, so inspect attribute directly)
  await page.getByRole('link', { name: 'Playlists', exact: true }).click();
  await page.getByRole('button', { name: 'New playlist' }).click();
  await expect(page.getByRole('dialog')).toBeVisible();
  await page.keyboard.press('Space');
  await page.waitForTimeout(150);
  expect(await page.locator('[data-testid="player-bottom-bar"] button[aria-label="Play"]').count()).toBe(1);
  await page.keyboard.press('Escape');
  await expect(page.getByRole('dialog')).toBeHidden();

  // A13: BroadcastChannel pauses tab 1 when tab 2 starts playing
  await page.getByRole('link', { name: 'Home', exact: true }).click();
  await page.locator('main button').filter({ hasText: 'giá như' }).first().click();
  await expect(page.getByTestId('player-bottom-bar').getByRole('button', { name: 'Pause' })).toBeVisible();
  const page2 = await ctx.newPage();
  await page2.route('**/api/player/tracks/*/cover', (route) => route.fulfill({ status: 404, body: '' }));
  await page2.goto(`${PLAYER_URL}/player`);
  await expect(page2.getByText('Welcome back')).toBeVisible();
  await page2.locator('main button').filter({ hasText: 'giá như' }).first().click();
  await page2.waitForTimeout(300);
  await expect(page2.getByTestId('player-bottom-bar').getByRole('button', { name: 'Pause' })).toBeVisible();
  await expect(page.getByTestId('player-bottom-bar').getByRole('button', { name: 'Play', exact: true })).toBeVisible();
  await page2.close();

  // A2 (desktop toast) + A4 (plain lyrics) when temp fixtures are present
  if (process.env.KEO_BATCH1_OFFSET_TEST === '1') {
    await page.getByRole('link', { name: 'Search', exact: true }).click();
    await page.locator('#player-search-input').fill('Plain Track');
    await expect(page.getByRole('heading', { name: 'Tracks' })).toBeVisible();
    await page.locator('main button').filter({ hasText: 'Plain Track' }).first().click();
    await page.getByRole('link', { name: 'Now Playing', exact: true }).click();
    await expect(page.getByTestId('lyrics-container')).toBeVisible();
    const plainPadTop = await page.getByTestId('lyrics-container').evaluate((el) => Number.parseFloat(getComputedStyle(el).paddingTop));
    expect(plainPadTop).toBeLessThanOrEqual(40);

    await page.getByRole('link', { name: 'Search', exact: true }).click();
    await page.locator('#player-search-input').fill('Broken Stream');
    await expect(page.getByRole('heading', { name: 'Tracks' })).toBeVisible();
    await page.locator('main button').filter({ hasText: 'Broken Stream' }).first().click();
    await expect(page.getByText('Unable to play this audio stream.').first()).toBeVisible({ timeout: 5000 });
  }
  await ctx.close();

  // Mobile 390x844 checks: A1, A2, A11, A12
  const mctx = await browser.newContext({ viewport: { width: 390, height: 844 } });
  const mpage = await mctx.newPage();
  await mpage.route('**/api/player/tracks/*/cover', (route) => route.fulfill({ status: 404, body: '' }));
  await mpage.goto(`${PLAYER_URL}/player`);
  await mpage.evaluate(() => localStorage.clear());
  await mpage.reload();
  await mpage.locator('#player-username').fill(LISTENER_USER);
  await mpage.locator('#player-password').fill(LISTENER_PASS);
  await mpage.getByRole('button', { name: 'Sign in' }).click();
  await expect(mpage.getByText('Welcome back')).toBeVisible();

  await mpage.locator('main button').filter({ hasText: 'giá như' }).first().click();
  await expect(mpage.getByTestId('player-mini-bar')).toBeVisible();

  // A12: mini-bar favorite button >= 36px
  const miniStarBox = await mpage.getByTestId('player-mini-bar').getByRole('button', { name: 'Toggle favorite' }).boundingBox();
  expect(miniStarBox).not.toBeNull();
  expect(miniStarBox!.width).toBeGreaterThanOrEqual(36);
  expect(miniStarBox!.height).toBeGreaterThanOrEqual(36);

  // A11: mobile Now Playing Cover tab has exactly 1 visible Toggle favorite button
  await mpage.getByTestId('player-mini-bar').getByRole('button').first().click();
  const mnp = mpage.getByTestId('now-playing-view');
  await expect(mnp).toBeVisible();
  const visibleStars = await mnp.getByRole('button', { name: 'Toggle favorite' }).evaluateAll((els) =>
    els.filter((el) => {
      const r = el.getBoundingClientRect();
      return r.width > 0 && r.height > 0;
    }).length,
  );
  expect(visibleStars).toBe(1);

  // A12: mobile queue buttons >= 36px
  await mnp.getByRole('button', { name: /Queue \(/ }).click();
  const removeBox = await mnp.getByRole('button', { name: 'Remove from queue' }).first().boundingBox();
  expect(removeBox).not.toBeNull();
  expect(removeBox!.width).toBeGreaterThanOrEqual(36);
  expect(removeBox!.height).toBeGreaterThanOrEqual(36);

  // A2: mobile Cover tab shows stream error alert
  if (process.env.KEO_BATCH1_OFFSET_TEST === '1') {
    await mpage.getByRole('link', { name: 'Search' }).first().click();
    await mpage.locator('#player-search-input').fill('Broken Stream');
    await expect(mpage.getByRole('heading', { name: 'Tracks' })).toBeVisible();
    await mpage.locator('main button').filter({ hasText: 'Broken Stream' }).first().click();
    await mpage.getByTestId('player-mini-bar').getByRole('button').first().click();
    await expect(mnp.getByRole('alert')).toContainText('Unable to play this audio stream.', { timeout: 5000 });
  }
  await mctx.close();
});

test('batch 2 lyrics & now playing polish (desktop 1280x800 + mobile 390x844)', async ({ browser }) => {
  test.setTimeout(60000);
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 } });
  const page = await ctx.newPage();

  await page.goto(`${PLAYER_URL}/player`);
  await page.evaluate(() => localStorage.clear());
  await page.reload();
  await page.locator('#player-username').fill(LISTENER_USER);
  await page.locator('#player-password').fill(LISTENER_PASS);
  await page.getByRole('button', { name: 'Sign in' }).click();
  await expect(page.getByText('Welcome back')).toBeVisible();

  await page.locator('main button').filter({ hasText: 'giá như' }).first().click();
  await page.getByRole('link', { name: 'Now Playing', exact: true }).click();
  const lyrics = page.getByTestId('lyrics-container');
  await expect(lyrics).toBeVisible();
  const lines = lyrics.locator('button[data-time]');
  await expect(lines.nth(10)).toBeVisible();

  // Seek to line 8 so we have past and upcoming neighbors
  await lines.nth(8).click();
  await page.waitForTimeout(800);

  // B2: asymmetric opacity (upcoming > past), blur only at dist >= 2, no rigid ring box on active line
  const styleCheck = await lines.evaluateAll((els) => {
    const activeIdx = els.findIndex((el) => el.getAttribute('data-active') === 'true');
    const getInfo = (idx: number) => {
      const el = els[idx] as HTMLElement;
      const cs = getComputedStyle(el);
      return {
        opacity: Number(cs.opacity),
        filter: cs.filter,
        boxShadow: cs.boxShadow,
        backgroundImage: cs.backgroundImage,
        backgroundColor: cs.backgroundColor,
        textShadow: cs.textShadow,
      };
    };
    return {
      activeIdx,
      active: activeIdx >= 0 ? getInfo(activeIdx) : null,
      past1: activeIdx >= 1 ? getInfo(activeIdx - 1) : null,
      next1: activeIdx >= 0 && activeIdx + 1 < els.length ? getInfo(activeIdx + 1) : null,
      next2: activeIdx >= 0 && activeIdx + 2 < els.length ? getInfo(activeIdx + 2) : null,
    };
  });
  expect(styleCheck.activeIdx).toBeGreaterThanOrEqual(2);
  expect(styleCheck.next1!.opacity).toBeGreaterThan(styleCheck.past1!.opacity);
  expect(styleCheck.next1!.filter === 'none' || styleCheck.next1!.filter.includes('blur(0px)')).toBe(true);
  expect(styleCheck.next2!.filter).toContain('blur(');
  expect(styleCheck.active!.backgroundImage).toBe('none');
  expect(styleCheck.active!.backgroundColor).toBe('rgba(0, 0, 0, 0)');
  expect(styleCheck.active!.textShadow).not.toBe('none');
  await saveShot(page, 'batch2-desktop-synced.png');

  // B3: browsing lifts opacity to ~0.85 and removes blur; Sync to active restores curve
  await page.waitForTimeout(350);
  await lyrics.evaluate((el) => {
    el.scrollTop = 0;
    el.dispatchEvent(new Event('scroll'));
  });
  await expect(lyrics).toHaveAttribute('data-browsing', 'true');
  const browsingInfo = await lines.evaluateAll((els) => {
    const activeIdx = els.findIndex((el) => el.getAttribute('data-active') === 'true');
    const far = els[Math.min(els.length - 1, activeIdx + 3)] as HTMLElement;
    return { opacity: Number(far.style.opacity), filter: far.style.filter };
  });
  expect(browsingInfo.opacity).toBeCloseTo(0.85, 2);
  expect(browsingInfo.filter).toBe('none');
  await page.getByTestId('lyrics-sync-btn').click();
  await page.waitForTimeout(700);
  await expect(lyrics).toHaveAttribute('data-browsing', 'false');

  // C2: Sync offset popover shifts active line earlier and persists in localStorage
  const offsetBtn = page.getByTestId('lyrics-offset-btn');
  await expect(offsetBtn).toBeVisible();
  await offsetBtn.click();
  const popover = page.getByTestId('lyrics-offset-popover');
  await expect(popover).toBeVisible();
  const activeBefore = await lines.evaluateAll((els) => els.findIndex((el) => el.getAttribute('data-active') === 'true'));
  // Click +250 enough times to cross next line boundary (~2.5s)
  for (let i = 0; i < 12; i += 1) {
    await popover.getByRole('button', { name: '+250' }).click();
  }
  await page.waitForTimeout(200);
  const activeAfter = await lines.evaluateAll((els) => els.findIndex((el) => el.getAttribute('data-active') === 'true'));
  expect(activeAfter).toBeGreaterThan(activeBefore);
  const storedOffsets = await page.evaluate(() => JSON.parse(localStorage.getItem('keo_player_lyrics_offsets_v1') || '{}'));
  expect(Object.values(storedOffsets).some((v) => v === 3000)).toBe(true);
  await popover.getByRole('button', { name: 'Reset' }).click();
  await expect(page.getByTestId('lyrics-offset-value')).toHaveText('0ms');
  await page.keyboard.press('Escape');

  // Queue <-> Lyrics sanity check
  const np = page.getByTestId('now-playing-view');
  await np.getByRole('button', { name: /Queue \(/ }).click();
  await np.getByRole('button', { name: 'Lyrics', exact: true }).click();
  await page.waitForTimeout(250);
  expect(await lyrics.evaluate((el) => el.scrollTop)).toBeGreaterThan(0);

  // B4: instrumental break >8s gap shows 3-dot indicator
  if (process.env.KEO_BATCH2_TEST === '1') {
    await lines.nth(4).click(); // 10.5s line; next line is at 23.0s (12.5s gap)
    await page.waitForTimeout(4400);
    await expect(page.getByTestId('lyrics-instrumental-gap')).toBeVisible({ timeout: 3000 });
    await saveShot(page, 'batch2-desktop-instrumental-gap.png');

    // B5: plain lyrics passive scroll advances with playback
    await page.getByRole('link', { name: 'Search', exact: true }).click();
    await page.locator('#player-search-input').fill('Plain Track');
    await expect(page.getByRole('heading', { name: 'Tracks' })).toBeVisible();
    await page.locator('main button').filter({ hasText: 'Plain Track' }).first().click();
    await page.getByRole('link', { name: 'Now Playing', exact: true }).click();
    await expect(lyrics).toBeVisible();
    await page.waitForTimeout(7500);
    const plainScrollTop = await lyrics.evaluate((el) => el.scrollTop);
    expect(plainScrollTop).toBeGreaterThan(0);
    await saveShot(page, 'batch2-desktop-plain.png');
  }
  await ctx.close();

  // Reduced-motion check + mobile 390x844 screenshots
  const rctx = await browser.newContext({
    viewport: { width: 390, height: 844 },
    reducedMotion: 'reduce',
  });
  const rpage = await rctx.newPage();
  await rpage.goto(`${PLAYER_URL}/player`);
  await rpage.locator('#player-username').fill(LISTENER_USER);
  await rpage.locator('#player-password').fill(LISTENER_PASS);
  await rpage.getByRole('button', { name: 'Sign in' }).click();
  await expect(rpage.getByText('Welcome back')).toBeVisible();

  await rpage.locator('main button').filter({ hasText: 'giá như' }).first().click();
  await rpage.getByTestId('player-mini-bar').getByRole('button').first().click();
  await rpage.getByTestId('now-playing-view').getByRole('button', { name: 'Lyrics', exact: true }).click();
  const mlyrics = rpage.getByTestId('lyrics-container');
  await expect(mlyrics).toBeVisible();
  const mlines = mlyrics.locator('button[data-time]');
  await mlines.nth(4).click();
  await rpage.waitForTimeout(200);
  const reducedFilter = await mlines.nth(7).evaluate((el) => (el as HTMLElement).style.filter);
  expect(reducedFilter).toBe('none');
  await saveShot(rpage, 'batch2-mobile-synced.png');

  if (process.env.KEO_BATCH2_TEST === '1') {
    await rpage.getByRole('link', { name: 'Search' }).first().click();
    await rpage.locator('#player-search-input').fill('Plain Track');
    await expect(rpage.getByRole('heading', { name: 'Tracks' })).toBeVisible();
    await rpage.locator('main button').filter({ hasText: 'Plain Track' }).first().click();
    await rpage.getByTestId('player-mini-bar').getByRole('button').first().click();
    await rpage.getByTestId('now-playing-view').getByRole('button', { name: 'Lyrics', exact: true }).click();
    await rpage.waitForTimeout(6000);
    // Under prefers-reduced-motion: reduce, plain passive scroll stays at 0
    expect(await mlyrics.evaluate((el) => el.scrollTop)).toBe(0);
    await saveShot(rpage, 'batch2-mobile-plain.png');
  }
  await rctx.close();
});

test('batch 3 layout consistency, queue slideover, track menu, multi-disc, shuffle, shortcuts, and mini-bar', async ({ browser }) => {
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 } });
  const page = await ctx.newPage();
  const errors: string[] = [];
  page.on('pageerror', (err) => errors.push(`pageerror: ${err.message}`));

  await page.goto(`${PLAYER_URL}/player`);
  await page.evaluate(() => localStorage.clear());
  await page.reload();
  await page.locator('#player-username').fill(LISTENER_USER);
  await page.locator('#player-password').fill(LISTENER_PASS);
  await page.getByRole('button', { name: 'Sign in' }).click();
  await expect(page.getByText('Welcome back')).toBeVisible();

  // Start playback on first track from Recently added
  await page.getByRole('button', { name: 'Play', exact: true }).click();
  await expect(page.getByTestId('player-bottom-bar')).toBeVisible();

  // C1: Desktop bottom bar Queue button opens slideover from Home & Search without leaving
  const queueBtn = page.getByTestId('bottom-bar-queue-btn');
  await expect(queueBtn).toBeVisible();
  await queueBtn.click();
  const slideover = page.getByRole('dialog', { name: 'Queue' });
  await expect(slideover).toBeVisible();
  await expect(slideover.getByTestId('queue-now-playing-header')).toBeVisible();
  const initialQueueCount = await slideover.getByTestId('queue-item').count();
  const initialUpNextItems = slideover.locator('[data-testid="queue-item"][data-section="up-next"]');
  const initialUpNextTitles = await initialUpNextItems.locator('p.font-track').allTextContents();
  expect(initialUpNextTitles.length).toBeGreaterThanOrEqual(3);
  await expect(slideover.getByTestId('queue-up-next-count')).toContainText(
    `Up next · ${initialUpNextTitles.length}`,
  );
  expect(await slideover.locator('[data-testid="queue-item"][data-section="now-playing"]').count()).toBe(1);
  await page.waitForTimeout(350);
  await saveShot(page, 'batch3-desktop-queue-slideover.png');
  await page.keyboard.press('Escape');
  await expect(slideover).toBeHidden();

  // A10+C3: Track menu Play next on currently playing track is a no-op
  const allRows = page.locator('main .group').filter({ has: page.getByRole('button', { name: 'Track actions' }) });
  const firstRow = allRows.first();
  await firstRow.hover();
  const actionBtn = firstRow.getByRole('button', { name: 'Track actions' });
  await actionBtn.click();
  const menu = page.getByRole('menu');
  await expect(menu.getByRole('menuitem', { name: 'Play next' })).toBeVisible();
  await expect(menu.getByRole('menuitem', { name: 'Add to queue' })).toBeVisible();
  await expect(menu.getByRole('menuitem', { name: 'Go to album' })).toBeVisible();
  await expect(menu.getByRole('menuitem', { name: 'Go to artist' })).toBeVisible();
  await page.waitForTimeout(250);
  await saveShot(page, 'batch3-desktop-track-menu.png');
  await menu.getByRole('menuitem', { name: 'Play next' }).click();

  await queueBtn.click();
  await expect(slideover).toBeVisible();
  expect(await slideover.getByTestId('queue-item').count()).toBe(initialQueueCount);
  await page.keyboard.press('Escape');

  // Play next on a track ALREADY in Up next moves it to the front of Up next without duplicating
  const targetTitle = initialUpNextTitles[2];
  const targetRow = allRows.filter({ hasText: targetTitle }).first();
  await targetRow.hover();
  await targetRow.getByRole('button', { name: 'Track actions' }).click();
  await page.getByRole('menu').getByRole('menuitem', { name: 'Play next' }).click();

  await queueBtn.click();
  await expect(slideover).toBeVisible();
  expect(await slideover.getByTestId('queue-item').count()).toBe(initialQueueCount);
  const movedUpNextTitles = await initialUpNextItems.locator('p.font-track').allTextContents();
  expect(movedUpNextTitles.length).toBe(initialUpNextTitles.length);
  expect(movedUpNextTitles[0]).toBe(targetTitle);
  await page.keyboard.press('Escape');

  // Add to queue still allows duplicates and increments count
  await firstRow.hover();
  await actionBtn.click();
  await page.getByRole('menu').getByRole('menuitem', { name: 'Add to queue' }).click();
  await queueBtn.click();
  expect(await slideover.getByTestId('queue-item').count()).toBe(initialQueueCount + 1);
  await expect(slideover.getByTestId('queue-up-next-count')).toContainText(
    `Up next · ${initialUpNextTitles.length + 1}`,
  );
  await page.keyboard.press('Escape');

  // C5: Wheel volume & keyboard shortcuts (ArrowUp/ArrowDown, s, r)
  const volSlider = page.getByRole('slider', { name: 'Volume (Player bar)' });
  const volStart = Number(await volSlider.getAttribute('aria-valuenow'));
  await page.getByTestId('bottom-bar-volume').dispatchEvent('wheel', { deltaY: -100 });
  await page.waitForTimeout(100);
  expect(Number(await volSlider.getAttribute('aria-valuenow'))).toBe(Math.min(100, volStart + 5));
  await page.keyboard.press('ArrowDown');
  await page.waitForTimeout(100);
  expect(Number(await volSlider.getAttribute('aria-valuenow'))).toBe(volStart);

  const shuffleBtn = page.getByTestId('player-bottom-bar').getByRole('button', { name: 'Toggle shuffle' });
  const repeatBtn = page.getByTestId('player-bottom-bar').getByRole('button', { name: /Repeat:/ });
  const repeatBefore = await repeatBtn.getAttribute('aria-label');
  await page.keyboard.press('s');
  await page.keyboard.press('r');
  await page.waitForTimeout(100);
  expect(await shuffleBtn.evaluate((el) => el.className)).toContain('text-primary');
  expect(await repeatBtn.getAttribute('aria-label')).not.toBe(repeatBefore);

  // Guard: shortcuts must NOT fire when typing in Search input
  await page.getByRole('link', { name: 'Search', exact: true }).click();
  const sInput = page.locator('#player-search-input');
  await expect(sInput).toBeFocused();
  const repeatWhileTyping = await repeatBtn.getAttribute('aria-label');
  await sInput.type('sr');
  expect(await repeatBtn.getAttribute('aria-label')).toBe(repeatWhileTyping);

  // Appearance switcher toggles .dark and persists vueuse-color-scheme
  await page.locator('aside').getByRole('button').last().click();
  await page.getByRole('menuitem', { name: 'Appearance' }).hover();
  await page.getByRole('menuitemcheckbox', { name: 'Dark' }).click();
  await expect(page.locator('html')).toHaveClass(/dark/);
  expect(await page.evaluate(() => localStorage.getItem('vueuse-color-scheme'))).toBe('dark');
  await page.locator('aside').getByRole('button').last().click();
  await page.getByRole('menuitem', { name: 'Appearance' }).hover();
  await page.getByRole('menuitemcheckbox', { name: 'Light' }).click();
  await expect(page.locator('html')).not.toHaveClass(/dark/);

  // C4: Sort Albums hits ?sort=artist|year and reorders cards
  const sortRequests: string[] = [];
  page.on('request', (req) => {
    if (req.url().includes('/api/player/albums?sort=')) sortRequests.push(req.url());
  });
  await page.getByRole('link', { name: 'Albums', exact: true }).click();
  await expect(page.getByTestId('player-album-card').first()).toBeVisible();
  await page.locator('#player-albums-sort').click();
  await page.getByRole('option', { name: 'Artist' }).click();
  await page.waitForTimeout(250);
  expect(sortRequests.some((u) => u.includes('sort=artist'))).toBe(true);

  // A8: Multi-disc album shows Disc 1 / Disc 2 headers & Shuffle button
  if (process.env.KEO_BATCH3_TEST === '1') {
    await page.getByTestId('player-album-card').filter({ hasText: 'Double Album' }).click();
    await expect(page.getByTestId('disc-header')).toHaveCount(2);
    await expect(page.getByTestId('disc-header').nth(0)).toHaveText(/Disc 1/i);
    await expect(page.getByTestId('disc-header').nth(1)).toHaveText(/Disc 2/i);
    await expect(page.getByRole('button', { name: 'Shuffle', exact: true })).toBeVisible();
    await page.getByRole('button', { name: 'Shuffle', exact: true }).click();
    await page.waitForTimeout(200);
    expect(await shuffleBtn.evaluate((el) => el.className)).toContain('text-primary');

    // A9: Playlist with duplicate track highlights ONLY the clicked index
    await page.getByRole('link', { name: 'Dup Playlist' }).click();
    const plRows = page.getByTestId('playlist-track-row');
    await expect(plRows).toHaveCount(3);
    await plRows.nth(2).locator('button').first().click();
    await page.waitForTimeout(200);
    const activeFlags = await plRows.evaluateAll((els) => els.map((el) => el.getAttribute('data-active')));
    expect(activeFlags).toEqual(['false', 'false', 'true']);
  }

  expect(errors).toEqual([]);
  await ctx.close();

  // Mobile 390x844: Artists via account menu, always-visible ⋯ menu >=36px, mini-bar 2px hairline progress
  const mctx = await browser.newContext({ viewport: { width: 390, height: 844 } });
  const mpage = await mctx.newPage();
  await mpage.goto(`${PLAYER_URL}/player`);
  await mpage.locator('#player-username').fill(LISTENER_USER);
  await mpage.locator('#player-password').fill(LISTENER_PASS);
  await mpage.getByRole('button', { name: 'Sign in' }).click();
  await expect(mpage.getByText('Welcome back')).toBeVisible();

  const mActionBtn = mpage.getByRole('button', { name: 'Track actions' }).first();
  await expect(mActionBtn).toBeVisible();
  const mActionBox = await mActionBtn.boundingBox();
  expect(mActionBox).not.toBeNull();
  expect(mActionBox!.width).toBeGreaterThanOrEqual(36);
  expect(mActionBox!.height).toBeGreaterThanOrEqual(36);

  await mpage.getByRole('button', { name: 'Play', exact: true }).click();
  const miniBar = mpage.getByTestId('player-mini-bar');
  await expect(miniBar).toBeVisible();
  const hairline = mpage.getByTestId('mini-bar-progress');
  await expect(hairline).toBeVisible();
  const w0 = await hairline.evaluate((el) => parseFloat((el as HTMLElement).style.width || '0'));
  await mpage.waitForTimeout(1600);
  const w1 = await hairline.evaluate((el) => parseFloat((el as HTMLElement).style.width || '0'));
  expect(w1).toBeGreaterThan(w0);
  await saveShot(mpage, 'batch3-mobile-minibar.png');

  await mpage.getByRole('button', { name: 'Listener menu' }).click();
  await mpage.getByRole('menuitem', { name: 'Artists' }).click();
  await expect(mpage.getByRole('heading', { name: 'Artists', exact: true })).toBeVisible();
  await mctx.close();
});

test('batch 4 live audit fixes and polish (desktop 1280x800 + mobile 390x844)', async ({ browser }) => {
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 } });
  const page = await ctx.newPage();
  const errors: string[] = [];
  page.on('pageerror', (err) => errors.push(`pageerror: ${err.message}`));

  await page.goto(`${PLAYER_URL}/player`);
  await page.evaluate(() => localStorage.clear());
  await page.reload();
  await page.locator('#player-username').fill(LISTENER_USER);
  await page.locator('#player-password').fill(LISTENER_PASS);
  await page.getByRole('button', { name: 'Sign in' }).click();
  await expect(page.getByText('Welcome back')).toBeVisible();

  // Switch to Dark mode for audit screenshots
  await page.locator('aside').getByRole('button').last().click();
  await page.getByRole('menuitem', { name: 'Appearance' }).hover();
  await page.getByRole('menuitemcheckbox', { name: 'Dark' }).click();
  await expect(page.locator('html')).toHaveClass(/dark/);

  // Start playback on Home
  await page.getByRole('button', { name: 'Play', exact: true }).click();
  const bottomBar = page.getByTestId('player-bottom-bar');
  await expect(bottomBar).toBeVisible();

  // 4.4: document.title tracks active song & playing/paused state
  await expect.poll(() => page.title()).toMatch(/^▶ .+ — .+ · Kéo$/);
  await bottomBar.getByRole('button', { name: 'Pause' }).click();
  await expect.poll(() => page.title()).toMatch(/^⏸ .+ — .+ · Kéo$/);

  // 4.4: ALL desktop bottom bar buttons >= 36x36px
  const barButtons = [
    bottomBar.getByRole('button', { name: 'Toggle shuffle' }),
    bottomBar.getByRole('button', { name: 'Previous' }),
    bottomBar.getByRole('button', { name: 'Play', exact: true }),
    bottomBar.getByRole('button', { name: 'Next' }),
    bottomBar.getByRole('button', { name: /Repeat:/ }),
    bottomBar.getByTestId('bottom-bar-queue-btn'),
    bottomBar.getByRole('link', { name: 'Open Now Playing and lyrics' }),
    bottomBar.getByRole('button', { name: 'Fullscreen player' }),
    bottomBar.getByRole('button', { name: 'Toggle mute' }),
  ];
  for (const btn of barButtons) {
    const box = await btn.boundingBox();
    expect(box).not.toBeNull();
    expect(box!.width).toBeGreaterThanOrEqual(36);
    expect(box!.height).toBeGreaterThanOrEqual(36);
  }

  // 4.1: Fullscreen is truly position:fixed covering 1280x800, no bottom bar on top
  await bottomBar.getByRole('button', { name: 'Fullscreen player' }).click();
  const fs = page.getByTestId('now-playing-fullscreen');
  await expect(fs).toBeVisible();
  const fsMetrics = await fs.evaluate((el) => {
    const cs = getComputedStyle(el);
    const r = el.getBoundingClientRect();
    return { position: cs.position, top: Math.round(r.top), left: Math.round(r.left), width: Math.round(r.width), height: Math.round(r.height) };
  });
  expect(fsMetrics).toEqual({ position: 'fixed', top: 0, left: 0, width: 1280, height: 800 });
  const topHitIsFullscreen = await page.evaluate(() => {
    const el = document.elementFromPoint(640, 20);
    return Boolean(el && el.closest('[data-testid="now-playing-fullscreen"]'));
  });
  expect(topHitIsFullscreen).toBe(true);
  await page.waitForTimeout(200);
  await saveShot(page, 'batch4-fullscreen-desktop.png');
  await page.keyboard.press('Escape');
  await expect(fs).toBeHidden();

  // 4.1 & 4.2: Now Playing hides duplicate desktop bottom bar; Queue tab renders cleanly
  await page.getByRole('link', { name: 'Now Playing', exact: true }).click();
  const np = page.getByTestId('now-playing-view');
  await expect(np).toBeVisible();
  await expect(page.getByTestId('player-bottom-bar')).toBeHidden();
  await np.getByRole('button', { name: /Queue \(/ }).click();
  await expect(np.getByTestId('player-queue-list')).toBeVisible();
  await page.waitForTimeout(200);
  await saveShot(page, 'batch4-now-playing-queue.png');

  // Also test Fullscreen launched FROM /player/now-playing
  await np.getByRole('button', { name: 'Enter fullscreen' }).click();
  await expect(fs).toBeVisible();
  expect(await fs.evaluate((el) => getComputedStyle(el).position)).toBe('fixed');
  await page.keyboard.press('Escape');
  await expect(fs).toBeHidden();

  // 4.3: Artists grid has uniform circular shape & filters Deezer empty-MD5 placeholder
  await page.getByRole('link', { name: 'Artists', exact: true }).click();
  const avatars = page.getByTestId('player-artist-avatar');
  await expect(avatars.first()).toBeVisible();
  const avatarInfo = await avatars.evaluateAll((els) =>
    els.map((el) => {
      const r = el.getBoundingClientRect();
      const cs = getComputedStyle(el);
      return { radius: cs.borderRadius, width: Math.round(r.width), height: Math.round(r.height) };
    }),
  );
  expect(avatarInfo.length).toBeGreaterThanOrEqual(1);
  for (const info of avatarInfo) {
    expect(info.radius).toBe(avatarInfo[0].radius);
    expect(parseFloat(info.radius)).toBeGreaterThanOrEqual(info.width / 2);
  }
  const placeholderImgs = await page.evaluate(() =>
    Array.from(document.querySelectorAll('img')).filter((img) =>
      img.src.includes('d41d8cd98f00b204e9800998ecf8427e'),
    ).length,
  );
  expect(placeholderImgs).toBe(0);
  await saveShot(page, 'batch4-artists-dark.png');

  // 4.4: Keyboard shortcuts modal via ? key (and Space ignored while open)
  await page.keyboard.press('?');
  const scModal = page.getByTestId('shortcuts-modal');
  await expect(scModal).toBeVisible();
  for (const label of ['Play / Pause', 'Seek backward / forward 5s', 'Volume up / down 5%', 'Toggle shuffle', 'Cycle repeat mode', 'Mute / Unmute', 'Open Now Playing', 'Toggle fullscreen']) {
    await expect(scModal.getByText(label)).toBeVisible();
  }
  const titleWhileOpen = await page.title();
  await page.keyboard.press('Space');
  await page.waitForTimeout(150);
  expect(await page.title()).toBe(titleWhileOpen);
  await page.keyboard.press('Escape');
  await expect(scModal).toBeHidden();

  // Also open via Listener menu
  await page.locator('aside').getByRole('button').last().click();
  await page.getByRole('menuitem', { name: 'Keyboard shortcuts' }).click();
  await expect(scModal).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(scModal).toBeHidden();

  // Existing shortcuts still work (f opens fullscreen, Esc closes; m toggles mute)
  await page.keyboard.press('f');
  await expect(fs).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(fs).toBeHidden();

  await page.getByRole('link', { name: 'Home', exact: true }).click();
  await expect(bottomBar).toBeVisible();
  await page.keyboard.press('Space');
  await expect.poll(() => page.title()).toMatch(/^▶ .+ — .+ · Kéo$/);
  await page.keyboard.press('Space');
  await expect.poll(() => page.title()).toMatch(/^⏸ .+ — .+ · Kéo$/);
  await page.keyboard.press('s');
  expect(await bottomBar.getByRole('button', { name: 'Toggle shuffle' }).evaluate((el) => el.className)).toContain('text-primary');
  await page.keyboard.press('r');
  expect(await bottomBar.getByRole('button', { name: /Repeat:/ }).getAttribute('aria-label')).toBe('Repeat: all');

  expect(errors).toEqual([]);
  await ctx.close();

  // Mobile 390x844 fullscreen check
  const mctx = await browser.newContext({ viewport: { width: 390, height: 844 } });
  const mpage = await mctx.newPage();
  await mpage.goto(`${PLAYER_URL}/player`);
  await mpage.locator('#player-username').fill(LISTENER_USER);
  await mpage.locator('#player-password').fill(LISTENER_PASS);
  await mpage.getByRole('button', { name: 'Sign in' }).click();
  await expect(mpage.getByText('Welcome back')).toBeVisible();
  await mpage.getByRole('button', { name: 'Play', exact: true }).click();
  await mpage.getByTestId('player-mini-bar').getByRole('button').first().click();
  await mpage.getByTestId('now-playing-view').getByRole('button', { name: 'Enter fullscreen' }).click();
  const mfs = mpage.getByTestId('now-playing-fullscreen');
  await expect(mfs).toBeVisible();
  const mfsMetrics = await mfs.evaluate((el) => {
    const cs = getComputedStyle(el);
    const r = el.getBoundingClientRect();
    return { position: cs.position, top: Math.round(r.top), left: Math.round(r.left), width: Math.round(r.width), height: Math.round(r.height) };
  });
  expect(mfsMetrics).toEqual({ position: 'fixed', top: 0, left: 0, width: 390, height: 844 });
  await mpage.waitForTimeout(200);
  await saveShot(mpage, 'batch4-fullscreen-mobile.png');
  await mfs.getByRole('button', { name: 'Exit fullscreen' }).first().click();
  await expect(mfs).toBeHidden();
  await mctx.close();
});

test('batch 5 instant search, search tabs, album quick-play, and right-click context menu (desktop 1280x800 + mobile 390x844)', async ({ browser }) => {
  test.setTimeout(60000);
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 } });
  const page = await ctx.newPage();
  const errors: string[] = [];
  page.on('pageerror', (err) => errors.push(`pageerror: ${err.message}`));

  await page.goto(`${PLAYER_URL}/player`);
  await page.evaluate(() => localStorage.clear());
  await page.reload();
  await page.locator('#player-username').fill(LISTENER_USER);
  await page.locator('#player-password').fill(LISTENER_PASS);
  await page.getByRole('button', { name: 'Sign in' }).click();
  await expect(page.getByText('Welcome back')).toBeVisible();

  // Switch to Dark mode
  await page.locator('aside').getByRole('button').last().click();
  await page.getByRole('menuitem', { name: 'Appearance' }).hover();
  await page.getByRole('menuitemcheckbox', { name: 'Dark' }).click();
  await expect(page.locator('html')).toHaveClass(/dark/);

  // Navigate to Albums so we prove Ctrl+K does NOT leave the current route
  await page.getByRole('link', { name: 'Albums', exact: true }).click();
  await expect(page.getByRole('heading', { name: 'Albums', exact: true })).toBeVisible();
  const urlOnAlbums = page.url();

  // 5.1: Ctrl+K opens global Player Command Palette, Artists & Albums appear before Tracks
  await page.keyboard.press('Control+k');
  const cmdBody = page.getByTestId('player-search-modal');
  await expect(cmdBody).toBeVisible();
  const cmdInput = page.locator('#player-command-search-input');
  await expect(cmdInput).toBeFocused();
  await cmdInput.fill('SOOBIN');

  const cmdArtists = cmdBody.getByTestId('cmd-section-artists');
  const cmdAlbums = cmdBody.getByTestId('cmd-section-albums');
  const cmdTracks = cmdBody.getByTestId('cmd-section-tracks');
  await expect(cmdArtists).toBeVisible();
  await expect(cmdAlbums).toBeVisible();
  await expect(cmdTracks).toBeVisible();
  const cmdArtistsBox = await cmdArtists.boundingBox();
  const cmdAlbumsBox = await cmdAlbums.boundingBox();
  const cmdTracksBox = await cmdTracks.boundingBox();
  expect(cmdArtistsBox!.y).toBeLessThan(cmdAlbumsBox!.y);
  expect(cmdAlbumsBox!.y).toBeLessThan(cmdTracksBox!.y);
  await saveShot(page, 'batch5-ctrl-k-dark.png');

  // ArrowDown across Artist (idx 0) -> Album (idx 1) -> Track (idx 2), Enter plays WITHOUT leaving /player/albums
  await page.keyboard.press('ArrowDown');
  await page.keyboard.press('ArrowDown');
  await page.keyboard.press('Enter');
  await expect(cmdBody).toBeHidden();
  expect(page.url()).toBe(urlOnAlbums);
  await expect(page.getByTestId('player-bottom-bar')).toBeVisible();
  await expect.poll(() => page.title()).toMatch(/giá như — SOOBIN · Kéo$/);

  // Open via sidebar trigger button, Esc closes without changing route
  await page.getByTestId('player-search-trigger').click();
  await expect(cmdBody).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(cmdBody).toBeHidden();
  expect(page.url()).toBe(urlOnAlbums);

  // 5.2: /player/search tabs (All / Artists / Albums / Tracks) & top-5 cap on All tab
  await page.getByRole('link', { name: 'Search', exact: true }).click();
  const searchInput = page.locator('#player-search-input');
  await expect(searchInput).toBeFocused();
  await searchInput.fill('Test');

  const tabs = page.getByTestId('search-tabs');
  await expect(tabs).toBeVisible();
  const sArtists = page.getByTestId('search-section-artists');
  const sAlbums = page.getByTestId('search-section-albums');
  const sTracks = page.getByTestId('search-section-tracks');
  await expect(sArtists).toBeVisible();
  await expect(sAlbums).toBeVisible();
  await expect(sTracks).toBeVisible();
  const sArtBox = await sArtists.boundingBox();
  const sAlbBox = await sAlbums.boundingBox();
  const sTrkBox = await sTracks.boundingBox();
  expect(sArtBox!.y).toBeLessThan(sAlbBox!.y);
  expect(sAlbBox!.y).toBeLessThan(sTrkBox!.y);

  // All tab caps Tracks at 5 and shows "View all N tracks" when seeded > 5
  const trackRowsOnAll = sTracks.locator('.group');
  expect(await trackRowsOnAll.count()).toBe(5);
  await saveShot(page, 'batch5-search-tabs-dark.png');

  // Toggle Light mode screenshot for Search tabs
  await page.locator('aside').getByRole('button').last().click();
  await page.getByRole('menuitem', { name: 'Appearance' }).hover();
  await page.getByRole('menuitemcheckbox', { name: 'Light' }).click();
  await expect(page.locator('html')).not.toHaveClass(/dark/);
  await page.waitForTimeout(150);
  await saveShot(page, 'batch5-search-tabs-light.png');

  // Back to Dark mode
  await page.locator('aside').getByRole('button').last().click();
  await page.getByRole('menuitem', { name: 'Appearance' }).hover();
  await page.getByRole('menuitemcheckbox', { name: 'Dark' }).click();
  await expect(page.locator('html')).toHaveClass(/dark/);

  if (process.env.KEO_BATCH5_TEST === '1') {
    await sTracks.getByRole('button', { name: /View all \d+ tracks/ }).click();
    await expect(sArtists).toBeHidden();
    await expect(sAlbums).toBeHidden();
    expect(await sTracks.locator('.group').count()).toBeGreaterThan(5);
  }
  await tabs.getByRole('button', { name: /Artists \(/ }).click();
  await expect(sArtists).toBeVisible();
  await expect(sAlbums).toBeHidden();
  await expect(sTracks).toBeHidden();
  await tabs.getByRole('button', { name: /Albums \(/ }).click();
  await expect(sAlbums).toBeVisible();
  await expect(sArtists).toBeHidden();
  await expect(sTracks).toBeHidden();

  // 5.3: Album card hover quick-play & ⋯ Play next (max 2 buttons)
  await page.getByRole('link', { name: 'Albums', exact: true }).click();
  const doubleCard = page.getByTestId('player-album-card').filter({ hasText: 'Double Album' });
  await expect(doubleCard).toBeVisible();
  await doubleCard.hover();
  const playAlbBtn = doubleCard.getByTestId('album-card-play');
  const menuAlbBtn = doubleCard.getByTestId('album-card-menu');
  await expect(playAlbBtn).toBeVisible();
  await expect(menuAlbBtn).toBeVisible();
  await page.waitForTimeout(220);
  await saveShot(page, 'batch5-hover-quickplay.png');
  await playAlbBtn.click();
  // Must stay on /player/albums and start Double Album track
  expect(page.url()).toBe(urlOnAlbums);
  await expect.poll(() => page.title()).toMatch(/Test Track (Two|Three) — Test Artist · Kéo$/);

  const soobinCard = page.getByTestId('player-album-card').filter({ hasText: 'BẬT NÓ LÊN' });
  await soobinCard.hover();
  await soobinCard.getByTestId('album-card-menu').click();
  await page.getByRole('menu').getByRole('menuitem', { name: 'Play next' }).click();
  await page.getByTestId('bottom-bar-queue-btn').click();
  const qSlide = page.getByRole('dialog', { name: 'Queue' });
  await expect(qSlide).toBeVisible();
  const firstUpNext = (await qSlide.locator('[data-testid="queue-item"][data-section="up-next"] p.font-track').first().textContent() || '').trim();
  expect(firstUpNext).toBe('giá như');
  await page.keyboard.press('Escape');
  await expect(qSlide).toBeHidden();

  // 5.4: Right-click anywhere on track row opens context menu with all items
  await page.getByRole('link', { name: 'Home', exact: true }).click();
  const firstTrackRow = page.locator('main .group').filter({ has: page.getByRole('button', { name: 'Track actions' }) }).first();
  await expect(firstTrackRow).toBeVisible();
  await firstTrackRow.click({ button: 'right' });
  const ctxMenu = page.getByRole('menu');
  await expect(ctxMenu.getByRole('menuitem', { name: 'Play next' })).toBeVisible();
  await expect(ctxMenu.getByRole('menuitem', { name: 'Add to queue' })).toBeVisible();
  await expect(ctxMenu.getByRole('menuitem', { name: 'Go to album' })).toBeVisible();
  await expect(ctxMenu.getByRole('menuitem', { name: 'Go to artist' })).toBeVisible();
  await expect(ctxMenu.getByRole('menuitem', { name: 'Add to playlist' })).toBeVisible();
  await expect(ctxMenu.getByRole('menuitem', { name: /Favorite|Remove from favorites/ })).toBeVisible();
  await saveShot(page, 'batch5-context-menu.png');
  await page.keyboard.press('Escape');
  await expect(ctxMenu).toBeHidden();

  // Shortcuts regression: ? modal lists Quick search & closes on Esc
  await page.keyboard.press('?');
  const scModal = page.getByTestId('shortcuts-modal');
  await expect(scModal).toBeVisible();
  await expect(scModal.getByText('Quick search')).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(scModal).toBeHidden();

  expect(errors).toEqual([]);
  await ctx.close();

  // Mobile 390x844: hover buttons hidden, tapping album card opens album detail
  const mctx = await browser.newContext({ viewport: { width: 390, height: 844 } });
  const mpage = await mctx.newPage();
  await mpage.goto(`${PLAYER_URL}/player`);
  await mpage.locator('#player-username').fill(LISTENER_USER);
  await mpage.locator('#player-password').fill(LISTENER_PASS);
  await mpage.getByRole('button', { name: 'Sign in' }).click();
  await expect(mpage.getByText('Welcome back')).toBeVisible();
  await mpage.getByRole('link', { name: 'Albums', exact: true }).click();
  const mCard = mpage.getByTestId('player-album-card').filter({ hasText: 'Double Album' });
  await expect(mCard).toBeVisible();
  await expect(mCard.getByTestId('album-card-play')).toBeHidden();
  await mCard.click();
  await expect(mpage.getByRole('heading', { name: 'Double Album' })).toBeVisible();
  await mctx.close();
});

test('batch 6 tracks page, album/playlist detail, home discovery, and cosmetic fixes (desktop 1280x800 + mobile 390x844)', async ({ browser }) => {
  test.setTimeout(90000);
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 } });
  const page = await ctx.newPage();
  const errors: string[] = [];
  page.on('pageerror', (err) => errors.push(`pageerror: ${err.message}`));

  await page.goto(`${PLAYER_URL}/player`);
  await page.evaluate(() => localStorage.clear());
  await page.reload();
  await page.locator('#player-username').fill(LISTENER_USER);
  await page.locator('#player-password').fill(LISTENER_PASS);
  await page.getByRole('button', { name: 'Sign in' }).click();
  await expect(page.getByText('Welcome back')).toBeVisible();

  // Switch to Dark mode
  await page.locator('aside').getByRole('button').last().click();
  await page.getByRole('menuitem', { name: 'Appearance' }).hover();
  await page.getByRole('menuitemcheckbox', { name: 'Dark' }).click();
  await expect(page.locator('html')).toHaveClass(/dark/);

  // 6.4: Platform-aware shortcut hint (Linux/Windows -> Ctrl K)
  await expect(page.getByTestId('player-search-shortcut')).toHaveText('Ctrl K');

  // 6.4: Quick search modal has only ONE × button when query is non-empty
  await page.keyboard.press('Control+k');
  const cmdBody = page.getByTestId('player-search-modal');
  await expect(cmdBody).toBeVisible();
  await page.locator('#player-command-search-input').fill('SOOBIN');
  const cmdDialog = page.getByRole('dialog');
  await expect(cmdDialog.getByRole('button', { name: 'Close search' })).toHaveCount(1);
  await expect(cmdDialog.getByRole('button', { name: 'Clear search' })).toHaveCount(0);
  await page.keyboard.press('Escape');
  await expect(cmdBody).toBeHidden();

  // 6.3: Home Most played, Albums to spin stability across play/pause, refresh ↻, View all -> Tracks
  if (process.env.KEO_BATCH6_TEST === '1') {
    const mostPlayed = page.getByTestId('home-most-played');
    await expect(mostPlayed).toBeVisible();
    await expect(mostPlayed).toContainText(/plays?/);
    await mostPlayed.scrollIntoViewIfNeeded();
    await saveShot(page, 'batch6-home-most-played-dark.png');

    await page.locator('aside').getByRole('button').last().click();
    await page.getByRole('menuitem', { name: 'Appearance' }).hover();
    await page.getByRole('menuitemcheckbox', { name: 'Light' }).click();
    await expect(page.locator('html')).not.toHaveClass(/dark/);
    await page.waitForTimeout(150);
    await saveShot(page, 'batch6-home-most-played-light.png');

    await page.locator('aside').getByRole('button').last().click();
    await page.getByRole('menuitem', { name: 'Appearance' }).hover();
    await page.getByRole('menuitemcheckbox', { name: 'Dark' }).click();
    await expect(page.locator('html')).toHaveClass(/dark/);
  }

  const spinSection = page.getByTestId('home-albums-to-spin');
  await expect(spinSection).toBeVisible();
  const spinBefore = await spinSection.locator('[data-testid="player-album-card"] p.font-track').allTextContents();
  expect(spinBefore.length).toBeGreaterThan(1);

  // Play & pause must NOT reshuffle Albums to spin
  await page.getByRole('button', { name: 'Play', exact: true }).click();
  await expect(page.getByTestId('player-bottom-bar')).toBeVisible();
  await page.getByTestId('player-bottom-bar').getByRole('button', { name: 'Pause' }).click();
  await page.waitForTimeout(300);
  const spinAfterPause = await spinSection.locator('[data-testid="player-album-card"] p.font-track').allTextContents();
  expect(spinAfterPause).toEqual(spinBefore);

  // Clicking ↻ MUST change Albums to spin order
  await page.getByTestId('refresh-random-albums').click();
  await expect.poll(async () =>
    (await spinSection.locator('[data-testid="player-album-card"] p.font-track').allTextContents()).join('|'),
  ).not.toBe(spinBefore.join('|'));

  // Recently added View all -> /player/tracks
  await page.getByTestId('home-recently-added-view-all').click();
  await expect(page).toHaveURL(/\/player\/tracks$/);
  await expect(page.getByRole('heading', { name: 'Tracks', exact: true })).toBeVisible();

  // 6.1: Tracks sort, order toggle ↑↓, filter, right-click menu
  const trackRows = page.getByTestId('tracks-page-row');
  await expect(trackRows.first()).toBeVisible();
  await page.waitForTimeout(400);
  await saveShot(page, 'batch6-tracks-dark.png');

  await page.locator('#player-tracks-sort').click();
  await page.getByRole('option', { name: 'Title' }).click();
  await page.waitForTimeout(250);
  const titlesAsc = await trackRows.locator('p.font-track').allTextContents();
  const sortedAsc = [...titlesAsc].sort((a, b) => a.localeCompare(b, undefined, { sensitivity: 'base' }));
  expect(titlesAsc.map((t) => t.trim())).toEqual(sortedAsc.map((t) => t.trim()));

  await page.getByTestId('tracks-order-toggle').click();
  await page.waitForTimeout(250);
  const titlesDesc = await trackRows.locator('p.font-track').allTextContents();
  const sortedDesc = [...titlesDesc].sort((a, b) => b.localeCompare(a, undefined, { sensitivity: 'base' }));
  expect(titlesDesc.map((t) => t.trim())).toEqual(sortedDesc.map((t) => t.trim()));
  expect(titlesDesc[0].trim()).not.toBe(titlesAsc[0].trim());

  const tracksFilter = page.locator('#player-tracks-filter');
  await tracksFilter.fill('gia nhu');
  await expect.poll(async () => trackRows.count()).toBe(1);
  await expect(trackRows.first()).toContainText('giá như');
  await tracksFilter.fill('');
  await expect.poll(async () => trackRows.count()).toBeGreaterThan(1);

  // Right-click menu on Tracks row
  await trackRows.first().click({ button: 'right' });
  const ctxMenu = page.getByRole('menu');
  await expect(ctxMenu.getByRole('menuitem', { name: 'Play next' })).toBeVisible();
  await expect(ctxMenu.getByRole('menuitem', { name: 'Add to queue' })).toBeVisible();
  await page.keyboard.press('Escape');
  await expect(ctxMenu).toBeHidden();

  // 6.2: Album detail header (ambient gradient, total duration, genre chip), filter, condensed subtitle, Play next / Add to queue
  await page.getByRole('link', { name: 'Albums', exact: true }).click();
  await page.getByTestId('player-album-card').filter({ hasText: 'Double Album' }).click();
  const albHeader = page.getByTestId('album-detail-header');
  await expect(albHeader).toBeVisible();
  await expect(albHeader).toHaveAttribute('data-has-ambient', 'true');
  await expect(page.getByTestId('album-total-duration')).toBeVisible();
  await expect(page.getByTestId('disc-header')).toHaveCount(2);
  if (process.env.KEO_BATCH6_TEST === '1') {
    await expect(page.getByTestId('album-genre-chip')).toBeVisible();
    // Same-artist track hides subtitle; different-artist track shows subtitle
    const albRows = page.getByTestId('album-track-row');
    const sameArtistRow = albRows.filter({ hasText: 'Test Track Two' }).first();
    const diffArtistRow = albRows.filter({ hasText: 'Guest Track' }).first();
    await expect(sameArtistRow.locator('p.text-sm.text-muted')).toHaveCount(0);
    await expect(diffArtistRow.locator('p.text-sm.text-muted')).toContainText('Guest Artist');
  }
  await saveShot(page, 'batch6-album-detail-dark.png');

  // Filter tracks inside album
  const albFilter = page.locator('#album-track-filter');
  const fullAlbTrackCount = await page.getByTestId('album-track-row').count();
  expect(fullAlbTrackCount).toBeGreaterThanOrEqual(2);
  await albFilter.fill('Test Track Three');
  await expect(page.getByTestId('album-track-row')).toHaveCount(1);
  await albFilter.fill('');
  await expect(page.getByTestId('album-track-row')).toHaveCount(fullAlbTrackCount);

  // Play next / Add to queue order verification on Album detail
  const albTrackTitles = (await page.getByTestId('album-track-row').locator('p.font-track').allTextContents()).map((t) => t.trim());
  await page.getByTestId('album-play-next-btn').click();
  await page.getByTestId('bottom-bar-queue-btn').click();
  const qSlide = page.getByRole('dialog', { name: 'Queue' });
  await expect(qSlide).toBeVisible();
  const upNextAfterNext = (await qSlide.locator('[data-testid="queue-item"][data-section="up-next"] p.font-track').allTextContents()).map((t) => t.trim());
  expect(upNextAfterNext.slice(0, albTrackTitles.length)).toEqual(albTrackTitles);
  await page.keyboard.press('Escape');
  await expect(qSlide).toBeHidden();

  await page.getByTestId('album-add-queue-btn').click();
  await page.getByTestId('bottom-bar-queue-btn').click();
  await expect(qSlide).toBeVisible();
  const upNextAfterAdd = (await qSlide.locator('[data-testid="queue-item"][data-section="up-next"] p.font-track').allTextContents()).map((t) => t.trim());
  expect(upNextAfterAdd.slice(-albTrackTitles.length)).toEqual(albTrackTitles);
  await page.keyboard.press('Escape');
  await expect(qSlide).toBeHidden();

  // Playlist detail: duration, filter, Play next / Add to queue
  if (process.env.KEO_BATCH3_TEST === '1') {
    await page.getByRole('link', { name: 'Dup Playlist' }).click();
    await expect(page.getByTestId('playlist-detail-header')).toBeVisible();
    await expect(page.getByTestId('playlist-total-duration')).toBeVisible();
    await expect(page.getByTestId('playlist-play-next-btn')).toBeVisible();
    await expect(page.getByTestId('playlist-add-queue-btn')).toBeVisible();
    const plFilter = page.locator('#playlist-track-filter');
    await plFilter.fill('Test Track Three');
    await expect(page.getByTestId('playlist-track-row')).toHaveCount(1);
    await expect(page.getByTestId('playlist-track-row').first().getByRole('button', { name: 'Move up' })).toBeDisabled();
    await plFilter.fill('');
  }

  expect(errors).toEqual([]);
  await ctx.close();

  // 6.4: macOS platform hint check (⌘K)
  const macCtx = await browser.newContext({ viewport: { width: 1280, height: 800 } });
  const macPage = await macCtx.newPage();
  await macPage.addInitScript(() => {
    Object.defineProperty(navigator, 'platform', { get: () => 'MacIntel' });
  });
  await macPage.goto(`${PLAYER_URL}/player`);
  await macPage.locator('#player-username').fill(LISTENER_USER);
  await macPage.locator('#player-password').fill(LISTENER_PASS);
  await macPage.getByRole('button', { name: 'Sign in' }).click();
  await expect(macPage.getByTestId('player-search-shortcut')).toHaveText('⌘K');
  await macCtx.close();

  // Mobile 390x844: Tracks via Listener menu, zero horizontal overflow
  const mctx = await browser.newContext({ viewport: { width: 390, height: 844 } });
  const mpage = await mctx.newPage();
  await mpage.goto(`${PLAYER_URL}/player`);
  await mpage.locator('#player-username').fill(LISTENER_USER);
  await mpage.locator('#player-password').fill(LISTENER_PASS);
  await mpage.getByRole('button', { name: 'Sign in' }).click();
  await expect(mpage.getByText('Welcome back')).toBeVisible();
  await mpage.getByRole('button', { name: 'Listener menu' }).click();
  await mpage.getByRole('menuitem', { name: 'Tracks' }).click();
  await expect(mpage).toHaveURL(/\/player\/tracks$/);
  await expect(mpage.getByTestId('tracks-page-row').first()).toBeVisible();
  const overflow = await mpage.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
  expect(overflow).toBe(false);
  await mpage.waitForTimeout(400);
  await saveShot(mpage, 'batch6-mobile-tracks.png');
  await mctx.close();
});

test('batch 7 queue power tools, virtual scroll >200 items, sleep timer, and playback speed (desktop 1280x800 + mobile 390x844)', async ({ browser }) => {
  test.setTimeout(90000);
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 800 } });
  const page = await ctx.newPage();
  const errors: string[] = [];
  page.on('pageerror', (err) => errors.push(`pageerror: ${err.message}`));

  await page.goto(`${PLAYER_URL}/player`);
  await page.evaluate(() => localStorage.clear());
  await page.reload();
  await page.locator('#player-username').fill(LISTENER_USER);
  await page.locator('#player-password').fill(LISTENER_PASS);
  await page.getByRole('button', { name: 'Sign in' }).click();
  await expect(page.getByText('Welcome back')).toBeVisible();

  // Switch to Dark mode
  await page.locator('aside').getByRole('button').last().click();
  await page.getByRole('menuitem', { name: 'Appearance' }).hover();
  await page.getByRole('menuitemcheckbox', { name: 'Dark' }).click();
  await expect(page.locator('html')).toHaveClass(/dark/);

  // 7.2: Virtual scroll & >200 items on Albums, Artists, Tracks
  if (process.env.KEO_BATCH7_TEST === '1') {
    await page.getByRole('link', { name: 'Albums', exact: true }).click();
    await expect(page.getByText('215 albums')).toBeVisible();
    const initialAlbumDom = await page.getByTestId('player-album-card').count();
    expect(initialAlbumDom).toBeLessThan(120);
    await page.locator('main').evaluate((el) => { el.scrollTop = el.scrollHeight; });
    await page.waitForTimeout(350);
    await page.locator('main').evaluate((el) => { el.scrollTop = el.scrollHeight; });
    await expect.poll(async () => await page.getByRole('button', { name: /Load more/ }).count()).toBe(0);
    await expect(page.getByTestId('player-album-card').filter({ hasText: 'Z-Catalog LP 210' })).toBeVisible();

    await page.getByRole('link', { name: 'Artists', exact: true }).click();
    await expect(page.getByText(/21[0-9] artists/)).toBeVisible();
    const initialArtistDom = await page.getByTestId('player-artist-avatar').count();
    expect(initialArtistDom).toBeLessThan(120);
    await page.locator('main').evaluate((el) => { el.scrollTop = el.scrollHeight; });
    await page.waitForTimeout(350);
    await page.locator('main').evaluate((el) => { el.scrollTop = el.scrollHeight; });
    await expect.poll(async () => await page.getByRole('button', { name: /Load more/ }).count()).toBe(0);

    await page.getByRole('link', { name: 'Tracks', exact: true }).click();
    await expect(page.getByText('220 tracks')).toBeVisible();
    const initialTrackDom = await page.getByTestId('tracks-page-row').count();
    expect(initialTrackDom).toBeLessThan(80);
    await page.locator('main').evaluate((el) => { el.scrollTop = Math.floor(el.scrollHeight * 0.45); });
    await page.waitForTimeout(300);
    const midTrackDom = await page.getByTestId('tracks-page-row').count();
    expect(midTrackDom).toBeLessThan(80);
    await saveShot(page, 'batch7-tracks-virtual-scroll.png');
    await page.locator('main').evaluate((el) => { el.scrollTop = el.scrollHeight; });
    await page.waitForTimeout(350);
    await page.locator('main').evaluate((el) => { el.scrollTop = el.scrollHeight; });
    await expect.poll(async () => await page.getByRole('button', { name: /Load more/ }).count()).toBe(0);
    await expect(page.getByTestId('tracks-page-row').filter({ hasText: 'Melody 001' })).toBeVisible();
    await page.locator('main').evaluate((el) => { el.scrollTop = 0; });
    await page.waitForTimeout(200);
  } else {
    await page.getByRole('link', { name: 'Tracks', exact: true }).click();
    await expect(page.getByTestId('tracks-page-row').first()).toBeVisible();
  }

  // Start playback on all loaded tracks (gives us a long queue!)
  await page.getByRole('button', { name: 'Play all', exact: true }).click();
  await expect(page.getByTestId('player-bottom-bar')).toBeVisible();

  // 7.1: Queue toolbar — drag & drop, Shuffle up next, Jump to current, Save queue as playlist
  await page.getByTestId('bottom-bar-queue-btn').click();
  const qSlide = page.getByRole('dialog', { name: 'Queue' });
  await expect(qSlide).toBeVisible();
  await expect(qSlide.getByTestId('queue-toolbar')).toBeVisible();
  await page.waitForTimeout(250);
  await saveShot(page, 'batch7-queue-toolbar.png');

  const nowPlayingTitleBefore = (
    await qSlide.locator('[data-testid="queue-item"][data-section="now-playing"] p.font-track').textContent() || ''
  ).trim();
  const upNextRows = qSlide.locator('[data-testid="queue-item"][data-section="up-next"]');
  const upNextBefore = (await upNextRows.locator('p.font-track').allTextContents()).map((t) => t.trim());
  expect(upNextBefore.length).toBeGreaterThanOrEqual(4);

  // Drag row 2 onto row 0
  const draggedTitle = upNextBefore[2];
  await upNextRows.nth(2).dragTo(upNextRows.nth(0));
  await expect.poll(async () =>
    (await upNextRows.nth(0).locator('p.font-track').textContent() || '').trim(),
  ).toBe(draggedTitle);

  // Shuffle up next keeps Now playing untouched and reorders Up next
  const beforeShuffle = (await upNextRows.locator('p.font-track').allTextContents()).map((t) => t.trim());
  await qSlide.getByTestId('queue-shuffle-up-next').click();
  await expect.poll(async () =>
    (await upNextRows.locator('p.font-track').allTextContents()).map((t) => t.trim()).join('|'),
  ).not.toBe(beforeShuffle.join('|'));
  const nowPlayingAfterShuffle = (
    await qSlide.locator('[data-testid="queue-item"][data-section="now-playing"] p.font-track').textContent() || ''
  ).trim();
  expect(nowPlayingAfterShuffle).toBe(nowPlayingTitleBefore);

  // Jump to current scrolls Now playing back into view
  const qScroller = qSlide.getByTestId('queue-scroll-container');
  await qScroller.evaluate((el) => { el.scrollTop = el.scrollHeight; });
  await qSlide.getByTestId('queue-jump-current').click();
  await expect(qSlide.locator('[data-testid="queue-item"][data-section="now-playing"]')).toBeInViewport();

  // Save queue as playlist (only verify exact first-3 order + sidebar link)
  const expectedFirst3 = [
    nowPlayingTitleBefore,
    ...(await upNextRows.locator('p.font-track').allTextContents()).slice(0, 2).map((t) => t.trim()),
  ];
  await qSlide.getByTestId('queue-save-playlist').click();
  const saveInput = page.locator('#save-queue-playlist-name');
  const saveBtn = page.getByRole('button', { name: 'Save', exact: true });
  const savedName = `Saved Queue B7 ${Date.now()}`;
  await expect(saveInput).toBeFocused();
  await expect(saveInput).toHaveValue('Current queue');
  await expect(saveBtn).toBeEnabled();
  await saveInput.fill('');
  await expect(saveBtn).toBeDisabled();
  await saveInput.fill('   ');
  await expect(saveBtn).toBeDisabled();
  await saveInput.fill(savedName);
  await expect(saveBtn).toBeEnabled();
  await saveBtn.click();
  await expect(saveInput).toBeHidden();
  await page.keyboard.press('Escape');
  await expect(qSlide).toBeHidden();

  const savedPlLink = page.locator('aside').getByRole('link', { name: savedName });
  await expect(savedPlLink).toBeVisible();
  await savedPlLink.click();
  const plRows = page.getByTestId('playlist-track-row');
  await expect(plRows.first()).toBeVisible();
  const savedFirst3 = (await plRows.locator('p.font-track').allTextContents()).slice(0, 3).map((t) => t.trim());
  expect(savedFirst3).toEqual(expectedFirst3);

  // 7.3: Sleep timer + playback speed popover
  const speedBtn = page.getByTestId('sleep-speed-btn');
  await speedBtn.click();
  const popover = page.getByTestId('sleep-speed-popover');
  await expect(popover).toBeVisible();
  await popover.getByTestId('speed-opt-1.5').click();
  await expect(speedBtn).toContainText('1.5×');
  await popover.getByTestId('sleep-min-15').click();
  await expect(popover.getByTestId('sleep-status')).toContainText(/1[45]:\d\d/);
  await page.waitForTimeout(200);
  await saveShot(page, 'batch7-sleep-speed-popover.png');
  await popover.getByTestId('sleep-cancel-btn').click();
  await expect(popover.getByTestId('sleep-status')).toHaveText('Off');
  await page.keyboard.press('Escape');

  // Speed persists across Next track
  await page.getByTestId('player-bottom-bar').getByRole('button', { name: 'Next' }).click();
  await page.waitForTimeout(200);
  await expect(speedBtn).toContainText('1.5×');

  // Speed resets to 1x on reload
  await page.reload();
  await expect(page.getByTestId('player-bottom-bar')).toBeVisible({ timeout: 15000 });
  await expect(page.getByTestId('sleep-speed-btn')).not.toContainText('1.5×');

  // End-of-track sleep timer stops a real 2s WAV track without advancing
  if (process.env.KEO_BATCH7_TEST === '1') {
    await page.getByRole('link', { name: 'Tracks', exact: true }).click();
    await page.locator('#player-tracks-filter').fill('Melody 010');
    await expect(page.getByTestId('tracks-page-row')).toHaveCount(1);
    await page.getByTestId('tracks-page-row').first().locator('button').first().click();
    await expect.poll(() => page.title()).toMatch(/^▶ Melody 010/);
    await page.getByTestId('sleep-speed-btn').click();
    await page.getByTestId('sleep-end-of-track').click();
    await expect(page.getByTestId('sleep-speed-btn')).toContainText('End');
    await page.keyboard.press('Escape');
    await expect.poll(() => page.title(), { timeout: 6000 }).toMatch(/^⏸ Melody 010/);
    await expect(page.getByTestId('sleep-speed-btn')).not.toContainText('End');
  }

  expect(errors).toEqual([]);
  await ctx.close();

  // Mobile 390x844: Tracks virtual scroll & zero overflow
  const mctx = await browser.newContext({ viewport: { width: 390, height: 844 } });
  const mpage = await mctx.newPage();
  await mpage.goto(`${PLAYER_URL}/player/tracks`);
  await mpage.locator('#player-username').fill(LISTENER_USER);
  await mpage.locator('#player-password').fill(LISTENER_PASS);
  await mpage.getByRole('button', { name: 'Sign in' }).click();
  await expect(mpage.getByTestId('tracks-page-row').first()).toBeVisible();
  if (process.env.KEO_BATCH7_TEST === '1') {
    await expect(mpage.getByText('220 tracks')).toBeVisible();
    expect(await mpage.getByTestId('tracks-page-row').count()).toBeLessThan(80);
  }
  const mOverflow = await mpage.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1);
  expect(mOverflow).toBe(false);
  await mctx.close();
});
