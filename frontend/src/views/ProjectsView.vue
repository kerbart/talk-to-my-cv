<script setup>
import { ref, onMounted } from 'vue'
import { api } from '../api'

const projects = ref([])

onMounted(load)

async function load() {
  projects.value = await api.getProjects()
}

async function remove(id) {
  if (!confirm('Supprimer ce projet ?')) return
  await api.deleteProject(id)
  await load()
}

const categoryLabels = {
  side_project: 'Side Project',
  open_source: 'Open Source',
  infra: 'Infrastructure',
  homelab: 'Homelab',
}

const statusLabels = {
  active: 'Actif',
  archived: 'Archive',
  wip: 'En cours',
}
</script>

<template>
  <h2>Side Projects</h2>

  <div v-for="p in projects" :key="p.id" class="card">
    <div class="exp-title">
      <div>
        <h3>{{ p.name }}</h3>
        <div class="exp-subtitle">{{ p.tagline }}</div>
      </div>
      <div class="exp-actions">
        <span class="badge badge-role">{{ categoryLabels[p.category] || p.category }}</span>
        <span class="badge" :class="p.status === 'active' ? 'badge-tech' : 'badge-context'">
          {{ statusLabels[p.status] || p.status }}
        </span>
        <button class="btn btn-sm btn-danger" @click="remove(p.id)">Suppr</button>
      </div>
    </div>

    <p v-if="p.description" style="font-size:13px; color:var(--text2); margin-top:8px; line-height:1.5">
      {{ p.description }}
    </p>

    <div style="margin-top:8px; display:flex; gap:12px; flex-wrap:wrap">
      <a v-if="p.url" :href="p.url" target="_blank" style="font-size:12px; color:var(--accent2)">{{ p.url }}</a>
      <a v-if="p.github_url" :href="p.github_url" target="_blank" style="font-size:12px; color:var(--accent2)">{{ p.github_url }}</a>
    </div>

    <div class="exp-meta" style="margin-top:10px">
      <span v-for="t in p.techs" :key="t.id" class="badge badge-tech">{{ t.name }}</span>
    </div>

    <div v-if="p.features.length" style="margin-top:10px">
      <div v-for="f in p.features" :key="f.id" style="font-size:13px; color:var(--green); margin-top:2px;">
        &#10003; {{ f.description }}
      </div>
    </div>
  </div>

  <div v-if="!projects.length" class="empty">Aucun projet ajoute</div>
</template>
