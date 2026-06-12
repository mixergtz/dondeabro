<template>
  <div ref="mapContainer" class="map-container" />
</template>

<script setup lang="ts">
import { onMounted, onUnmounted, ref } from 'vue'

const mapContainer = ref<HTMLElement | null>(null)
let map: unknown = null

onMounted(async () => {
  const maplibregl = (await import('maplibre-gl')).default
  map = new maplibregl.Map({
    container: mapContainer.value!,
    style: 'https://tiles.openfreemap.org/styles/liberty',
    center: [-75.5812, 6.2442], // Medellín — Valle de Aburrá
    zoom: 11,
  })
})

onUnmounted(() => {
  ;(map as { remove?: () => void } | null)?.remove?.()
})
</script>

<style scoped>
.map-container {
  width: 100%;
  height: 100vh;
}
</style>
