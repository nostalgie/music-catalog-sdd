<template>
  <q-page class="q-pa-md max-w-5xl mx-auto w-full">
    <div class="flex flex-wrap items-center justify-between gap-3 q-mb-md">
      <h1 class="text-h5 q-ma-none">Songs</h1>
      <q-btn color="primary" icon="add" label="Add song" unelevated @click="openCreate" />
    </div>

    <q-input
      v-model="search"
      dense
      outlined
      clearable
      debounce="300"
      placeholder="Search songs"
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
      No songs yet.
    </div>

    <q-markup-table v-else flat bordered class="bg-white">
      <thead>
        <tr>
          <th class="text-left">Title</th>
          <th class="text-right">Albums</th>
          <th class="text-right">Actions</th>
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
          <div class="text-h6">{{ editing ? 'Edit song' : 'Add song' }}</div>
        </q-card-section>
        <q-card-section>
          <q-input
            v-model="form.title"
            label="Title"
            outlined
            dense
            autofocus
            :error="!!formError"
            :error-message="formError"
          />
        </q-card-section>
        <q-card-actions align="right">
          <q-btn flat label="Cancel" v-close-popup />
          <q-btn color="primary" unelevated :label="editing ? 'Save' : 'Create'" :loading="saving" @click="save" />
        </q-card-actions>
      </q-card>
    </q-dialog>
  </q-page>
</template>

<script setup>
import { onMounted, reactive, ref } from 'vue'
import { useQuasar } from 'quasar'
import { useSongsStore } from '@/stores/songs'
import { formatApiError } from '@/api/client'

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
    formError.value = 'Title is required'
    return
  }
  saving.value = true
  formError.value = ''
  try {
    if (editing.value) {
      await store.update(editing.value.id, { title: form.title.trim() })
      $q.notify({ type: 'positive', message: 'Song updated' })
    } else {
      await store.create({ title: form.title.trim() })
      $q.notify({ type: 'positive', message: 'Song created' })
    }
    dialogOpen.value = false
    await load()
  } catch (err) {
    formError.value = formatApiError(err)
  } finally {
    saving.value = false
  }
}

function confirmDelete(song) {
  $q.dialog({
    title: 'Delete song',
    message: `Delete "${song.title}"? It will be removed from all albums.`,
    cancel: true,
    persistent: true,
  }).onOk(async () => {
    try {
      await store.remove(song.id)
      $q.notify({ type: 'positive', message: 'Song deleted' })
      await load()
    } catch (err) {
      $q.notify({ type: 'negative', message: formatApiError(err) })
    }
  })
}

onMounted(load)
</script>
