<template>
  <q-page class="q-pa-md max-w-5xl mx-auto w-full">
    <q-btn flat icon="arrow_back" label="Back to albums" class="q-mb-md" to="/albums" />

    <q-inner-loading :showing="albums.loading && !album" />

    <template v-if="album">
      <div class="flex flex-wrap items-start justify-between gap-3 q-mb-md">
        <div>
          <h1 class="text-h5 q-ma-none">{{ album.title }}</h1>
          <div class="text-grey-8 q-mt-xs">
            {{ album.artist_name }} · {{ album.year }}
          </div>
        </div>
        <div class="flex gap-2">
          <q-btn outline color="primary" icon="edit" label="Edit" @click="openEdit" />
          <q-btn outline color="negative" icon="delete" label="Delete" @click="confirmDelete" />
        </div>
      </div>

      <div class="flex flex-wrap items-center justify-between gap-3 q-mb-sm">
        <h2 class="text-h6 q-ma-none">Tracks</h2>
        <q-btn color="primary" unelevated icon="playlist_add" label="Add track" @click="openAddTrack" />
      </div>

      <div v-if="!album.tracks?.length" class="text-grey-7 q-pa-lg text-center bg-white rounded">
        This album has no tracks yet.
      </div>

      <q-markup-table v-else flat bordered class="bg-white">
        <thead>
          <tr>
            <th class="text-left" style="width: 4rem">#</th>
            <th class="text-left">Song</th>
            <th class="text-right">Actions</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="track in album.tracks" :key="track.id">
            <td>{{ track.track_number }}</td>
            <td>{{ track.song_title }}</td>
            <td class="text-right">
              <q-btn flat dense icon="edit" color="primary" @click="openEditTrack(track)" />
              <q-btn flat dense icon="delete" color="negative" @click="confirmRemoveTrack(track)" />
            </td>
          </tr>
        </tbody>
      </q-markup-table>
    </template>

    <q-dialog v-model="editOpen" persistent>
      <q-card style="min-width: 340px">
        <q-card-section><div class="text-h6">Edit album</div></q-card-section>
        <q-card-section class="q-gutter-md">
          <q-input v-model="editForm.title" label="Title" outlined dense />
          <q-select
            v-model="editForm.artist"
            :options="artistOptions"
            label="Artist"
            outlined
            dense
            emit-value
            map-options
          />
          <q-input v-model.number="editForm.year" type="number" label="Year" outlined dense />
          <div v-if="formError" class="text-negative text-caption">{{ formError }}</div>
        </q-card-section>
        <q-card-actions align="right">
          <q-btn flat label="Cancel" v-close-popup />
          <q-btn color="primary" unelevated label="Save" :loading="saving" @click="saveAlbum" />
        </q-card-actions>
      </q-card>
    </q-dialog>

    <q-dialog v-model="trackOpen" persistent>
      <q-card style="min-width: 360px">
        <q-card-section>
          <div class="text-h6">{{ editingTrack ? 'Edit track' : 'Add track' }}</div>
        </q-card-section>
        <q-card-section class="q-gutter-md">
          <q-select
            v-model="trackForm.song"
            :options="songOptions"
            label="Song"
            outlined
            dense
            emit-value
            map-options
            use-input
            fill-input
            hide-selected
            input-debounce="200"
            @filter="filterSongs"
          />
          <q-input v-model.number="trackForm.track_number" type="number" label="Track number" outlined dense min="1" />
          <q-separator />
          <div class="text-caption text-grey-7">Or create a new song</div>
          <div class="row q-gutter-sm items-center">
            <q-input v-model="newSongTitle" label="New song title" outlined dense class="col" />
            <q-btn outline color="primary" label="Create" :loading="creatingSong" @click="createSongInline" />
          </div>
          <div v-if="formError" class="text-negative text-caption">{{ formError }}</div>
        </q-card-section>
        <q-card-actions align="right">
          <q-btn flat label="Cancel" v-close-popup />
          <q-btn color="primary" unelevated :label="editingTrack ? 'Save' : 'Add'" :loading="saving" @click="saveTrack" />
        </q-card-actions>
      </q-card>
    </q-dialog>
  </q-page>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useQuasar } from 'quasar'
import { useRouter } from 'vue-router'
import { useAlbumsStore } from '@/stores/albums'
import { useArtistsStore } from '@/stores/artists'
import { useSongsStore } from '@/stores/songs'
import { formatApiError } from '@/api/client'

