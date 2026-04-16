import { createRouter, createWebHistory } from 'vue-router'
import ProfileView from './views/ProfileView.vue'
import SkillsView from './views/SkillsView.vue'
import EducationView from './views/EducationView.vue'
import ExperiencesView from './views/ExperiencesView.vue'
import ExperienceEdit from './views/ExperienceEdit.vue'
import ProjectsView from './views/ProjectsView.vue'
import ChatLogsView from './views/ChatLogsView.vue'

export default createRouter({
  history: createWebHistory('/admin/'),
  routes: [
    { path: '/', redirect: '/profile' },
    { path: '/profile', component: ProfileView },
    { path: '/skills', component: SkillsView },
    { path: '/education', component: EducationView },
    { path: '/experiences', component: ExperiencesView },
    { path: '/experiences/new', component: ExperienceEdit },
    { path: '/experiences/:id', component: ExperienceEdit, props: true },
    { path: '/projects', component: ProjectsView },
    { path: '/chat-logs', component: ChatLogsView },
  ],
})
