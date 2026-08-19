<script setup lang="ts">
import { computed, ref, watch } from "vue";
import { useQuery, useQueryClient } from "@tanstack/vue-query";

import { api, PAGE_SIZE, type Song, type SongInput } from "../../../shared/api/client";

const songTitle = ref("");
const editingSongId = ref<number>();
const search = ref("");
const showForm = ref(false);
const error = ref("");
const saving = ref(false);
const page = ref(1);
const queryClient = useQueryClient();
const songsQuery = useQuery({ queryKey: computed(() => ["songs", search.value.trim(), page.value]), queryFn: () => api.listSongs(page.value, search.value) });
const songs = computed<Song[]>(() => songsQuery.data.value?.results ?? []);
const totalPages = computed(() => Math.ceil((songsQuery.data.value?.count ?? 0) / PAGE_SIZE));
const loading = songsQuery.isPending;
const queryError = computed(() => songsQuery.error.value instanceof Error ? songsQuery.error.value.message : "");
const errorMessage = computed(() => error.value || queryError.value);
watch(search, () => { page.value = 1; });
watch(totalPages, (pages) => { if (pages > 0 && page.value > pages) page.value = pages; });

function openCreateForm() {
  editingSongId.value = undefined;
  songTitle.value = "";
  error.value = "";
  showForm.value = true;
}

async function createSong() {
  saving.value = true;
  try {
    await api.createSong({ title: songTitle.value } as SongInput);
    songTitle.value = "";
    showForm.value = false;
    await queryClient.invalidateQueries({ queryKey: ["songs"] });
  } catch (cause) {
    error.value = cause instanceof Error ? cause.message : "Unable to create song.";
  } finally {
    saving.value = false;
  }
}

function editSong(song: Song) {
  editingSongId.value = song.id;
  songTitle.value = song.title;
  error.value = "";
  showForm.value = true;
}

async function saveSong() {
  if (!editingSongId.value) return;
  saving.value = true;
  try {
    await api.updateSong(editingSongId.value, { title: songTitle.value });
    editingSongId.value = undefined;
    songTitle.value = "";
    showForm.value = false;
    await queryClient.invalidateQueries({ queryKey: ["songs"] });
  } catch (cause) {
    error.value = cause instanceof Error ? cause.message : "Unable to update song.";
  } finally {
    saving.value = false;
  }
}

function closeForm() {
  showForm.value = false;
  editingSongId.value = undefined;
  songTitle.value = "";
}

async function deleteSong(song: Song) {
  if (!confirm(`Delete ${song.title}?`)) return;
  try {
    await api.deleteSong(song.id);
    await queryClient.invalidateQueries({ queryKey: ["songs"] });
  } catch (cause) {
    error.value = cause instanceof Error ? cause.message : "Unable to delete song.";
  }
}

</script>

<template>
  <q-page padding>
    <div class="page-shell q-gutter-y-lg">
      <div class="page-heading">
        <div>
          <div class="text-h4">Songs</div>
          <div class="text-subtitle1 text-grey-7">Manage songs in your music catalog.</div>
        </div>
        <q-btn color="primary" label="New song" @click="openCreateForm" />
      </div>
      <q-input :model-value="search" label="Search by song title" debounce="300" clearable @update:model-value="(value) => search = String(value ?? '')" />
      <q-banner v-if="errorMessage" rounded class="bg-red-1 text-negative" role="alert">{{ errorMessage }}</q-banner>
      <q-banner v-if="loading" rounded class="bg-grey-2">Loading songs…</q-banner>
      <q-card v-if="!loading" flat bordered>
        <q-banner v-if="!songs.length" class="bg-grey-2 q-ma-md">No songs yet.</q-banner>
        <q-list v-else separator>
          <q-item v-for="song in songs" :key="song.id">
            <q-item-section>{{ song.title }}</q-item-section>
            <q-item-section side>
              <div class="row q-gutter-sm">
                <q-btn flat color="primary" label="Edit" @click="editSong(song)" />
                <q-btn flat color="negative" label="Delete" @click="deleteSong(song)" />
              </div>
            </q-item-section>
          </q-item>
        </q-list>
        <div v-if="totalPages > 1" class="row justify-center q-pa-md">
          <q-pagination v-model="page" :max="totalPages" :max-pages="6" boundary-numbers aria-label="Song pages" />
        </div>
      </q-card>
      <q-dialog v-model="showForm">
        <q-card style="min-width: 320px">
          <q-form @submit.prevent="editingSongId ? saveSong() : createSong()">
            <q-card-section>
              <div class="text-h6">{{ editingSongId ? "Edit song" : "New song" }}</div>
            </q-card-section>
            <q-card-section>
              <q-input v-model="songTitle" label="Song title" autofocus required />
            </q-card-section>
            <q-card-actions align="right">
              <q-btn flat type="button" label="Cancel" @click="closeForm" />
              <q-btn color="primary" type="submit" :loading="saving" :label="editingSongId ? 'Save' : 'Add'" />
            </q-card-actions>
          </q-form>
        </q-card>
      </q-dialog>
    </div>
  </q-page>
</template>