const props = defineProps({
  id: { type: [String, Number], required: true },
})

const $q = useQuasar()
const router = useRouter()
const albums = useAlbumsStore()
const artists = useArtistsStore()
const songs = useSongsStore()

const album = computed(() => albums.current)
const editOpen = ref(false)
const trackOpen = ref(false)
const editingTrack = ref(null)
const saving = ref(false)
const creatingSong = ref(false)
const formError = ref('')
const newSongTitle = ref('')
const songFilter = ref('')

const editForm = reactive({ title: '', artist: null, year: null })
const trackForm = reactive({ song: null, track_number: 1 })

const artistOptions = computed(() =>
  artists.items.map((a) => ({ label: a.name, value: a.id }))
)

const songOptions = computed(() => {
  const q = songFilter.value.toLowerCase()
  return songs.items
    .filter((s) => !q || s.title.toLowerCase().includes(q))
    .map((s) => ({ label: s.title, value: s.id }))
})

async function reload() {
  await albums.fetchOne(props.id)
}

function openEdit() {
  editForm.title = album.value.title
  editForm.artist = album.value.artist
  editForm.year = album.value.year
  formError.value = ''
  editOpen.value = true
}

async function saveAlbum() {
  saving.value = true
  formError.value = ''
  try {
    await albums.update(props.id, {
      title: editForm.title.trim(),
      artist: editForm.artist,
      year: editForm.year,
    })
    $q.notify({ type: 'positive', message: 'Album updated' })
    editOpen.value = false
    await reload()
  } catch (err) {
    formError.value = formatApiError(err)
  } finally {
    saving.value = false
  }
}

function confirmDelete() {
  $q.dialog({
    title: 'Delete album',
    message: `Delete "${album.value.title}"?`,
    cancel: true,
    persistent: true,
  }).onOk(async () => {
    try {
      await albums.remove(props.id)
      $q.notify({ type: 'positive', message: 'Album deleted' })
      router.push('/albums')
    } catch (err) {
      $q.notify({ type: 'negative', message: formatApiError(err) })
    }
  })
}

function openAddTrack() {
  editingTrack.value = null
  trackForm.song = null
  trackForm.track_number = (album.value.tracks?.length || 0) + 1
  newSongTitle.value = ''
  formError.value = ''
  trackOpen.value = true
}

function openEditTrack(track) {
  editingTrack.value = track
  trackForm.song = track.song
  trackForm.track_number = track.track_number
  newSongTitle.value = ''
  formError.value = ''
  trackOpen.value = true
}

function filterSongs(val, update) {
  update(() => {
    songFilter.value = val || ''
  })
}

async function createSongInline() {
  if (!newSongTitle.value.trim()) return
  creatingSong.value = true
  try {
    const song = await songs.create({ title: newSongTitle.value.trim() })
    await songs.fetchAll()
    trackForm.song = song.id
    newSongTitle.value = ''
    $q.notify({ type: 'positive', message: 'Song created' })
  } catch (err) {
    formError.value = formatApiError(err)
  } finally {
    creatingSong.value = false
  }
}

async function saveTrack() {
  if (!trackForm.song || !trackForm.track_number || trackForm.track_number < 1) {
    formError.value = 'Song and a positive track number are required'
    return
  }
  saving.value = true
  formError.value = ''
  try {
    if (editingTrack.value) {
      await albums.updateTrack(props.id, editingTrack.value.id, {
        song: trackForm.song,
        track_number: trackForm.track_number,
      })
      $q.notify({ type: 'positive', message: 'Track updated' })
    } else {
      await albums.addTrack(props.id, {
        song: trackForm.song,
        track_number: trackForm.track_number,
      })
      $q.notify({ type: 'positive', message: 'Track added' })
    }
    trackOpen.value = false
    await reload()
  } catch (err) {
    formError.value = formatApiError(err)
  } finally {
    saving.value = false
  }
}

function confirmRemoveTrack(track) {
  $q.dialog({
    title: 'Remove track',
    message: `Remove "${track.song_title}" from this album?`,
    cancel: true,
    persistent: true,
  }).onOk(async () => {
    try {
      await albums.removeTrack(props.id, track.id)
      $q.notify({ type: 'positive', message: 'Track removed' })
      await reload()
    } catch (err) {
      $q.notify({ type: 'negative', message: formatApiError(err) })
    }
  })
}

onMounted(async () => {
  await Promise.all([artists.fetchAll(), songs.fetchAll(), reload()])
})
</script>
