import { defineStore } from 'pinia'
import { ref } from 'vue'
import api, { formatApiError } from '@/api/client'

export const useSongsStore = defineStore('songs', () => {
  const items = ref([])
  const loading = ref(false)
  const error = ref('')

  async function fetchAll(q = '') {
    loading.value = true
    error.value = ''
    try {
      const { data } = await api.get('/songs/', {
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

  async function create(payload) {
    const { data } = await api.post('/songs/', payload)
    return data
  }

  async function update(id, payload) {
    const { data } = await api.patch(`/songs/${id}/`, payload)
    return data
  }

  async function remove(id) {
    await api.delete(`/songs/${id}/`)
  }

  return { items, loading, error, fetchAll, create, update, remove }
})
