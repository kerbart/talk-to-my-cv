<script setup>
import { ref } from 'vue'
import { RouterLink, RouterView, useRouter } from 'vue-router'

const menuOpen = ref(false)
const router = useRouter()

router.afterEach(() => { menuOpen.value = false })
</script>

<template>
  <button class="menu-toggle" @click="menuOpen = !menuOpen" aria-label="Menu">
    <span :class="['hamburger', { open: menuOpen }]">
      <span></span><span></span><span></span>
    </span>
  </button>
  <div class="sidebar-overlay" v-if="menuOpen" @click="menuOpen = false"></div>
  <aside class="sidebar" :class="{ open: menuOpen }">
    <h1>CV Builder</h1>
    <nav>
      <RouterLink to="/profile">Profil</RouterLink>
      <RouterLink to="/skills">Competences</RouterLink>
      <RouterLink to="/education">Formation</RouterLink>
      <RouterLink to="/experiences">Experiences</RouterLink>
      <RouterLink to="/projects">Side Projects</RouterLink>
      <RouterLink to="/chat-logs">Chat Logs</RouterLink>
    </nav>
  </aside>
  <main class="main">
    <RouterView />
  </main>
</template>
