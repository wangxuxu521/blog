<template>
  <div>
    <h2>发布Blog</h2>
    <PostForm @created="onCreated" />
  </div>
</template>

<script>
import PostForm from "../components/PostForm.vue";

export default {
  name: "NewPost",
  components: { PostForm },
  methods: {
    onCreated(post) {
      // if created post returned, navigate to its detail page
      if (post && post.slug) {
        this.$router.push(`/post/${post.slug}`);
      } else {
        this.$router.push("/");
      }
    },
  },
};
</script>
