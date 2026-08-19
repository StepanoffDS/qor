<script setup lang="ts">
import { computed, ref, watch } from "vue";
import { useQuery, useQueryClient } from "@tanstack/vue-query";
import AlbumCard from "../../../entities/album/ui/AlbumCard.vue";
import AlbumFilters from "../../../features/album-filters/ui/AlbumFilters.vue";
import { api, PAGE_SIZE, type Album, type AlbumInput, type Artist } from "../../../shared/api/client";

const search = ref("");
const artistId = ref("");
const releaseYear = ref("");
const page = ref(1);
const saving = ref(false);
const error = ref("");
const showForm = ref(false);
const form = ref<AlbumInput>({ title: "", artist_id: 0, release_year: new Date().getFullYear() });
const queryClient = useQueryClient();

const albumsQuery = useQuery({
  queryKey: computed(() => ["albums", search.value.trim(), artistId.value, releaseYear.value, page.value]),
  queryFn: () => {
    const params = new URLSearchParams();
    if (search.value.trim()) params.set("search", search.value.trim());
    if (artistId.value) params.set("artist_id", artistId.value);
    if (releaseYear.value) params.set("release_year", releaseYear.value);
    params.set("page", String(page.value));
    return api.listAlbums(params);
  },
});
const artistsQuery = useQuery({ queryKey: ["artists", "all"], queryFn: api.listAllArtists });
const albums = computed<Album[]>(() => albumsQuery.data.value?.results ?? []);
const totalPages = computed(() => Math.ceil((albumsQuery.data.value?.count ?? 0) / PAGE_SIZE));
const artists = computed<Artist[]>(() => artistsQuery.data.value ?? []);
const loading = computed(() => albumsQuery.isPending.value || artistsQuery.isPending.value);
const queryError = computed(() => {
  const cause = albumsQuery.error.value ?? artistsQuery.error.value;
  return cause instanceof Error ? cause.message : cause ? "Unable to load catalog." : "";
});
const errorMessage = computed(() => error.value || queryError.value);

watch([search, artistId, releaseYear], () => { page.value = 1; });
watch(totalPages, (pages) => { if (pages > 0 && page.value > pages) page.value = pages; });

async function createAlbum() {
  saving.value = true;
  error.value = "";
  try {
    await api.createAlbum(form.value);
    showForm.value = false;
    form.value = { title: "", artist_id: 0, release_year: new Date().getFullYear() };
    await queryClient.invalidateQueries({ queryKey: ["albums"] });
  }
  catch (cause) { error.value = cause instanceof Error ? cause.message : "Unable to save album."; }
  finally { saving.value = false; }
}
</script>

<template>
  <q-page padding>
    <div class="page-shell q-gutter-y-lg">
      <div class="page-heading">
        <div>
          <div class="text-h4">Albums</div>
          <div class="text-subtitle1 text-grey-7">Browse and manage your music catalog.</div>
        </div>
        <q-btn color="primary" :label="showForm ? 'Cancel' : 'New album'" @click="showForm = !showForm" />
      </div>

      <q-card v-if="showForm" flat bordered>
        <q-form @submit.prevent="createAlbum">
          <q-card-section>
            <div class="text-h6">Create album</div>
          </q-card-section>
          <q-card-section class="row q-col-gutter-md">
            <div class="col-12 col-md-4">
              <q-input v-model="form.title" label="Title" required />
            </div>
            <div class="col-12 col-md-4">
              <q-select
                v-model="form.artist_id"
                :options="artists"
                option-label="name"
                option-value="id"
                label="Artist"
                emit-value
                map-options
                :rules="[(value) => value > 0 || 'Select artist']"
              />
            </div>
            <div class="col-12 col-md-4">
              <q-input v-model.number="form.release_year" type="number" label="Release year" min="1000" :max="new Date().getFullYear()" required />
            </div>
          </q-card-section>
          <q-card-actions align="right">
            <q-btn color="primary" type="submit" :loading="saving" label="Create album" />
          </q-card-actions>
        </q-form>
      </q-card>

    <AlbumFilters v-model:search="search" v-model:artist-id="artistId" v-model:release-year="releaseYear" :artists="artists" />
      <q-banner v-if="errorMessage" rounded class="bg-red-1 text-negative" role="alert">{{ errorMessage }}</q-banner>
      <q-banner v-if="loading" rounded class="bg-grey-2">Loading albums…</q-banner>
      <q-banner v-if="!loading && !albums.length" rounded class="bg-grey-2">No albums found.</q-banner>
      <div v-if="!loading && albums.length" class="row q-col-gutter-md">
        <div v-for="album in albums" :key="album.id" class="col-12 col-sm-6 col-md-4">
          <AlbumCard :album="album" />
        </div>
      </div>
      <div v-if="totalPages > 1" class="row justify-center">
        <q-pagination v-model="page" :max="totalPages" :max-pages="6" boundary-numbers aria-label="Album pages" />
      </div>
    </div>
  </q-page>
</template>
