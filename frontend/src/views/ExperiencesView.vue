<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { api } from '../api'

const router = useRouter()
const experiences = ref([])

onMounted(load)

async function load() {
  experiences.value = await api.getExperiences()
}

function formatDate(d) {
  if (!d) return "Aujourd'hui"
  const [y, m] = d.split('-')
  const months = ['', 'Jan', 'Fev', 'Mar', 'Avr', 'Mai', 'Jun', 'Jul', 'Aou', 'Sep', 'Oct', 'Nov', 'Dec']
  return `${months[+m]} ${y}`
}

async function remove(id) {
  if (!confirm('Supprimer cette experience ?')) return
  await api.deleteExperience(id)
  await load()
}
</script>

<template>
  <div class="page-header">
    <h2 style="margin:0">Experiences</h2>
    <button class="btn btn-primary" @click="router.push('/experiences/new')">+ Nouvelle</button>
  </div>

  <div v-for="exp in experiences" :key="exp.id" class="card exp-card" @click="router.push(`/experiences/${exp.id}`)">
    <div class="exp-title">
      <div>
        <h3>{{ exp.company }}<span v-if="exp.client" style="color:var(--text2); font-weight:400"> / {{ exp.client }}</span></h3>
        <div class="exp-subtitle">{{ exp.title }}</div>
      </div>
      <div class="exp-actions">
        <span class="exp-dates">{{ formatDate(exp.start_date) }} - {{ exp.is_current ? "Aujourd'hui" : formatDate(exp.end_date) }}</span>
        <button class="btn btn-sm btn-danger" @click.stop="remove(exp.id)">Suppr</button>
      </div>
    </div>

    <div class="exp-meta">
      <span v-for="r in exp.roles" :key="r.id" class="badge badge-role">{{ r.role_type }}</span>
      <span v-if="exp.context" class="badge badge-context">{{ exp.context.team_size }}</span>
      <span v-if="exp.context?.methodology" class="badge badge-context">{{ exp.context.methodology }}</span>
      <span v-for="t in exp.techs.slice(0, 8)" :key="t.id" class="badge badge-tech">{{ t.name }}</span>
      <span v-if="exp.techs.length > 8" class="badge badge-tech">+{{ exp.techs.length - 8 }}</span>
    </div>

    <div v-if="exp.successes.length" style="margin-top:10px">
      <div v-for="s in exp.successes" :key="s.id" style="font-size:13px; color:var(--green); margin-top:2px;">
        &#10003; {{ s.description }}
      </div>
    </div>
  </div>

  <div v-if="!experiences.length" class="empty">
    Aucune experience ajoutee. Commencez par la plus recente.
  </div>
</template>
