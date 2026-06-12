<template>
  <main>
    <ClientOnly>
      <MapView />
    </ClientOnly>
  </main>
</template>

<script setup lang="ts">
import MapView from '~/components/MapView.vue'
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}
</style>
