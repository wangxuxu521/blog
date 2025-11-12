<template>
  <div>
    <h2>Blog</h2>
    <ul>
      <li v-for="p in posts" :key="p.id">
        <h3>{{ p.title }}</h3>
        <p>{{ p.content }}</p>
        <button @click="deletePost(p.id)">删除</button>
      </li>
    </ul>
  </div>
</template>

<script>
import axios from "axios";
export default {
  props: ["posts"],
  methods: {
    async deletePost(id) {
      await axios.delete(`http://localhost:8000/posts/${id}`);
      this.$emit("deleted");
    },
  },
};
</script>
