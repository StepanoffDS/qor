<script setup lang="ts">
import { computed, ref, watch } from "vue";
import { useQuery, useQueryClient } from "@tanstack/vue-query";

import { api, PAGE_SIZE, type Artist, type ArtistInput } from "../../../shared/api/client";

const artistName = ref("");
const editingArtistId = ref<number>();
const search = ref("");
const showForm = ref(false);
const error = ref("");
const saving = ref(false);
const page = ref(1);
const queryClient = useQueryClient();
const artistsQuery = useQuery({ queryKey: computed(() => ["artists", search.value.trim(), page.value]), queryFn: () => api.listArtists(page.value, search.value) });
const artists = computed<Artist[]>(() => artistsQuery.data.value?.results ?? []);
const totalPages = computed(() => Math.ceil((artistsQuery.data.value?.count ?? 0) / PAGE_SIZE));
const loading = artistsQuery.isPending;
const queryError = computed(() => artistsQuery.error.value instanceof Error ? artistsQuery.error.value.message : "");
const errorMessage = computed(() => error.value || queryError.value);
watch(search, () => { page.value = 1; });
watch(totalPages, (pages) => { if (pages > 0 && page.value > pages) page.value = pages; });

function openCreateForm() {
  editingArtistId.value = undefined;
  artistName.value = "";
  error.value = "";
  showForm.value = true;
}

async function createArtist() {
  saving.value = true;
  try {
    await api.createArtist({ name: artistName.value } as ArtistInput);
    artistName.value = "";
    showForm.value = false;
    await queryClient.invalidateQueries({ queryKey: ["artists"] });
  } catch (cause) {
    error.value = cause instanceof Error ? cause.message : "Unable to create artist.";
  } finally {
    saving.value = false;
  }
}

function editArtist(artist: Artist) {
  editingArtistId.value = artist.id;
  artistName.value = artist.name;
  error.value = "";
  showForm.value = true;
}

async function saveArtist() {
  if (!editingArtistId.value) return;
  saving.value = true;
  try {
    await api.updateArtist(editingArtistId.value, { name: artistName.value });
    editingArtistId.value = undefined;
    artistName.value = "";
    showForm.value = false;
    await queryClient.invalidateQueries({ queryKey: ["artists"] });
  } catch (cause) {
    error.value = cause instanceof Error ? cause.message : "Unable to update artist.";
  } finally {
    saving.value = false;
  }
}

function closeForm() {
  showForm.value = false;
  editingArtistId.value = undefined;
  artistName.value = "";
}

async function deleteArtist(artist: Artist) {
  if (!confirm(`Delete ${artist.name}?`)) return;
  try {
    await api.deleteArtist(artist.id);
    await queryClient.invalidateQueries({ queryKey: ["artists"] });
  } catch (cause) {
    error.value = cause instanceof Error ? cause.message : "Unable to delete artist.";
  }
}

</script>

<template>
  <q-page padding>
    <div class="page-shell q-gutter-y-lg">
      <div class="page-heading">
        <div>
          <div class="text-h4">Artists</div>
          <div class="text-subtitle1 text-grey-7">Manage artists in your music catalog.</div>
        </div>
        <q-btn color="primary" label="New artist" @click="openCreateForm" />
      </div>
      <q-input :model-value="search" label="Search by artist name" debounce="300" clearable @update:model-value="(value) => search = String(value ?? '')" />
      <q-banner v-if="errorMessage" rounded class="bg-red-1 text-negative" role="alert">{{ errorMessage }}</q-banner>
      <q-banner v-if="loading" rounded class="bg-grey-2">Loading artists…</q-banner>
      <q-card v-if="!loading" flat bordered>
        <q-banner v-if="!artists.length" class="bg-grey-2 q-ma-md">No artists yet.</q-banner>
        <q-list v-else separator>
          <q-item v-for="artist in artists" :key="artist.id">
            <q-item-section>{{ artist.name }}</q-item-section>
            <q-item-section side>
              <div class="row q-gutter-sm">
                <q-btn flat color="primary" label="Edit" @click="editArtist(artist)" />
                <q-btn flat color="negative" label="Delete" @click="deleteArtist(artist)" />
              </div>
            </q-item-section>
          </q-item>
        </q-list>
        <div v-if="totalPages > 1" class="row justify-center q-pa-md">
          <q-pagination v-model="page" :max="totalPages" :max-pages="6" boundary-numbers aria-label="Artist pages" />
        </div>
      </q-card>
      <q-dialog v-model="showForm">
        <q-card style="min-width: 320px">
          <q-form @submit.prevent="editingArtistId ? saveArtist() : createArtist()">
            <q-card-section>
              <div class="text-h6">{{ editingArtistId ? "Edit artist" : "New artist" }}</div>
            </q-card-section>
            <q-card-section>
              <q-input v-model="artistName" label="Artist name" autofocus required />
            </q-card-section>
            <q-card-actions align="right">
              <q-btn flat type="button" label="Cancel" @click="closeForm" />
              <q-btn color="primary" type="submit" :loading="saving" :label="editingArtistId ? 'Save' : 'Add'" />
            </q-card-actions>
          </q-form>
        </q-card>
      </q-dialog>
    </div>
  </q-page>
</template>
