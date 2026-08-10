<template>
  <q-page class="q-pa-md max-w-5xl mx-auto w-full">
    <div class="flex flex-wrap items-center justify-between gap-3 q-mb-md">
      <h1 class="text-h5 q-ma-none">{{ t('albums.title') }}</h1>
      <q-btn color="primary" icon="add" :label="t('albums.add')" unelevated @click="openCreate" />
    </div>

    <div class="grid gap-3 md:grid-cols-3 q-mb-md">
      <q-input
        v-model="filters.q"
        dense
        outlined
        clearable
        debounce="300"
        :placeholder="t('albums.search')"
        @update:model-value="load"
      >
        <template #prepend>
          <q-icon name="search" />
        </template>
      </q-input>
      <q-select
        v-model="filters.artist"
        :options="artistOptions"
        dense
        outlined
        clearable
        emit-value
        map-options
        :label="t('common.artist')"
        @update:model-value="load"
      />
      <q-input
        v-model.number="filters.year"
        type="number"
        dense
        outlined
        clearable
        :label="t('common.year')"
        @update:model-value="load"
      />
    </div>

    <q-inner-loading :showing="albums.loading" />

    <q-banner v-if="albums.error" class="bg-negative text-white q-mb-md" rounded>
      {{ albums.error }}
    </q-banner>

    <div v-if="!albums.loading && albums.items.length === 0" class="text-grey-7 q-pa-lg text-center">
      {{ hasFilters ? t('albums.emptyFiltered') : t('albums.empty') }}
    </div>

    <q-markup-table v-else flat bordered class="bg-white">
      <thead>
        <tr>
          <th class="text-left">{{ t('common.title') }}</th>
          <th class="text-left">{{ t('common.artist') }}</th>
          <th class="text-left">{{ t('common.year') }}</th>
          <th class="text-right">{{ t('common.tracks') }}</th>
        </tr>
      </thead>
      <tbody>
        <tr
          v-for="album in albums.items"
          :key="album.id"
          class="cursor-pointer hover:bg-blue-50"
          @click="$router.push(`/albums/${album.id}`)"
        >
          <td>{{ album.title }}</td>
          <td>{{ album.artist_name }}</td>
          <td>{{ album.year }}</td>
          <td class="text-right">{{ album.track_count }}</td>
        </tr>
      </tbody>
    </q-markup-table>

    <q-dialog v-model="dialogOpen" persistent>
      <q-card style="min-width: 340px">
        <q-card-section>
          <div class="text-h6">{{ t('albums.add') }}</div>
        </q-card-section>
        <q-card-section class="q-gutter-md">
          <q-input v-model="form.title" :label="t('common.title')" outlined dense />
          <q-select
            v-model="form.artist"
            :options="artistOptions"
            :label="t('common.artist')"
            outlined
            dense
            emit-value
            map-options
          />
          <q-input v-model.number="form.year" type="number" :label="t('common.year')" outlined dense />
          <div v-if="formError" class="text-negative text-caption">{{ formError }}</div>
        </q-card-section>
        <q-card-actions align="right">
          <q-btn flat :label="t('common.cancel')" v-close-popup />
          <q-btn color="primary" unelevated :label="t('common.create')" :loading="saving" @click="save" />
        </q-card-actions>
      </q-card>
    </q-dialog>
  </q-page>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useQuasar } from 'quasar'
import { useRouter } from 'vue-router'
import { useAlbumsStore } from '@/stores/albums'
import { useArtistsStore } from '@/stores/artists'
import { formatApiError } from '@/api/client'

const { t } = useI18n()
const $q = useQuasar()
const router = useRouter()
const albums = useAlbumsStore()
const artists = useArtistsStore()

const filters = reactive({ q: '', artist: null, year: null })
const dialogOpen = ref(false)
const saving = ref(false)
const formError = ref('')
const form = reactive({ title: '', artist: null, year: new Date().getFullYear() })

const artistOptions = computed(() =>
  artists.items.map((a) => ({ label: a.name, value: a.id }))
)

const hasFilters = computed(
  () => !!(filters.q || filters.artist || filters.year)
)

async function load() {
  try {
    await albums.fetchAll({
      q: filters.q,
      artist: filters.artist,
      year: filters.year || null,
    })
  } catch {
    /* store error */
  }
}

function openCreate() {
  form.title = ''
  form.artist = filters.artist
  form.year = new Date().getFullYear()
  formError.value = ''
  dialogOpen.value = true
}

async function save() {
  if (!form.title.trim() || !form.artist || !form.year) {
    formError.value = t('albums.fieldsRequired')
    return
  }
  saving.value = true
  formError.value = ''
  try {
    const album = await albums.create({
      title: form.title.trim(),
      artist: form.artist,
      year: form.year,
    })
    $q.notify({ type: 'positive', message: t('albums.created') })
    dialogOpen.value = false
    router.push(`/albums/${album.id}`)
  } catch (err) {
    formError.value = formatApiError(err, t)
  } finally {
    saving.value = false
  }
}

onMounted(async () => {
  await artists.fetchAll()
  await load()
})
</script>
