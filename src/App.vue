<template>
  <div class="app-scroll-container" @scroll="onScroll">
    <RouterView />
  </div>
  <AnnotationOverlay />
</template>

<script setup lang="ts">
import { ref, provide } from 'vue'
import AnnotationOverlay from '@/components/Annotation/AnnotationOverlay.vue'

const scrollY = ref(0)
provide('scrollY', scrollY)

function onScroll(e: Event) {
  scrollY.value = (e.target as HTMLElement).scrollTop
}
</script>

<style>
.app-scroll-container {
  height: 100vh;
  overflow-y: auto;
}
</style>
