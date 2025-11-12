<template>
  <div>
    <div v-if="loading">加载中...</div>
    <div v-else-if="post">
      <h2>{{ post.title }}</h2>
      <div class="post-meta">{{ post.created_at }}</div>
      <div class="post-content" v-html="html"></div>
    </div>
    <div v-else>未找到Blog</div>
  </div>
</template>

<script>
import axios from "axios";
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
        const res = await axios.get(
          `http://localhost:8000/posts/slug/${this.$route.params.slug}`
        );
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
