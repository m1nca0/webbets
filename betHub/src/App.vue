<script setup>
import { RouterLink } from 'vue-router';
</script>

<template>
  <div class="container">
    <nav class="navbar navbar-expand-lg navbar-light bg-light">
      <a class="navbar-brand" href="#">BetHub</a>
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
      <div class="collapse navbar-collapse justify-content-between" id="navbarNavDropdown">
        <ul class="navbar-nav">
          <li class="nav-item active">
            <RouterLink class="nav-link" to="/">Виды спорта</RouterLink>
          </li>
          <li class="nav-item">
            <RouterLink class="nav-link" to="/bet">Ставки</RouterLink>
          </li>
          <li class="nav-item">
            <RouterLink class="nav-link" to="/outcome">Исходы</RouterLink>
          </li>
          <li class="nav-item">
            <RouterLink class="nav-link" to="/event">События</RouterLink>
          </li>
          <li class="nav-item">
            <RouterLink class="nav-link" to="/team">Команды</RouterLink>
          </li>
          <li class="nav-item">
            <RouterLink class="nav-link" to="/tournamet">Турниры</RouterLink>
          </li>
        </ul>
        <ul class="navbar-nav">
          <li class="nav-item dropdown">
            <a class="nav-link dropdown-toggle" href="#" role="button" data-bs-toggle="dropdown" aria-expanded="false">
              Пользователь
            </a>
            <ul class="dropdown-menu">
              <li><a class="dropdown-item" href="/admin">Админка</a></li>
            </ul>
          </li>
        </ul>
      </div>
    </nav>
  </div>

  <div class="container">
    <router-view />
  </div>
</template>

<style scoped></style>
