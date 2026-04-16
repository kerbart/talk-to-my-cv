<script setup>
import { ref, onMounted } from 'vue'
import { api } from '../api'

const form = ref({
  first_name: '', last_name: '', title: '', tagline: '',
  email: '', phone: '', location: '',
  linkedin: '', github: '', website: '', photo_url: '',
})
const saved = ref(false)

onMounted(async () => {
  const data = await api.getProfile()
  Object.assign(form.value, data)
})

async function save() {
  await api.updateProfile(form.value)
  saved.value = true
  setTimeout(() => saved.value = false, 2000)
}
</script>

<template>
  <h2>Profil</h2>
  <div class="card">
    <div v-if="form.photo_url" class="profile-preview">
      <img :src="form.photo_url" style="width:80px; height:80px; border-radius:50%; object-fit:cover; border:2px solid var(--accent)" />
      <div>
        <div style="font-size:18px; font-weight:700">{{ form.first_name }} {{ form.last_name }}</div>
        <div style="color:var(--text2); font-size:13px">{{ form.title }}</div>
      </div>
    </div>
    <div class="form-grid">
      <div class="field">
        <label>Prenom</label>
        <input v-model="form.first_name" />
      </div>
      <div class="field">
        <label>Nom</label>
        <input v-model="form.last_name" />
      </div>
      <div class="field full">
        <label>Titre</label>
        <input v-model="form.title" placeholder="ex: Techlead / Software Architect" />
      </div>
      <div class="field full">
        <label>Accroche</label>
        <textarea v-model="form.tagline" rows="2" placeholder="Votre pitch en 2 lignes..." />
      </div>
      <div class="field">
        <label>Email</label>
        <input v-model="form.email" type="email" />
      </div>
      <div class="field">
        <label>Telephone</label>
        <input v-model="form.phone" />
      </div>
      <div class="field">
        <label>Localisation</label>
        <input v-model="form.location" placeholder="Paris, France" />
      </div>
      <div class="field">
        <label>LinkedIn</label>
        <input v-model="form.linkedin" />
      </div>
      <div class="field">
        <label>GitHub</label>
        <input v-model="form.github" />
      </div>
      <div class="field">
        <label>Site web</label>
        <input v-model="form.website" />
      </div>
      <div class="field full">
        <label>Photo (URL)</label>
        <input v-model="form.photo_url" placeholder="https://..." />
      </div>
    </div>
    <div class="btn-group">
      <button class="btn btn-primary" @click="save">Enregistrer</button>
    </div>
  </div>
  <div v-if="saved" class="toast">Profil enregistre</div>
</template>
