<template>
  <!-- <div class="agent-chat content-card"> -->
  <h3>问答助手</h3>
  <div class="agent-grid">
    <aside class="conv-list">
      <div class="conv-actions">
        <button class="btn-primary" @click="createConversation">
          新建会话
        </button>
      </div>
      <ul>
        <li
          v-for="c in conversations"
          :key="c.id"
          :class="{ active: c.id === selectedId }"
          @click="selectConversation(c.id)"
        >
          <div class="conv-title">{{ c.name }}</div>
          <div class="conv-meta">{{ formatDate(c.updatedAt) }}</div>
          <button
            class="btn-danger small"
            @click.stop="deleteConversation(c.id)"
          >
            删除
          </button>
        </li>
      </ul>
    </aside>

    <section class="chat-area">
      <div class="chat-window" ref="win">
        <div
          v-for="(m, i) in selectedMessages"
          :key="i"
          :class="['message', m.role]"
        >
          <div class="bubble">
            <div class="meta">{{ m.role === "user" ? "你" : "助手" }}</div>
            <div class="text" v-html="m.text"></div>
          </div>
        </div>
      </div>

      <div class="chat-input">
        <input
          v-model="userInput"
          @keydown.enter.prevent="send"
          :placeholder="
            selectedId ? '输入问题，按 Enter 发送' : '请选择或新建会话'
          "
          :disabled="!selectedId"
        />
        <button class="btn-primary" @click="send" :disabled="!selectedId">
          发送
        </button>
      </div>
    </section>
  </div>
  <!-- </div> -->
</template>

<script>
import api from "../api";

export default {
  name: "AgentChat",
  data() {
    return {
      conversations: [],
      selectedId: null,
      userInput: "",
      loading: false,
    };
  },
  methods: {
    formatDate(v) {
      try {
        if (!v) return "";
        const d = new Date(v);
        if (isNaN(d.getTime())) return String(v);
        return d.toLocaleString();
      } catch (e) {
        return String(v);
      }
    },
    loadConversations() {
      try {
        const raw = localStorage.getItem("agent_conversations");
        if (raw) this.conversations = JSON.parse(raw);
      } catch (e) {
        this.conversations = [];
      }
      if (!this.conversations.length) {
        // create a default conversation
        const id = this._genId();
        const conv = {
          id,
          name: "会话 1",
          messages: [
            {
              role: "agent",
              text: "你好，我是你的小助手。你可以问我关于博客或写作的问题。",
            },
          ],
          updatedAt: new Date().toISOString(),
        };
        this.conversations = [conv];
      }
      this.selectedId = this.conversations[0].id;
      this.saveConversations();
    },
    saveConversations() {
      try {
        localStorage.setItem(
          "agent_conversations",
          JSON.stringify(this.conversations)
        );
      } catch (e) {
        // ignore
      }
    },
    _genId() {
      return (
        Date.now().toString(36) + "-" + Math.random().toString(36).slice(2, 8)
      );
    },
    createConversation() {
      const id = this._genId();
      const name = `会话 ${this.conversations.length + 1}`;
      const conv = {
        id,
        name,
        messages: [
          {
            role: "agent",
            text: "你好，我是你的小助手。你可以问我关于博客或写作的问题。",
          },
        ],
        updatedAt: new Date().toISOString(),
      };
      this.conversations.unshift(conv);
      this.selectedId = id;
      this.saveConversations();
      this.$nextTick(this.scrollToBottom);
    },
    selectConversation(id) {
      this.selectedId = id;
      this.$nextTick(this.scrollToBottom);
    },
    deleteConversation(id) {
      if (!confirm("确认删除该会话？")) return;
      const ix = this.conversations.findIndex((c) => c.id === id);
      if (ix >= 0) this.conversations.splice(ix, 1);
      if (this.selectedId === id) {
        this.selectedId = this.conversations.length
          ? this.conversations[0].id
          : null;
      }
      this.saveConversations();
    },
    async send() {
      const text = (this.userInput || "").trim();
      if (!text || !this.selectedId) return;
      const conv = this.conversations.find((c) => c.id === this.selectedId);
      if (!conv) return;
      conv.messages.push({ role: "user", text });
      conv.updatedAt = new Date().toISOString();
      this.userInput = "";
      this.saveConversations();
      this.scrollToBottom();

      // Try calling backend agent API if available, fallback to simple echo response
      this.loading = true;
      try {
        let res;
        try {
          // Call the LLM backend endpoint. It returns { text: "..." }
          res = await api.post("/llm/generate", {
            prompt: text,
            max_tokens: 256,
            temperature: 0.2,
          });
        } catch (e) {
          res = null;
        }
        let reply = "";
        if (res && res.data && typeof res.data.text === "string") {
          reply = res.data.text;
        } else {
          // Fallback local reply when backend unavailable
          reply = `已收到：${this.escapeHtml(
            text
          )}。\n\n提示：后端不可用时显示本地回退。`;
        }
        conv.messages.push({ role: "agent", text: reply });
        conv.updatedAt = new Date().toISOString();
        this.saveConversations();
        this.$nextTick(this.scrollToBottom);
      } finally {
        this.loading = false;
      }
    },
    scrollToBottom() {
      const el = this.$refs.win;
      if (el) {
        el.scrollTop = el.scrollHeight;
      }
    },
    escapeHtml(s) {
      return String(s)
        .replace(/&/g, "&amp;")
        .replace(/</g, "&lt;")
        .replace(/>/g, "&gt;")
        .replace(/\n/g, "<br>");
    },
  },
  mounted() {
    this.loadConversations();
    console.log("AgentChat mounted, selectedId=", this.selectedId);
    this.$nextTick(this.scrollToBottom);
  },
  computed: {
    selectedMessages() {
      const conv = this.conversations.find((c) => c.id === this.selectedId);
      return conv ? conv.messages : [];
    },
    selectedConversation() {
      return this.conversations.find((c) => c.id === this.selectedId) || null;
    },
  },
};
</script>

