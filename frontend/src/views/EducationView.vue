<script setup>
import { ref, onMounted } from 'vue'
import { api } from '../api'

const items = ref([])
const editing = ref(null)
const form = ref({ institution: '', degree: '', field: '', start_year: null, end_year: null, description: '' })

onMounted(load)

async function load() {
  items.value = await api.getEducation()
}

function startNew() {
  editing.value = 'new'
  form.value = { institution: '', degree: '', field: '', start_year: null, end_year: null, description: '', sort_order: items.value.length }
}

function startEdit(item) {
  editing.value = item.id
  form.value = { ...item }
}

function cancel() {
  editing.value = null
}

async function save() {
  if (editing.value === 'new') {
    await api.createEducation(form.value)
  } else {
    await api.updateEducation(editing.value, form.value)
  }
  editing.value = null
  await load()
}

async function remove(id) {
  await api.deleteEducation(id)
  await load()
}
</script>

<template>
  <h2>Formation</h2>

  <div v-if="editing" class="card">
    <div class="form-grid">
      <div class="field full">
        <label>Etablissement</label>
        <input v-model="form.institution" placeholder="ex: MIT" />
      </div>
      <div class="field">
        <label>Diplome</label>
        <input v-model="form.degree" placeholder="ex: Diplome d'ingenieur" />
      </div>
      <div class="field">
        <label>Specialite</label>
        <input v-model="form.field" placeholder="ex: Web et multimedia" />
      </div>
      <div class="field">
        <label>Annee debut</label>
        <input v-model.number="form.start_year" type="number" />
      </div>
      <div class="field">
        <label>Annee fin</label>
        <input v-model.number="form.end_year" type="number" />
      </div>
      <div class="field full">
        <label>Description</label>
        <textarea v-model="form.description" rows="2" />
      </div>
    </div>
    <div class="btn-group">
      <button class="btn btn-primary" @click="save">Enregistrer</button>
      <button class="btn" @click="cancel">Annuler</button>
    </div>
  </div>

  <div v-for="item in items" :key="item.id" class="card">
    <div class="card-header">
      <div>
        <h3>{{ item.institution }}</h3>
        <div style="color: var(--text2); font-size: 13px;">
          {{ item.degree }} {{ item.field ? '- ' + item.field : '' }}
          <span v-if="item.start_year"> | {{ item.start_year }}{{ item.end_year ? ' - ' + item.end_year : '' }}</span>
        </div>
      </div>
      <div style="display:flex;gap:4px">
        <button class="btn btn-sm" @click="startEdit(item)">Modifier</button>
        <button class="btn btn-sm btn-danger" @click="remove(item.id)">Suppr</button>
      </div>
    </div>
    <p v-if="item.description" style="font-size:14px; color: var(--text2);">{{ item.description }}</p>
  </div>

  <div v-if="!editing" class="btn-group">
    <button class="btn btn-primary" @click="startNew">+ Ajouter une formation</button>
  </div>

  <div v-if="!items.length && !editing" class="empty">Aucune formation ajoutee</div>
</template>
