<template>
  <div>
    <h2>Blog</h2>
    <ul class="post-list">
      <li v-for="p in posts" :key="p.id">
        <h3>
          <router-link :to="`/post/${p.slug}`">{{ p.title }}</router-link>
        </h3>
        <p>{{ excerpt(p.content) }}</p>
      </li>
    </ul>
  </div>
</template>

<script>
import axios from "../api";

export default {
  name: "Home",
  data() {
    return { posts: [] };
  },
  methods: {
    async fetch() {
      const res = await axios.get("/posts");
      this.posts = res.data;
    },
    async onDelete(id) {
      if (!confirm("确定要删除这篇文章吗？此操作不可恢复。")) return;
      try {
        await axios.delete(`/posts/${id}`);
        // refresh list
        this.fetch();
      } catch (e) {
        alert("删除失败");
      }
    },
    excerpt(md) {
      if (!md) return "";
      return (
        md.replace(/\n/g, " ").slice(0, 160) + (md.length > 160 ? "..." : "")
      );
    },
  },
  mounted() {
    this.fetch();
  },
};
</script>
