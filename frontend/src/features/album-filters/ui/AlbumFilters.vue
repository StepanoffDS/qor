<script setup lang="ts">
import type { Artist } from "../../../shared/api/client";

defineProps<{ artists: Artist[]; search: string; artistId: string; releaseYear: string }>();
const emit = defineEmits<{
  "update:search": [value: string];
  "update:artistId": [value: string];
  "update:releaseYear": [value: string];
}>();
</script>

<template>
  <q-card flat bordered>
    <q-card-section>
      <div class="row q-col-gutter-md" aria-label="Album filters">
        <div class="col-12 col-sm-4">
          <q-input :model-value="search" label="Search by title" debounce="300" clearable @update:model-value="(value) => emit('update:search', String(value ?? ''))" />
        </div>
        <div class="col-12 col-sm-4">
          <q-select
            :model-value="artistId ? Number(artistId) : null"
            :options="artists"
            option-label="name"
            option-value="id"
            label="Filter by artist"
            clearable
            emit-value
            map-options
            @update:model-value="(value) => emit('update:artistId', value == null ? '' : String(value))"
          />
        </div>
        <div class="col-12 col-sm-4">
          <q-input :model-value="releaseYear" label="Release year" inputmode="numeric" debounce="300" clearable @update:model-value="(value) => emit('update:releaseYear', String(value ?? ''))" />
        </div>
      </div>
    </q-card-section>
  </q-card>
</template>
