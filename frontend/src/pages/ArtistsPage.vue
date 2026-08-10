<template>
  <q-page class="q-pa-md max-w-5xl mx-auto w-full">
    <div class="flex flex-wrap items-center justify-between gap-3 q-mb-md">
      <h1 class="text-h5 q-ma-none">{{ t('artists.title') }}</h1>
      <q-btn color="primary" icon="add" :label="t('artists.add')" unelevated @click="openCreate" />
    </div>

    <q-input
      v-model="search"
      dense
      outlined
      clearable
      debounce="300"
      :placeholder="t('artists.search')"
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
      {{ t('artists.empty') }}
    </div>

    <q-markup-table v-else flat bordered class="bg-white">
      <thead>
        <tr>
          <th class="text-left">{{ t('common.name') }}</th>
          <th class="text-right">{{ t('common.actions') }}</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="artist in store.items" :key="artist.id">
          <td>{{ artist.name }}</td>
          <td class="text-right">
            <q-btn flat dense icon="edit" color="primary" @click="openEdit(artist)" />
            <q-btn flat dense icon="delete" color="negative" @click="confirmDelete(artist)" />
          </td>
        </tr>
      </tbody>
    </q-markup-table>

    <q-dialog v-model="dialogOpen" persistent>
      <q-card style="min-width: 320px">
        <q-card-section>
          <div class="text-h6">{{ editing ? t('artists.edit') : t('artists.add') }}</div>
        </q-card-section>
        <q-card-section>
          <q-input
            v-model="form.name"
            :label="t('common.name')"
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
import { useArtistsStore } from '@/stores/artists'
import { formatApiError } from '@/api/client'

const { t } = useI18n()
const $q = useQuasar()
const store = useArtistsStore()
const search = ref('')
const dialogOpen = ref(false)
const editing = ref(null)
const saving = ref(false)
const formError = ref('')
const form = reactive({ name: '' })

async function load() {
  try {
    await store.fetchAll(search.value)
  } catch {
    /* error in store */
  }
}

function openCreate() {
  editing.value = null
  form.name = ''
  formError.value = ''
  dialogOpen.value = true
}

function openEdit(artist) {
  editing.value = artist
  form.name = artist.name
  formError.value = ''
  dialogOpen.value = true
}

async function save() {
  if (!form.name.trim()) {
    formError.value = t('artists.nameRequired')
    return
  }
  saving.value = true
  formError.value = ''
  try {
    if (editing.value) {
      await store.update(editing.value.id, { name: form.name.trim() })
      $q.notify({ type: 'positive', message: t('artists.updated') })
    } else {
      await store.create({ name: form.name.trim() })
      $q.notify({ type: 'positive', message: t('artists.created') })
    }
    dialogOpen.value = false
    await load()
  } catch (err) {
    formError.value = formatApiError(err, t)
  } finally {
    saving.value = false
  }
}

function confirmDelete(artist) {
  $q.dialog({
    title: t('artists.deleteTitle'),
    message: t('artists.deleteConfirm', { name: artist.name }),
    cancel: true,
    persistent: true,
  }).onOk(async () => {
    try {
      await store.remove(artist.id)
      $q.notify({ type: 'positive', message: t('artists.deleted') })
      await load()
    } catch (err) {
      $q.notify({ type: 'negative', message: formatApiError(err, t) })
    }
  })
}

onMounted(load)
</script>
