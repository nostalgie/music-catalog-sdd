import { defineStore } from 'pinia'
import { ref } from 'vue'
import api, { formatApiError } from '@/api/client'

export const useAlbumsStore = defineStore('albums', () => {
  const items = ref([])
  const current = ref(null)
  const loading = ref(false)
  const error = ref('')

  async function fetchAll({ q = '', artist = null, year = null } = {}) {
    loading.value = true
    error.value = ''
    try {
      const { data } = await api.get('/albums/', {
        params: {
          q: q || undefined,
          artist: artist || undefined,
          year: year || undefined,
          page_size: 100,
        },
      })
      items.value = data.results
    } catch (err) {
      error.value = formatApiError(err)
      throw err
    } finally {
      loading.value = false
    }
  }

  async function fetchOne(id) {
    loading.value = true
    error.value = ''
    try {
      const { data } = await api.get(`/albums/${id}/`)
      current.value = data
      return data
    } catch (err) {
      error.value = formatApiError(err)
      throw err
    } finally {
      loading.value = false
    }
  }

  async function create(payload) {
    const { data } = await api.post('/albums/', payload)
    return data
  }

  async function update(id, payload) {
    const { data } = await api.patch(`/albums/${id}/`, payload)
    return data
  }

  async function remove(id) {
    await api.delete(`/albums/${id}/`)
  }

  async function addTrack(albumId, payload) {
    const { data } = await api.post(`/albums/${albumId}/tracks/`, payload)
    return data
  }

  async function updateTrack(albumId, trackId, payload) {
    const { data } = await api.patch(`/albums/${albumId}/tracks/${trackId}/`, payload)
    return data
  }

  async function removeTrack(albumId, trackId) {
    await api.delete(`/albums/${albumId}/tracks/${trackId}/`)
  }

  return {
    items,
    current,
    loading,
    error,
    fetchAll,
    fetchOne,
    create,
    update,
    remove,
    addTrack,
    updateTrack,
    removeTrack,
  }
})
