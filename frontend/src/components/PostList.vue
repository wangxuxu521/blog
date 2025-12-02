<template>
  <div>
    <h2>Blog</h2>
    <ul class="post-list">
      <li v-for="p in posts" :key="p.id">
        <h3>{{ p.title }}</h3>
        <p>{{ p.content }}</p>
      </li>
    </ul>
  </div>
</template>

<script>
import axios from "../api";
export default {
  props: ["posts"],
  methods: {},
};
</script>
