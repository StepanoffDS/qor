<script setup lang="ts">
import type { Album } from "../../../shared/api/client";

defineProps<{ album: Album }>();
</script>

<template>
  <q-card bordered class="full-height column">
    <q-card-section class="col">
      <div class="text-h6">{{ album.title }}</div>
      <div class="text-body2 text-grey-7">{{ album.artist.name }} · {{ album.release_year }}</div>
      <q-list v-if="album.tracks.length" dense separator class="q-mt-md">
        <q-item v-for="track in album.tracks" :key="track.id" dense>
          <q-item-section side>#{{ track.track_number }}</q-item-section>
          <q-item-section>{{ track.song.title }}</q-item-section>
        </q-item>
      </q-list>
      <div v-else class="text-body2 text-grey-6 q-mt-md">No tracks yet.</div>
    </q-card-section>
    <q-card-actions align="right">
      <q-btn color="primary" label="Open album" :to="`/albums/${album.id}`" />
    </q-card-actions>
  </q-card>
</template>
