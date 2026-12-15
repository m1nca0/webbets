<script setup>
import useProfileStore from '@/stores/profileStore';

import axios from 'axios';
import { ref } from 'vue';
import { useRouter } from 'vue-router'

const router = useRouter();

const profileStore = useProfileStore();

const username = ref('');
const password = ref('');
const errorMessage = ref('');

async function onLoginClick() {
    errorMessage.value = '';

    try {
        await profileStore.login(username.value, password.value);
        router.push('/bet'); 

    } catch (error) {
        if (axios.isAxiosError(error) && error.response?.status === 403) {
            const responseData = error.response.data;
            if (
                typeof responseData === 'object'
                && responseData !== null
                && 'success' in responseData
                && responseData.success === false
            ) {
                errorMessage.value = 'Неверный логин или пароль.';
                return;
            }
        }

        errorMessage.value = 'Не удалось выполнить вход. Проверьте подключение и попробуйте снова.';
        console.error('Login request failed', error);
    }
}

</script>


<template>
    <div class="d-flex justify-content-center p-4">
        <form style="width: 350px" @submit.prevent.stop="onLoginClick">
            <div class="mb-3">
                <label class="form-label">Логин</label>
                <input v-model="username" required type="text" class="form-control" >
            </div>
            <div class="mb-3">
                <label class="form-label">Пароль</label>
                <input v-model="password" required type="password" class="form-control">
            </div>
            <div v-if="errorMessage" class="alert alert-danger" role="alert">
                {{ errorMessage }}
            </div>
            <button class="btn btn-primary">Войти</button>
        </form>
    </div>
</template>

<style>
</style>