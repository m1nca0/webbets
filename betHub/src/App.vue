<script setup>
import { RouterLink } from 'vue-router';
import NavBar from '@/components/NavBar.vue'
</script>

<template>
  <div class="container">
    <nav-bar/>
  </div>

  <div class="container">
    <router-view />
  </div>
</template>

<style scoped></style>
