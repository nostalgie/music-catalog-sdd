<template>
  <q-layout view="hHh lpR fFf">
    <q-header elevated class="bg-primary text-white">
      <q-toolbar>
        <q-toolbar-title class="text-h6 tracking-wide">
          {{ t('app.title') }}
        </q-toolbar-title>
        <q-btn-toggle
          v-model="localeModel"
          dense
          flat
          toggle-color="accent"
          class="q-mr-sm"
          :options="localeOptions"
          :aria-label="t('app.language')"
        />
        <q-tabs
          v-if="$q.screen.gt.xs"
          dense
          align="right"
          class="text-white"
          active-color="white"
          indicator-color="accent"
        >
          <q-route-tab to="/artists" :label="t('nav.artists')" icon="person" />
          <q-route-tab to="/albums" :label="t('nav.albums')" icon="album" />
          <q-route-tab to="/songs" :label="t('nav.songs')" icon="music_note" />
        </q-tabs>
        <q-btn
          v-else
          flat
          dense
          round
          icon="menu"
          :aria-label="t('app.menu')"
          @click="drawer = !drawer"
        />
      </q-toolbar>
    </q-header>

    <q-drawer v-model="drawer" bordered overlay behavior="mobile">
      <q-list padding>
        <q-item clickable v-ripple to="/artists" @click="drawer = false">
          <q-item-section avatar><q-icon name="person" /></q-item-section>
          <q-item-section>{{ t('nav.artists') }}</q-item-section>
        </q-item>
        <q-item clickable v-ripple to="/albums" @click="drawer = false">
          <q-item-section avatar><q-icon name="album" /></q-item-section>
          <q-item-section>{{ t('nav.albums') }}</q-item-section>
        </q-item>
        <q-item clickable v-ripple to="/songs" @click="drawer = false">
          <q-item-section avatar><q-icon name="music_note" /></q-item-section>
          <q-item-section>{{ t('nav.songs') }}</q-item-section>
        </q-item>
      </q-list>
    </q-drawer>

    <q-page-container>
      <router-view />
    </q-page-container>
  </q-layout>
</template>

<script setup>
import { computed, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { setAppLocale } from '@/i18n'

const { t, locale } = useI18n()
const drawer = ref(false)

const localeOptions = [
  { label: 'EN', value: 'en' },
  { label: 'RU', value: 'ru' },
]

const localeModel = computed({
  get: () => locale.value,
  set: (value) => {
    setAppLocale({ global: { locale } }, value)
  },
})
</script>
