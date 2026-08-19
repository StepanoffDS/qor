import { createApp } from "vue";
import { createRouter, createWebHistory } from "vue-router";
import { QueryClient, VueQueryPlugin } from "@tanstack/vue-query";
import { Quasar } from "quasar";

import "quasar/src/css/index.sass";
import "@quasar/extras/material-icons/material-icons.css";

import App from "./app/App.vue";
import { routes } from "./app/router";
import "./app/styles.css";

const router = createRouter({ history: createWebHistory(), routes });
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 5 * 60 * 1000,
      gcTime: 30 * 60 * 1000,
      refetchOnWindowFocus: false,
    },
  },
});

createApp(App)
  .use(Quasar, { plugins: {} })
  .use(router)
  .use(VueQueryPlugin, { queryClient })
  .mount("#app");
