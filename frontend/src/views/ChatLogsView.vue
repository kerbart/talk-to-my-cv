<script setup>
import { ref, onMounted } from 'vue'
import { api } from '../api.js'

const sessions = ref([])
const selected = ref(null)
const detail = ref(null)
const loading = ref(true)

async function load() {
  loading.value = true
  sessions.value = await api.getChatSessions()
  loading.value = false
}

async function openSession(s) {
  selected.value = s.id
  detail.value = await api.getChatSession(s.id)
}

async function deleteSession(id) {
  if (!confirm('Supprimer cette conversation ?')) return
  await api.deleteChatSession(id)
  if (selected.value === id) {
    selected.value = null
    detail.value = null
  }
  await load()
}

function fmtDate(d) {
  if (!d) return ''
  return new Date(d + 'Z').toLocaleString('fr-FR', {
    day: '2-digit', month: '2-digit', year: 'numeric',
    hour: '2-digit', minute: '2-digit',
  })
}

function shortUa(ua) {
  if (!ua) return '—'
  if (ua.includes('Mobile')) return '📱 Mobile'
  if (ua.includes('Chrome')) return 'Chrome'
  if (ua.includes('Firefox')) return 'Firefox'
  if (ua.includes('Safari')) return 'Safari'
  return ua.slice(0, 30)
}

onMounted(load)
</script>

<template>
  <div class="chat-logs">
    <h2>Chat Logs</h2>

    <div v-if="loading" class="empty">Chargement…</div>

    <div v-else-if="!sessions.length" class="empty">Aucune conversation enregistrée.</div>

    <div v-else class="layout">
      <div class="session-list">
        <div
          v-for="s in sessions"
          :key="s.id"
          :class="['session-row', { active: selected === s.id }]"
          @click="openSession(s)"
        >
          <div class="session-meta">
            <span class="session-ip">{{ s.ip || '—' }}</span>
            <span class="session-ua">{{ shortUa(s.user_agent) }}</span>
          </div>
          <div class="session-info">
            <span class="session-count">{{ s.message_count }} msg</span>
            <span class="session-date">{{ fmtDate(s.last_msg_at) }}</span>
          </div>
          <button class="btn-del" @click.stop="deleteSession(s.id)" title="Supprimer">&times;</button>
        </div>
      </div>

      <div class="session-detail" v-if="detail">
        <div class="detail-header">
          <span>IP: {{ detail.session.ip }}</span>
          <span>{{ fmtDate(detail.session.started_at) }}</span>
        </div>
        <div class="messages">
          <div
            v-for="(m, i) in detail.messages"
            :key="i"
            :class="['msg', m.role]"
          >
            <div class="msg-role">{{ m.role === 'user' ? '👤 Visiteur' : '🤖 IA' }}</div>
            <div class="msg-content">{{ m.content }}</div>
            <div class="msg-time">{{ fmtDate(m.created_at) }}</div>
          </div>
        </div>
      </div>

      <div class="session-detail empty-detail" v-else>
        Sélectionne une conversation
      </div>
    </div>
  </div>
</template>

<style scoped>
.chat-logs h2 { margin-bottom: 16px; }
.empty { color: var(--text2); font-style: italic; padding: 24px 0; }
.layout { display: grid; grid-template-columns: 320px 1fr; gap: 16px; }

.session-list { max-height: 70vh; overflow-y: auto; border: 1px solid var(--border); border-radius: var(--radius); }
.session-row {
  padding: 10px 12px;
  border-bottom: 1px solid var(--border);
  cursor: pointer;
  display: flex;
  align-items: center;
  gap: 8px;
  transition: background 0.15s;
  position: relative;
}
.session-row:hover { background: var(--surface2); }
.session-row.active { background: var(--surface2); border-left: 3px solid var(--accent); }
.session-meta { flex: 1; }
.session-ip { font-weight: 600; font-size: 0.85rem; display: block; color: var(--text); }
.session-ua { font-size: 0.72rem; color: var(--text2); }
.session-info { text-align: right; }
.session-count { font-size: 0.75rem; font-weight: 600; display: block; color: var(--text); }
.session-date { font-size: 0.7rem; color: var(--text2); }
.btn-del {
  position: absolute;
  right: 6px; top: 6px;
  background: none; border: none;
  color: var(--text2); cursor: pointer; font-size: 1.1rem;
}
.btn-del:hover { color: var(--red); }

.session-detail { border: 1px solid var(--border); border-radius: var(--radius); padding: 16px; max-height: 70vh; overflow-y: auto; }
.empty-detail { display: flex; align-items: center; justify-content: center; color: var(--text2); }
.detail-header {
  display: flex; justify-content: space-between;
  font-size: 0.75rem; color: var(--text2);
  padding-bottom: 12px; margin-bottom: 12px;
  border-bottom: 1px solid var(--border);
}

.messages { display: flex; flex-direction: column; gap: 12px; }
.msg { padding: 10px 14px; border-radius: 8px; }
.msg.user { background: var(--surface2); color: var(--text); }
.msg.user .msg-role { color: var(--accent2); }
.msg.user .msg-time { color: var(--text2); }
.msg.assistant { background: var(--surface); border: 1px solid var(--border); color: var(--text); }
.msg-role { font-size: 0.7rem; font-weight: 700; color: var(--text2); margin-bottom: 4px; text-transform: uppercase; letter-spacing: 0.5px; }
.msg-content { font-size: 0.88rem; line-height: 1.6; white-space: pre-wrap; color: inherit; }
.msg-time { font-size: 0.65rem; color: var(--text2); margin-top: 4px; }

@media (max-width: 768px) {
  .layout { grid-template-columns: 1fr; }
  .session-list { max-height: 40vh; }
  .session-detail { max-height: none; }
  .detail-header { flex-direction: column; gap: 4px; }
  .msg { padding: 8px 10px; }
  .msg-content { font-size: 0.82rem; }
}
</style>
