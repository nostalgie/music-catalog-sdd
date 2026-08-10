<template>
  <q-select
    :model-value="modelValue"
    :options="options"
    :label="label || t('common.artist')"
    :dense="dense"
    :outlined="outlined"
    :clearable="clearable"
    :disable="disable"
    emit-value
    map-options
    use-input
    fill-input
    hide-selected
    input-debounce="300"
    :loading="loading"
    :placeholder="t('artists.autocompletePlaceholder')"
    @filter="onFilter"
    @update:model-value="onUpdate"
  >
    <template #no-option>
      <q-item>
        <q-item-section class="text-grey">
          {{ loading ? t('artists.autocompleteLoading') : t('artists.autocompleteEmpty') }}
        </q-item-section>
      </q-item>
    </template>
  </q-select>
</template>

<script setup>
import { ref, watch } from 'vue'
import { useI18n } from 'vue-i18n'
import { useArtistsStore } from '@/stores/artists'

const props = defineProps({
  modelValue: { type: [Number, String, null], default: null },
  label: { type: String, default: '' },
  clearable: { type: Boolean, default: false },
  dense: { type: Boolean, default: true },
  outlined: { type: Boolean, default: true },
  disable: { type: Boolean, default: false },
  /** Prefill option label when value is known but not in options yet */
  initialLabel: { type: String, default: '' },
})

const emit = defineEmits(['update:modelValue'])

const { t } = useI18n()
const artists = useArtistsStore()
const options = ref([])
const loading = ref(false)

function toOption(artist) {
  return { label: artist.name, value: artist.id }
}

function ensureSelectedOption() {
  if (props.modelValue == null) return
  const exists = options.value.some((o) => o.value === props.modelValue)
  if (!exists && props.initialLabel) {
    options.value = [
      { label: props.initialLabel, value: props.modelValue },
      ...options.value,
    ]
  }
}

async function onFilter(val, update, abort) {
  loading.value = true
  try {
    const results = await artists.search(val || '')
    update(() => {
      options.value = results.map(toOption)
      ensureSelectedOption()
    })
  } catch {
    abort()
  } finally {
    loading.value = false
  }
}

function onUpdate(value) {
  emit('update:modelValue', value)
}

watch(
  () => [props.modelValue, props.initialLabel],
  () => {
    ensureSelectedOption()
  },
  { immediate: true }
)
</script>
