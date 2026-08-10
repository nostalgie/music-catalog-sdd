import { defineStore } from 'pinia'
import { ref } from 'vue'
import api, { formatApiError } from '@/api/client'

export const useArtistsStore = defineStore('artists', () => {
  const items = ref([])
  const loading = ref(false)
  const error = ref('')

  async function fetchAll(q = '') {
    loading.value = true
    error.value = ''
    try {
      const { data } = await api.get('/artists/', {
        params: { q: q || undefined, page_size: 100 },
      })
      items.value = data.results
    } catch (err) {
      error.value = formatApiError(err)
      throw err
    } finally {
      loading.value = false
    }
  }

  async function search(q = '') {
    const { data } = await api.get('/artists/', {
      params: { q: q || undefined, page_size: 20 },
    })
    return data.results
  }

  async function create(payload) {
    const { data } = await api.post('/artists/', payload)
    return data
  }

  async function update(id, payload) {
    const { data } = await api.patch(`/artists/${id}/`, payload)
    return data
  }

  async function remove(id) {
    await api.delete(`/artists/${id}/`)
  }

  return { items, loading, error, fetchAll, search, create, update, remove }
})
