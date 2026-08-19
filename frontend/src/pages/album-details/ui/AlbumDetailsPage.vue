<script setup lang="ts">
import { computed, nextTick, ref, watch } from "vue";
import { useQuery, useQueryClient } from "@tanstack/vue-query";
import { useRoute, useRouter } from "vue-router";
import { VueDraggableNext } from "vue-draggable-next";

import { api, type Album, type AlbumInput, type AlbumTrack, type Artist, type Song, type TrackInput } from "../../../shared/api/client";

const route = useRoute(); const router = useRouter(); const queryClient = useQueryClient();
const albumId = computed(() => Number(route.params.id));
const albumQuery = useQuery({
  queryKey: computed(() => ["album", albumId.value]),
  queryFn: () => api.getAlbum(albumId.value),
  enabled: computed(() => albumId.value > 0),
});
const artistsQuery = useQuery({ queryKey: ["artists", "all"], queryFn: api.listAllArtists });
const songsQuery = useQuery({ queryKey: ["songs", "all"], queryFn: api.listAllSongs });
const album = computed<Album | undefined>(() => albumQuery.data.value);
const artists = computed<Artist[]>(() => artistsQuery.data.value ?? []);
const songs = computed<Song[]>(() => songsQuery.data.value ?? []);
const loading = computed(() => albumQuery.isPending.value || artistsQuery.isPending.value || songsQuery.isPending.value);
const queryError = computed(() => {
  const cause = albumQuery.error.value ?? artistsQuery.error.value ?? songsQuery.error.value;
  return cause instanceof Error ? cause.message : cause ? "Unable to load album." : "";
});
const error = ref("");
const errorMessage = computed(() => error.value || queryError.value);
const saving = ref(false);
const trackForm = ref<TrackInput>({ song_id: 0, track_number: 1 }); const trackFormRef = ref<{ resetValidation: () => void } | null>(null); const tracks = ref<AlbumTrack[]>([]);
const removeTrackDialog = ref(false); const trackToRemove = ref<number | null>(null);
const albumForm = ref<Partial<AlbumInput>>({});
const reordering = ref(false); const reorderError = ref(""); const tracksBeforeDrag = ref<AlbumTrack[]>([]);
watch(album, (value) => { if (value) { tracks.value = [...value.tracks]; albumForm.value = { title: value.title, artist_id: value.artist.id, release_year: value.release_year }; } }, { immediate: true });
async function invalidateAlbumQueries() { await Promise.all([queryClient.invalidateQueries({ queryKey: ["album", albumId.value] }), queryClient.invalidateQueries({ queryKey: ["albums"] })]); }
async function updateAlbum() { saving.value = true; try { await api.updateAlbum(albumId.value, albumForm.value); await invalidateAlbumQueries(); } catch (cause) { error.value = cause instanceof Error ? cause.message : "Unable to update album."; } finally { saving.value = false; } }
async function addTrack() { saving.value = true; try { await api.addTrack(albumId.value, { ...trackForm.value, track_number: Math.max(0, ...tracks.value.map((track) => track.track_number)) + 1 }); trackForm.value = { song_id: 0, track_number: 1 }; await nextTick(); trackFormRef.value?.resetValidation(); await invalidateAlbumQueries(); } catch (cause) { error.value = cause instanceof Error ? cause.message : "Unable to add track."; } finally { saving.value = false; } }
function rememberTrackOrder() { tracksBeforeDrag.value = [...tracks.value]; reorderError.value = ""; }
async function saveTrackOrder() {
  const previousTracks = tracksBeforeDrag.value;
  const changed = previousTracks.length > 0 && tracks.value.some((track, index) => track.id !== previousTracks[index]?.id);
  tracksBeforeDrag.value = [];
  if (!changed) return;
  reordering.value = true;
  try {
    tracks.value = await api.reorderTracks(albumId.value, { track_ids: tracks.value.map((track) => track.id) });
    await invalidateAlbumQueries();
  } catch (cause) {
    tracks.value = previousTracks;
    reorderError.value = cause instanceof Error ? cause.message : "Unable to reorder tracks.";
  } finally { reordering.value = false; }
}
function openRemoveTrackDialog(trackId: number) { trackToRemove.value = trackId; removeTrackDialog.value = true; }
async function removeTrack() { const trackId = trackToRemove.value; removeTrackDialog.value = false; if (trackId === null) return; try { await api.deleteTrack(albumId.value, trackId); await invalidateAlbumQueries(); } catch (cause) { error.value = cause instanceof Error ? cause.message : "Unable to remove track."; } }
async function removeAlbum() { if (!album.value || !confirm("Delete this album?")) return; try { await api.deleteAlbum(album.value.id); await queryClient.invalidateQueries({ queryKey: ["albums"] }); await router.push("/"); } catch (cause) { error.value = cause instanceof Error ? cause.message : "Unable to delete album."; } }
</script>

