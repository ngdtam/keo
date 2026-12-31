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
    { path: '/player', component: () => import('./pages/PlayerPage.vue') },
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
