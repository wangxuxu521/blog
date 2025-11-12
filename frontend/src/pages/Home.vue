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
import axios from "axios";

export default {
  name: "Home",
  data() {
    return { posts: [] };
  },
  methods: {
    async fetch() {
      const res = await axios.get("http://localhost:8000/posts");
      this.posts = res.data;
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
