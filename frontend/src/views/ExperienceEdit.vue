<script setup>
import { ref, onMounted, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { api } from '../api'

const router = useRouter()
const route = useRoute()
const props = defineProps({ id: String })

const isNew = computed(() => !props.id)

const form = ref({
  company: '', client: '', start_date: '', end_date: '', is_current: false,
  title: '', contract_type: 'freelance', sort_order: 0,
  notes: '',
  roles: [],
  context: { team_size: '', methodology: '', sector: '', description: '' },
  missions: [],
  techs: [],
  successes: [],
})

const newTech = ref('')
const newMission = ref('')
const saved = ref(false)

// --- Dictée vocale ---
const isListening = ref(false)
let recognition = null

function toggleDictation() {
  if (!('webkitSpeechRecognition' in window) && !('SpeechRecognition' in window)) {
    alert('Votre navigateur ne supporte pas la dictée vocale (utilisez Chrome ou Edge)')
    return
  }
  if (isListening.value) {
    recognition?.stop()
    return
  }
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition
  recognition = new SR()
  recognition.lang = 'fr-FR'
  recognition.continuous = true
  recognition.interimResults = true

  let lastFinal = ''

  recognition.onstart = () => { isListening.value = true }
  recognition.onend = () => { isListening.value = false }
  recognition.onerror = () => { isListening.value = false }

  recognition.onresult = (e) => {
    let interim = ''
    let final = ''
    for (let i = e.resultIndex; i < e.results.length; i++) {
      const t = e.results[i][0].transcript
      if (e.results[i].isFinal) final += t
      else interim += t
    }
    if (final) {
      // Ajoute au texte existant avec espace
      const sep = form.value.notes && !form.value.notes.endsWith(' ') ? ' ' : ''
      form.value.notes += sep + final.trim()
      lastFinal = final
    }
  }
  recognition.start()
}

const ROLE_TYPES = ['techlead', 'dev', 'sre', 'architect', 'scrum_master', 'po', 'devops', 'other']
const CONTRACT_TYPES = [
  { value: 'freelance', label: 'Freelance' },
  { value: 'cdi', label: 'CDI' },
  { value: 'cdd', label: 'CDD' },
  { value: 'stage', label: 'Stage' },
]
const TEAM_SIZES = [
  { value: 'solo', label: 'Solo' },
  { value: 'small', label: 'Petite (2-5)' },
  { value: 'medium', label: 'Moyenne (5-15)' },
  { value: 'large', label: 'Grande (15+)' },
]
const METHODOLOGIES = ['scrum', 'kanban', 'safe', 'waterfall', 'other']
const SECTORS = ['retail', 'finance', 'telecom', 'health', 'energy', 'tech', 'public', 'media', 'insurance', 'other']

onMounted(async () => {
  if (!isNew.value) {
    const data = await api.getExperience(props.id)
    form.value = {
      ...data,
      context: data.context || { team_size: '', methodology: '', sector: '', description: '' },
    }
  }
})

function toggleRole(type) {
  const idx = form.value.roles.findIndex(r => r.role_type === type)
  if (idx >= 0) {
    form.value.roles.splice(idx, 1)
  } else {
    form.value.roles.push({ role_type: type, is_primary: form.value.roles.length === 0 })
  }
}

function setPrimaryRole(type) {
  form.value.roles.forEach(r => r.is_primary = r.role_type === type)
}

function hasRole(type) {
  return form.value.roles.some(r => r.role_type === type)
}

function addTech() {
  const name = newTech.value.trim()
  if (!name || form.value.techs.some(t => t.name.toLowerCase() === name.toLowerCase())) return
  form.value.techs.push({ name })
  newTech.value = ''
}

function removeTech(idx) {
  form.value.techs.splice(idx, 1)
}

function addMission() {
  const desc = newMission.value.trim()
  if (!desc) return
  form.value.missions.push({ description: desc, sort_order: form.value.missions.length })
  newMission.value = ''
}

function removeMission(idx) {
  form.value.missions.splice(idx, 1)
}

function addSuccess() {
  form.value.successes.push({ description: '', impact: '', sort_order: form.value.successes.length })
}

function removeSuccess(idx) {
  form.value.successes.splice(idx, 1)
}

async function save() {
  const payload = { ...form.value }
  // Clean role ids for creation
  payload.roles = payload.roles.map(({ role_type, is_primary }) => ({ role_type, is_primary }))
  payload.missions = payload.missions.map(({ description, sort_order }) => ({ description, sort_order: sort_order || 0 }))
  payload.techs = payload.techs.map(({ name }) => ({ name }))
  payload.successes = payload.successes.map(({ description, impact, sort_order }) => ({ description, impact: impact || '', sort_order: sort_order || 0 }))
  if (payload.context) {
    const { team_size, methodology, sector, description } = payload.context
    payload.context = { team_size, methodology, sector, description }
  }

  if (isNew.value) {
    await api.createExperience(payload)
  } else {
    await api.updateExperience(props.id, payload)
  }
  saved.value = true
  setTimeout(() => router.push('/experiences'), 800)
}
</script>

<template>
  <div class="page-header">
    <h2 style="margin:0">{{ isNew ? 'Nouvelle experience' : 'Modifier experience' }}</h2>
    <button class="btn" @click="router.push('/experiences')">Retour</button>
  </div>

  <!-- Infos de base -->
  <div class="card">
    <div class="section-header"><h3>Informations generales</h3></div>
    <div class="form-grid">
      <div class="field">
        <label>Entreprise / ESN</label>
        <input v-model="form.company" placeholder="ex: Acme Corp" />
      </div>
      <div class="field">
        <label>Client final</label>
        <input v-model="form.client" placeholder="ex: Globex Industries" />
      </div>
      <div class="field full">
        <label>Intitule du poste</label>
        <input v-model="form.title" placeholder="ex: Techlead Java / VueJS / Keycloak" />
      </div>
      <div class="field">
        <label>Date de debut (YYYY-MM)</label>
        <input v-model="form.start_date" placeholder="2020-04" />
      </div>
      <div class="field">
        <label>Date de fin (YYYY-MM)</label>
        <input v-model="form.end_date" placeholder="2023-12" :disabled="form.is_current" />
      </div>
      <div class="field">
        <label>Type de contrat</label>
        <select v-model="form.contract_type">
          <option v-for="c in CONTRACT_TYPES" :key="c.value" :value="c.value">{{ c.label }}</option>
        </select>
      </div>
      <div class="field" style="justify-content:end">
        <label style="display:flex; align-items:center; gap:8px; cursor:pointer">
          <input type="checkbox" v-model="form.is_current" />
          Poste actuel
        </label>
      </div>
    </div>
  </div>

  <!-- Roles -->
  <div class="card">
    <div class="section-header"><h3>Roles</h3></div>
    <p style="font-size:13px; color:var(--text2); margin-bottom:12px">Selectionnez vos roles. Cliquez 2x pour definir le role principal.</p>
    <div class="tags">
      <span
        v-for="type in ROLE_TYPES"
        :key="type"
        class="tag"
        :style="{
          background: hasRole(type) ? 'rgba(108,92,231,0.3)' : '',
          borderColor: hasRole(type) ? 'var(--accent)' : '',
          cursor: 'pointer',
          fontWeight: form.roles.find(r => r.role_type === type && r.is_primary) ? '700' : '400',
        }"
        @click="toggleRole(type)"
        @dblclick="setPrimaryRole(type)"
      >
        {{ type }}
        <span v-if="form.roles.find(r => r.role_type === type && r.is_primary)" style="color:var(--orange); margin-left:2px">&#9733;</span>
      </span>
    </div>
  </div>

  <!-- Contexte -->
  <div class="card">
    <div class="section-header"><h3>Contexte de la mission</h3></div>
    <div class="form-grid">
      <div class="field">
        <label>Taille equipe</label>
        <select v-model="form.context.team_size">
          <option value="">--</option>
          <option v-for="s in TEAM_SIZES" :key="s.value" :value="s.value">{{ s.label }}</option>
        </select>
      </div>
      <div class="field">
        <label>Methodologie</label>
        <select v-model="form.context.methodology">
          <option value="">--</option>
          <option v-for="m in METHODOLOGIES" :key="m" :value="m">{{ m }}</option>
        </select>
      </div>
      <div class="field">
        <label>Secteur</label>
        <select v-model="form.context.sector">
          <option value="">--</option>
          <option v-for="s in SECTORS" :key="s" :value="s">{{ s }}</option>
        </select>
      </div>
      <div class="field full">
        <label>Description du contexte</label>
        <textarea v-model="form.context.description" rows="2" placeholder="Contexte de la mission, enjeux business..." />
      </div>
    </div>
  </div>

  <!-- Missions -->
  <div class="card">
    <div class="section-header"><h3>Missions</h3></div>
    <div class="item-list">
      <div v-for="(m, i) in form.missions" :key="i" class="item-row">
        <span class="item-content">{{ m.description }}</span>
        <button class="btn btn-sm btn-danger" @click="removeMission(i)">&times;</button>
      </div>
    </div>
    <div class="tag-input-wrap" style="margin-top:12px">
      <input v-model="newMission" placeholder="Decrire une mission..." @keyup.enter="addMission" />
      <button class="btn btn-sm" @click="addMission">+</button>
    </div>
  </div>

  <!-- Stack technique -->
  <div class="card">
    <div class="section-header"><h3>Stack technique</h3></div>
    <div class="tags">
      <span v-for="(t, i) in form.techs" :key="i" class="tag">
        {{ t.name }}
        <span class="remove" @click="removeTech(i)">&times;</span>
      </span>
    </div>
    <div class="tag-input-wrap">
      <input v-model="newTech" placeholder="Ajouter une techno..." @keyup.enter="addTech" />
      <button class="btn btn-sm" @click="addTech">+</button>
    </div>
  </div>

  <!-- Succes / realisations -->
  <div class="card">
    <div class="section-header">
      <h3>Succes / Realisations</h3>
      <button class="btn btn-sm" @click="addSuccess">+ Ajouter</button>
    </div>
    <div v-for="(s, i) in form.successes" :key="i" style="margin-bottom:12px">
      <div class="form-grid">
        <div class="field">
          <label>Realisation</label>
          <input v-model="s.description" placeholder="Qu'avez-vous livre/reussi ?" />
        </div>
        <div class="field" style="position:relative">
          <label>Impact</label>
          <div style="display:flex;gap:4px">
            <input v-model="s.impact" placeholder="Chiffres, resultats..." style="flex:1" />
            <button class="btn btn-sm btn-danger" @click="removeSuccess(i)">&times;</button>
          </div>
        </div>
      </div>
    </div>
    <div v-if="!form.successes.length" class="empty" style="padding:16px">
      Ajoutez vos reussites et leur impact mesurable
    </div>
  </div>

  <!-- Notes RAG -->
  <div class="card">
    <div class="section-header">
      <h3>Notes libres (RAG)</h3>
      <span style="font-size:11px; color:var(--text2); background:var(--surface2); padding:2px 8px; border-radius:4px;">non visible recruteur</span>
    </div>
    <p style="font-size:12px; color:var(--text2); margin-bottom:12px">Contexte, anecdotes, details techniques, relations avec l'equipe, difficultes rencontrees... tout ce qui peut enrichir le RAG.</p>
    <div class="field">
      <textarea v-model="form.notes" rows="8" placeholder="Raconte librement cette experience : ce qui s'est passe vraiment, les challenges techniques, les relations client, les decisions d'archi, ce que tu as appris..." style="font-size:13px; line-height:1.7" />
    </div>
    <div style="display:flex; align-items:center; gap:12px; margin-top:10px">
      <button
        class="btn"
        :class="isListening ? 'btn-primary' : ''"
        @click="toggleDictation"
        :style="isListening ? 'background:var(--red); border-color:var(--red); animation: pulse 1s infinite' : ''"
      >
        {{ isListening ? '⏹ Arreter la dictee' : '🎙 Dicter' }}
      </button>
      <span v-if="isListening" style="font-size:12px; color:var(--red)">● Enregistrement en cours... parlez en francais</span>
    </div>
  </div>

  <!-- Save -->
  <div class="btn-group" style="margin-bottom:40px">
    <button class="btn btn-primary" @click="save">Enregistrer l'experience</button>
    <button class="btn" @click="router.push('/experiences')">Annuler</button>
  </div>

  <div v-if="saved" class="toast">Experience enregistree</div>
</template>
