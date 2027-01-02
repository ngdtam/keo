import './assets/css/main.css'
import { createApp } from 'vue'
import { createRouter, createWebHistory } from 'vue-router'
import ui from '@nuxt/ui/vue-plugin'
import App from './App.vue'

const router = createRouter({
  history: createWebHistory(),
  routes: [
    { path: '/', component: () => import('./pages/HomePage.vue') },
    { path: '/setup', component: () => import('./pages/SetupPage.vue') },
    { path: '/login', component: () => import('./pages/LoginPage.vue') },
    { path: '/library', component: () => import('./pages/LibraryPage.vue') },
    { path: '/library/duplicates', component: () => import('./pages/DuplicatesPage.vue') },
    { path: '/library/organize/preview', component: () => import('./pages/OrganizePreviewPage.vue') },
    { path: '/library/trash', component: () => import('./pages/TrashPage.vue') },
    { path: '/library/:kind/:ident', component: () => import('./pages/SongDetailPage.vue') },
    { path: '/search', component: () => import('./pages/SearchPage.vue') },
    { path: '/charts', component: () => import('./pages/BrowsePage.vue') },
    { path: '/moods', component: () => import('./pages/BrowsePage.vue') },
    { path: '/moods/:params', component: () => import('./pages/BrowsePage.vue') },
    { path: '/playlists/:id', component: () => import('./pages/BrowsePage.vue') },
    { path: '/songs/:videoId/radio', component: () => import('./pages/BrowsePage.vue') },
    { path: '/review', component: () => import('./pages/ReviewPage.vue') },
    { path: '/review/:videoId/pick', component: () => import('./pages/ReviewPage.vue') },
    { path: '/activity', component: () => import('./pages/ActivityPage.vue') },
    { path: '/player', component: () => import('./pages/PlayerPage.vue'), meta: { view: 'home' } },
    { path: '/player/albums', component: () => import('./pages/PlayerPage.vue'), meta: { view: 'albums' } },
    { path: '/player/albums/:albumId', component: () => import('./pages/PlayerPage.vue'), meta: { view: 'album-detail' } },
    { path: '/player/artists', component: () => import('./pages/PlayerPage.vue'), meta: { view: 'artists' } },
    { path: '/player/artists/:artistId', component: () => import('./pages/PlayerPage.vue'), meta: { view: 'artist-detail' } },
    { path: '/player/tracks', component: () => import('./pages/PlayerPage.vue'), meta: { view: 'tracks' } },
    { path: '/player/search', component: () => import('./pages/PlayerPage.vue'), meta: { view: 'search' } },
    { path: '/player/playlists', component: () => import('./pages/PlayerPage.vue'), meta: { view: 'playlists' } },
    { path: '/player/playlists/:playlistId', component: () => import('./pages/PlayerPage.vue'), meta: { view: 'playlist-detail' } },
    { path: '/player/favorites', component: () => import('./pages/PlayerPage.vue'), meta: { view: 'favorites' } },
    { path: '/player/history', component: () => import('./pages/PlayerPage.vue'), meta: { view: 'history' } },
    { path: '/player/now-playing', component: () => import('./pages/PlayerPage.vue'), meta: { view: 'now-playing' } },
    { path: '/settings', component: () => import('./pages/SettingsPage.vue'), meta: { section: 'general' } },
    { path: '/settings/general', component: () => import('./pages/SettingsPage.vue'), meta: { section: 'general' } },
    { path: '/settings/connections', component: () => import('./pages/SettingsPage.vue'), meta: { section: 'connections' } },
    { path: '/settings/system', redirect: '/system/status' },
    { path: '/settings/security', component: () => import('./pages/SettingsPage.vue'), meta: { section: 'security' } },
    { path: '/system', redirect: '/system/status' },
    { path: '/system/status', component: () => import('./pages/SystemPage.vue'), meta: { section: 'status' } },
    { path: '/system/tasks', component: () => import('./pages/SystemPage.vue'), meta: { section: 'tasks' } },
    { path: '/system/backups', component: () => import('./pages/SystemPage.vue'), meta: { section: 'backups' } },
    { path: '/system/events', component: () => import('./pages/SystemPage.vue'), meta: { section: 'events' } },
    { path: '/system/logs', component: () => import('./pages/SystemPage.vue'), meta: { section: 'logs' } },
  ],
})

const app = createApp(App)
app.use(router)
app.use(ui)
app.mount('#app')

if (typeof window !== 'undefined' && 'serviceWorker' in navigator) {
  window.addEventListener('load', () => {
    navigator.serviceWorker.register('/sw.js').catch(() => undefined)
  })
}
