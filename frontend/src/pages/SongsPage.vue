<template>
  <q-page class="q-pa-md max-w-5xl mx-auto w-full">
    <div class="flex flex-wrap items-center justify-between gap-3 q-mb-md">
      <h1 class="text-h5 q-ma-none">{{ t('songs.title') }}</h1>
      <q-btn color="primary" icon="add" :label="t('songs.add')" unelevated @click="openCreate" />
    </div>

    <q-input
      v-model="search"
      dense
      outlined
      clearable
      debounce="300"
      :placeholder="t('songs.search')"
      class="q-mb-md"
      @update:model-value="load"
    >
      <template #prepend>
        <q-icon name="search" />
      </template>
    </q-input>

    <q-inner-loading :showing="store.loading" />

    <q-banner v-if="store.error" class="bg-negative text-white q-mb-md" rounded>
      {{ store.error }}
    </q-banner>

    <div v-if="!store.loading && store.items.length === 0" class="text-grey-7 q-pa-lg text-center">
      {{ t('songs.empty') }}
    </div>

    <q-markup-table v-else flat bordered class="bg-white">
      <thead>
        <tr>
          <th class="text-left">{{ t('common.title') }}</th>
          <th class="text-right">{{ t('common.albums') }}</th>
          <th class="text-right">{{ t('common.actions') }}</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="song in store.items" :key="song.id">
          <td>{{ song.title }}</td>
          <td class="text-right">{{ song.album_count }}</td>
          <td class="text-right">
            <q-btn flat dense icon="edit" color="primary" @click="openEdit(song)" />
            <q-btn flat dense icon="delete" color="negative" @click="confirmDelete(song)" />
          </td>
        </tr>
      </tbody>
    </q-markup-table>

    <q-dialog v-model="dialogOpen" persistent>
      <q-card style="min-width: 320px">
        <q-card-section>
          <div class="text-h6">{{ editing ? t('songs.edit') : t('songs.add') }}</div>
        </q-card-section>
        <q-card-section>
          <q-input
            v-model="form.title"
            :label="t('common.title')"
            outlined
            dense
            autofocus
            :error="!!formError"
            :error-message="formError"
          />
        </q-card-section>
        <q-card-actions align="right">
          <q-btn flat :label="t('common.cancel')" v-close-popup />
          <q-btn
            color="primary"
            unelevated
            :label="editing ? t('common.save') : t('common.create')"
            :loading="saving"
            @click="save"
          />
        </q-card-actions>
      </q-card>
    </q-dialog>
  </q-page>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useI18n } from 'vue-i18n'
import { useQuasar } from 'quasar'
import { useSongsStore } from '@/stores/songs'
import { formatApiError } from '@/api/client'

const { t } = useI18n()
const $q = useQuasar()
const store = useSongsStore()
const search = ref('')
const dialogOpen = ref(false)
const editing = ref(null)
const saving = ref(false)
const formError = ref('')
const form = reactive({ title: '' })

async function load() {
  try {
    await store.fetchAll(search.value)
  } catch {
    /* store error */
  }
}

function openCreate() {
  editing.value = null
  form.title = ''
  formError.value = ''
  dialogOpen.value = true
}

function openEdit(song) {
  editing.value = song
  form.title = song.title
  formError.value = ''
  dialogOpen.value = true
}

async function save() {
  if (!form.title.trim()) {
    formError.value = t('songs.titleRequired')
    return
  }
  saving.value = true
  formError.value = ''
  try {
    if (editing.value) {
      await store.update(editing.value.id, { title: form.title.trim() })
      $q.notify({ type: 'positive', message: t('songs.updated') })
    } else {
      await store.create({ title: form.title.trim() })
      $q.notify({ type: 'positive', message: t('songs.created') })
    }
    dialogOpen.value = false
    await load()
  } catch (err) {
    formError.value = formatApiError(err, t)
  } finally {
    saving.value = false
  }
}

function confirmDelete(song) {
  $q.dialog({
    title: t('songs.deleteTitle'),
    message: t('songs.deleteConfirm', { title: song.title }),
    cancel: true,
    persistent: true,
  }).onOk(async () => {
    try {
      await store.remove(song.id)
      $q.notify({ type: 'positive', message: t('songs.deleted') })
      await load()
    } catch (err) {
      $q.notify({ type: 'negative', message: formatApiError(err, t) })
    }
  })
}

onMounted(load)
</script>
