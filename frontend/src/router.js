import { createRouter, createWebHistory } from "vue-router";
import Home from "./pages/Home.vue";
import PostPage from "./pages/PostPage.vue";
import NewPost from "./pages/NewPost.vue";

const routes = [
  { path: "/", component: Home },
  { path: "/post/:slug", component: PostPage, props: true },
  { path: "/new", component: NewPost },
];

const router = createRouter({
  history: createWebHistory(),
  routes,
});

export default router;