<style scoped>
.agent-chat {
  display: flex;
  flex-direction: column;
  gap: 12px;
  max-width: 800px;
  margin: 0 auto;
}
.chat-window {
  background: var(--surface);
  border-radius: 10px;
  padding: 12px;
  max-height: 56vh;
  overflow: auto;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.message {
  display: flex;
}
.message .bubble {
  max-width: 80%;
  padding: 10px 12px;
  border-radius: 8px;
}
.message.user {
  justify-content: flex-end;
}
.message.user .bubble {
  background: linear-gradient(90deg, #e6f4ff, #dbeeff);
  color: var(--text);
  border-radius: 12px 12px 0 12px;
}
.message.agent .bubble {
  background: #fff;
  color: var(--text);
  border-radius: 12px 12px 12px 0;
  border: 1px solid rgba(0, 0, 0, 0.04);
}
.bubble .meta {
  font-size: 0.75rem;
  color: var(--muted);
  margin-bottom: 6px;
}
.bubble .text {
  white-space: pre-wrap;
  word-break: break-word;
}
.chat-input {
  display: flex;
  gap: 8px;
}
.chat-input input {
  flex: 1;
  padding: 10px 12px;
  border-radius: 8px;
  border: 1px solid rgba(0, 0, 0, 0.06);
}
/* layout for agent: left convo list, right chat area */
.agent-grid {
  display: grid;
  /* left column has a reasonable min and max, right column takes remaining space */
  grid-template-columns: minmax(220px, 320px) 1fr;
  gap: 16px;
  align-items: start;
}
.conv-list {
  background: var(--surface);
  padding: 12px;
  border-radius: 8px;
  max-height: 72vh;
  min-width: 220px;
  overflow: auto;
}
.conv-list ul {
  list-style: none;
  padding: 0;
  margin: 8px 0 0 0;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.conv-list li {
  padding: 8px;
  border-radius: 8px;
  display: flex;
  justify-content: space-between;
  align-items: center;
  gap: 8px;
  cursor: pointer;
}
.conv-list li .conv-title {
  flex: 1 1 auto;
  min-width: 0; /* allow text truncation */
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.conv-list li .conv-meta {
  margin-left: 8px;
  white-space: nowrap;
  color: var(--muted);
  font-size: 0.75rem;
}
.conv-list li.active {
  background: linear-gradient(
    90deg,
    rgba(236, 72, 153, 0.08),
    rgba(249, 115, 139, 0.06)
  );
}
.conv-title {
  font-weight: 600;
}
.conv-meta {
  font-size: 0.75rem;
  color: var(--muted);
}
.conv-actions {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.btn-danger.small {
  padding: 6px 8px;
  border-radius: 6px;
  font-size: 0.85rem;
}
.chat-area {
  display: flex;
  flex-direction: column;
  gap: 12px;
  min-width: 420px;
}
.chat-window {
  padding: 14px;
  min-height: 300px;
}

@media (max-width: 900px) {
  .agent-grid {
    grid-template-columns: 1fr;
  }
  .conv-list {
    max-height: 28vh;
    display: flex;
    overflow-x: auto;
    white-space: nowrap;
  }
  .conv-list ul {
    flex-direction: row;
  }
  .conv-list li {
    display: inline-flex;
    min-width: 140px;
  }
  .chat-area {
    min-width: auto;
  }
}
</style>
