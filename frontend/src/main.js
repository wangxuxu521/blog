import { createApp } from "vue";
import App from "./App.vue";
import router from "./router";
import "prismjs/themes/prism.css";
import "./assets/styles.css";

const app = createApp(App);
app.use(router);
app.mount("#app");
