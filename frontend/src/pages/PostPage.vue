<template>
  <div>
    <div v-if="loading">加载中...</div>
    <div v-else-if="post">
      <h2>{{ post.title }}</h2>
      <div class="post-meta">{{ post.created_at }}</div>
      <div class="post-content" v-html="html"></div>
    </div>
    <div v-else>未找到文章</div>
  </div>
</template>

<script>
import axios from "axios";
import MarkdownIt from "markdown-it";
import prism from "prismjs";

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
        // render
        this.html = md.render(this.post.content || "");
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
