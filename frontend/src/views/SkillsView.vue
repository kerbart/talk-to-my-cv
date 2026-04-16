<script setup>
import { ref, onMounted } from 'vue'
import { api } from '../api'

const categories = ref([])
const newCatName = ref('')
const newSkills = ref({})
const saved = ref(false)

onMounted(load)

async function load() {
  categories.value = await api.getSkillCategories()
}

async function addCategory() {
  if (!newCatName.value.trim()) return
  await api.createSkillCategory({ name: newCatName.value.trim(), sort_order: categories.value.length })
  newCatName.value = ''
  await load()
}

async function deleteCategory(id) {
  await api.deleteSkillCategory(id)
  await load()
}

async function addSkill(catId) {
  const name = (newSkills.value[catId] || '').trim()
  if (!name) return
  await api.createSkill(catId, { name, level: 'confirmed' })
  newSkills.value[catId] = ''
  await load()
}

async function deleteSkill(id) {
  await api.deleteSkill(id)
  await load()
}

async function cycleLevel(skill) {
  const levels = ['beginner', 'confirmed', 'expert']
  const next = levels[(levels.indexOf(skill.level) + 1) % levels.length]
  await api.updateSkill(skill.id, { ...skill, level: next })
  await load()
}

function levelLabel(l) {
  return { beginner: 'Junior', confirmed: 'Confirme', expert: 'Expert' }[l] || l
}
</script>

<template>
  <h2>Competences</h2>

  <div v-for="cat in categories" :key="cat.id" class="card">
    <div class="card-header">
      <h3>{{ cat.name }}</h3>
      <button class="btn btn-sm btn-danger" @click="deleteCategory(cat.id)">Supprimer</button>
    </div>

    <div class="tags">
      <span v-for="s in cat.skills" :key="s.id" class="tag" @click="cycleLevel(s)" style="cursor:pointer">
        {{ s.name }}
        <span class="badge badge-tech" style="margin-left:4px">{{ levelLabel(s.level) }}</span>
        <span class="remove" @click.stop="deleteSkill(s.id)">&times;</span>
      </span>
    </div>

    <div class="tag-input-wrap">
      <input
        v-model="newSkills[cat.id]"
        placeholder="Ajouter une competence..."
        @keyup.enter="addSkill(cat.id)"
      />
      <button class="btn btn-sm" @click="addSkill(cat.id)">+</button>
    </div>
  </div>

  <div class="card">
    <div class="form-grid" style="grid-template-columns: 1fr auto; align-items: end;">
      <div class="field">
        <label>Nouvelle categorie</label>
        <input v-model="newCatName" placeholder="ex: Backend, Frontend, DevOps..." @keyup.enter="addCategory" />
      </div>
      <button class="btn btn-primary" @click="addCategory">Ajouter</button>
    </div>
  </div>
</template>
