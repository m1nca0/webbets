<script setup>
import useProfileStore from "@/stores/profileStore";
import { storeToRefs } from "pinia";
import { useRouter } from "vue-router";

const profileStore = useProfileStore();
const { isAuthenticated, isSuperuser, userName } = storeToRefs(profileStore);

const router = useRouter();

async function onLogoutButtonClick() {
  await profileStore.logout();
  await router.push("/login");
}
</script>

<template>
  <nav class="navbar navbar-expand-lg navbar-light bg-light">
    <router-link class="navbar-brand" to="/bet">BetHub</router-link>
    <button
      class="navbar-toggler"
      type="button"
      data-toggle="collapse"
      data-target="#navbarNavDropdown"
      aria-controls="navbarNavDropdown"
      aria-expanded="false"
      aria-label="Toggle navigation"
    >
      <span class="navbar-toggler-icon"></span>
    </button>
    <div
      class="collapse navbar-collapse justify-content-between"
      id="navbarNavDropdown"
    >
      <ul class="navbar-nav">
        <li class="nav-item active">
          <router-link class="nav-link" to="/bet">Ставки</router-link>
        </li>
        <li v-if="isSuperuser" class="nav-item">
          <router-link class="nav-link" to="/sport">Виды спорта</router-link>
        </li>
        <li class="nav-item">
          <router-link class="nav-link" to="/outcome">Исходы</router-link>
        </li>
        <li class="nav-item">
          <router-link class="nav-link" to="/event">События</router-link>
        </li>
        <li v-if="isSuperuser" class="nav-item">
          <router-link class="nav-link" to="/team">Команды</router-link>
        </li>
        <li v-if="isSuperuser" class="nav-item">
          <router-link class="nav-link" to="/tournamet">Турниры</router-link>
        </li>
        <li class="nav-item">
          <router-link class="nav-link" to="/totp">TOTP</router-link>
        </li>
        <li class="nav-item">
          <a class="nav-link" href="/admin">Admin</a>
        </li>
      </ul>
      <div role="search">
        Авторизован: {{ userName }}
        <button
          v-if="isAuthenticated"
          class="btn btn-outline-success"
          @click="onLogoutButtonClick"
        >
          Выйти
        </button>
        <router-link v-else to="/login" class="btn btn-outline-success">
          Войти
        </router-link>
      </div>
    </div>
  </nav>
</template>
