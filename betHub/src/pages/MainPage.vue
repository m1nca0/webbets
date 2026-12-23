<script setup>
import { RouterLink } from 'vue-router';
</script>

<template>
    <div class="main-page">
        <h1>Добро пожаловать в BetHub</h1>
        <p>Тут ставки на спорт, но сначала надо зарегаться.</p>
        <RouterLink to="/login">Логин</RouterLink>
    </div>
</template>

<style scoped></style>
