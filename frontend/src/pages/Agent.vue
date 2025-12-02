<template>
  <div>
    <agent-chat />
  </div>
</template>

<script>
import AgentChat from "../components/AgentChat.vue";

export default {
  name: "AgentPage",
  components: { AgentChat },
};
</script>

<style>
/* page-level spacing */
.agent-page {
  padding: 12px;
}
</style>
