<template>
  <div>
    <div v-if="loading">加载中...</div>
    <div v-else-if="post">
      <div
        style="
          display: flex;
          justify-content: space-between;
          align-items: center;
        "
      >
        <div>
          <h2>{{ post.title }}</h2>
          <div class="post-meta">{{ post.created_at }}</div>
        </div>
        <div style="display: flex; gap: 8px; align-items: center">
          <router-link to="/" @click="deletePost" class="btn-secondary"
            >删除</router-link
          >
          <router-link to="/" class="btn-secondary">返回</router-link>
        </div>
      </div>
      <div class="post-content" v-html="html"></div>
    </div>
    <div v-else>未找到Blog</div>
  </div>
</template>

<script>
import axios from "../api";
import MarkdownIt from "markdown-it";
import prism from "prismjs";
import createDOMPurify from "dompurify";

export default {
  name: "PostPage",
  props: ["slug"],
  data() {
    return { post: null, html: "", loading: true };
  },
  methods: {
    async fetch() {
      try {
        const res = await axios.get(`/posts/slug/${this.$route.params.slug}`);
        this.post = res.data;
        const md = new MarkdownIt({ html: true, linkify: true });
        // render markdown to HTML
        const raw = md.render(this.post.content || "");

        // create a DOMPurify instance bound to window
        const DOMPurify = createDOMPurify(window);

        // allow iframe tag and some common attributes used by video players
        DOMPurify.setConfig({
          ADD_TAGS: ["iframe"],
          ADD_ATTR: [
            "allow",
            "allowfullscreen",
            "frameborder",
            "scrolling",
            "referrerpolicy",
            "width",
            "height",
            "loading",
            "sandbox",
            "src",
          ],
        });

        // whitelist iframe hosts (只允许受信任的嵌入来源)
        const allowedIframeHosts = [
          "player.bilibili.com",
          "www.bilibili.com",
          "bilibili.com",
          "player.youku.com",
          "www.youtube.com",
          "youtube.com",
        ];

        // hook to remove iframe nodes not matching the whitelist
        DOMPurify.addHook("uponSanitizeElement", (node, data) => {
          if (node.tagName && node.tagName.toLowerCase() === "iframe") {
            const src = node.getAttribute("src") || "";
            try {
              const url = new URL(src, window.location.href);
              const host = url.hostname.toLowerCase();
              const ok = allowedIframeHosts.some(
                (a) => host === a || host.endsWith("." + a)
              );
              if (!ok) {
                // remove the node entirely
                if (node.parentNode) node.parentNode.removeChild(node);
              } else {
                // ensure some safe attributes are present
                node.setAttribute("referrerpolicy", "no-referrer");
                node.setAttribute("loading", "lazy");
              }
            } catch (e) {
              if (node.parentNode) node.parentNode.removeChild(node);
            }
          }
        });

        // sanitize the rendered HTML (this will remove disallowed tags/attrs and any non-whitelisted iframes)
        this.html = DOMPurify.sanitize(raw);
        this.$nextTick(() => {
          try {
            prism.highlightAll();
          } catch (e) {
            /* ignore */
          }
        });
      } catch (e) {
        this.post = null;
      } finally {
        this.loading = false;
      }
    },
    async deletePost() {
      if (!this.post) return;
      if (!confirm("确认删除该文章吗？此操作不可恢复。")) return;
      try {
        await axios.delete(`/posts/${this.post.id}`);
        // navigate home after delete
        this.$router.push("/");
      } catch (e) {
        alert("删除失败");
      }
    },
  },
  mounted() {
    this.fetch();
  },
  watch: {
    "$route.params.slug"() {
      this.fetch();
    },
  },
};
</script>
