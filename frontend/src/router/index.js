import { createRouter, createWebHistory } from 'vue-router'
import ArtistsPage from '@/pages/ArtistsPage.vue'
import AlbumsPage from '@/pages/AlbumsPage.vue'
import AlbumDetailPage from '@/pages/AlbumDetailPage.vue'
import SongsPage from '@/pages/SongsPage.vue'

const routes = [
  { path: '/', redirect: '/albums' },
  { path: '/artists', name: 'artists', component: ArtistsPage },
  { path: '/albums', name: 'albums', component: AlbumsPage },
  { path: '/albums/:id', name: 'album-detail', component: AlbumDetailPage, props: true },
  { path: '/songs', name: 'songs', component: SongsPage },
]

export default createRouter({
  history: createWebHistory(),
  routes,
})
