<script setup lang="ts">
import { RouterView } from "vue-router";
</script>

<template>
  <q-layout view="hHh lpR fFf">
    <q-header elevated>
      <q-toolbar class="page-shell">
        <q-toolbar-title>Music Catalog</q-toolbar-title>
        <q-btn flat no-caps label="Albums" to="/" />
        <q-btn flat no-caps label="Artists" to="/artists" />
        <q-btn flat no-caps label="Songs" to="/songs" />
      </q-toolbar>
    </q-header>

    <q-page-container>
      <RouterView />
    </q-page-container>
  </q-layout>
</template>