<template>
  <q-page padding>
    <div class="page-shell">
      <q-btn v-if="!album" flat no-caps icon="arrow_back" label="Back to albums" to="/" class="q-mb-md" />
      <q-banner v-if="errorMessage" rounded class="bg-red-1 text-negative q-mb-lg" role="alert">{{ errorMessage }}</q-banner>
      <q-banner v-if="loading && !album" rounded class="bg-grey-2">Loading album…</q-banner>
      <section v-if="album" class="q-gutter-y-lg">
        <div class="page-heading">
          <div>
            <q-btn flat no-caps icon="arrow_back" label="Back to albums" to="/" />
            <div class="text-h4 q-mt-sm">{{ album.title }}</div>
            <div class="text-subtitle1 text-grey-7">{{ album.artist.name }} · {{ album.release_year }}</div>
          </div>
          <q-btn color="negative" label="Delete album" @click="removeAlbum" />
        </div>

        <q-card flat bordered class="album-editor-card">
          <q-form @submit.prevent="updateAlbum">
            <q-card-section class="album-card-header">
              <div class="text-h6">Album details</div>
              <div class="text-body2 text-grey-7">Update the album information below.</div>
            </q-card-section>
            <q-card-section class="row q-col-gutter-lg items-start album-form-fields">
              <div class="col-12 col-md-4">
                <q-input v-model="albumForm.title" label="Title" required />
              </div>
              <div class="col-12 col-md-4">
                <q-select
                  v-model="albumForm.artist_id"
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
                <q-input v-model.number="albumForm.release_year" type="number" label="Release year" min="1000" :max="new Date().getFullYear()" required />
              </div>
            </q-card-section>
            <q-card-actions align="right" class="album-form-actions">
              <q-btn class="album-submit" color="primary" type="submit" :loading="saving" icon="save" label="Save album" />
            </q-card-actions>
          </q-form>
        </q-card>

        <q-card flat bordered class="tracks-card">
          <q-card-section class="tracks-card-header">
            <div class="text-h6">Tracks</div>
            <div class="text-body2 text-grey-7">Drag tracks to change their order.</div>
          </q-card-section>
          <q-banner v-if="reorderError" rounded class="bg-red-1 text-negative q-ma-md" role="alert">{{ reorderError }}</q-banner>
          <q-banner v-if="!tracks.length" class="bg-grey-2 q-ma-md">No tracks yet.</q-banner>
          <VueDraggableNext
            v-else
            v-model="tracks"
            item-key="id"
            handle=".track-handle"
            ghost-class="track-ghost"
            :animation="150"
            class="track-list"
            @start="rememberTrackOrder"
            @end="saveTrackOrder"
          >
            <template #default>
            <q-item v-for="track in tracks" :key="track.id">
              <q-item-section avatar>
                <div class="row items-center no-wrap q-gutter-sm">
                  <q-icon name="drag_indicator" class="track-handle" size="sm" aria-label="Drag to reorder" />
                  <q-item-label overline>#{{ tracks.indexOf(track) + 1 }}</q-item-label>
                </div>
              </q-item-section>
              <q-item-section>{{ track.song.title }}</q-item-section>
              <q-item-section side>
                  <q-btn flat color="negative" label="Remove" @click="openRemoveTrackDialog(track.id)" />
              </q-item-section>
            </q-item>
            </template>
          </VueDraggableNext>
          <q-separator />
          <q-card-section class="track-add-section">
            <div class="track-add-heading">
              <div class="text-subtitle1 text-weight-medium">Add track</div>
              <div class="text-body2 text-grey-7">Choose a song to add it to the end of the album.</div>
            </div>
            <q-form ref="trackFormRef" class="row q-col-gutter-md items-start track-add-form" @submit.prevent="addTrack">
              <div class="col-12 col-md-8">
                <q-select
                  v-model="trackForm.song_id"
                  :options="songs"
                  option-label="title"
                  option-value="id"
                  label="Song"
                  emit-value
                  map-options
                  :rules="[(value) => value > 0 || 'Select song']"
                />
              </div>
              <div class="col-12 col-md-4">
                <q-btn
                  class="full-width track-add-button"
                  color="primary"
                  type="submit"
                  :loading="saving"
                  icon="add"
                  :label="saving ? 'Adding…' : 'Add track'"
                />
              </div>
            </q-form>
          </q-card-section>
        </q-card>

        <q-dialog v-model="removeTrackDialog" persistent>
          <q-card class="track-delete-dialog">
            <q-card-section>
              <div class="text-h6">Remove track?</div>
            </q-card-section>
            <q-card-section class="q-pt-none text-body2 text-grey-7">
              This track will be removed from the album.
            </q-card-section>
            <q-card-actions align="right">
              <q-btn flat label="Cancel" v-close-popup />
              <q-btn color="negative" label="Remove" @click="removeTrack" />
            </q-card-actions>
          </q-card>
        </q-dialog>
      </section>
    </div>
  </q-page>
</template>
