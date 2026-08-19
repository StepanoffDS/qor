import type { RouteRecordRaw } from "vue-router";

import AlbumsPage from "../pages/albums/ui/AlbumsPage.vue";
import AlbumDetailsPage from "../pages/album-details/ui/AlbumDetailsPage.vue";
import ArtistsPage from "../pages/artists/ui/ArtistsPage.vue";
import SongsPage from "../pages/songs/ui/SongsPage.vue";

export const routes: RouteRecordRaw[] = [
  { path: "/", component: AlbumsPage },
  { path: "/albums/:id", component: AlbumDetailsPage },
  { path: "/artists", component: ArtistsPage },
  { path: "/songs", component: SongsPage },
  { path: "/manage", redirect: "/artists" },
];
