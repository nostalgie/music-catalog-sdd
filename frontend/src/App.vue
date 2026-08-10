<template>
  <q-layout view="hHh lpR fFf">
    <q-header elevated class="bg-primary text-white">
      <q-toolbar>
        <q-toolbar-title class="text-h6 tracking-wide">
          Music Catalog
        </q-toolbar-title>
        <q-tabs
          v-if="$q.screen.gt.xs"
          dense
          align="right"
          class="text-white"
          active-color="white"
          indicator-color="accent"
        >
          <q-route-tab to="/artists" label="Artists" icon="person" />
          <q-route-tab to="/albums" label="Albums" icon="album" />
          <q-route-tab to="/songs" label="Songs" icon="music_note" />
        </q-tabs>
        <q-btn
          v-else
          flat
          dense
          round
          icon="menu"
          aria-label="Menu"
          @click="drawer = !drawer"
        />
      </q-toolbar>
    </q-header>

    <q-drawer v-model="drawer" bordered overlay behavior="mobile">
      <q-list padding>
        <q-item clickable v-ripple to="/artists" @click="drawer = false">
          <q-item-section avatar><q-icon name="person" /></q-item-section>
          <q-item-section>Artists</q-item-section>
        </q-item>
        <q-item clickable v-ripple to="/albums" @click="drawer = false">
          <q-item-section avatar><q-icon name="album" /></q-item-section>
          <q-item-section>Albums</q-item-section>
        </q-item>
        <q-item clickable v-ripple to="/songs" @click="drawer = false">
          <q-item-section avatar><q-icon name="music_note" /></q-item-section>
          <q-item-section>Songs</q-item-section>
        </q-item>
      </q-list>
    </q-drawer>

    <q-page-container>
      <router-view />
    </q-page-container>
  </q-layout>
</template>

<script setup>
import { ref } from 'vue'

const drawer = ref(false)
</script>
