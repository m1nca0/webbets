import { defineStore } from "pinia";
import {ref, onBeforeMount} from 'vue';
import axios from 'axios';
import Cookies from "js-cookie";

const useProfileStore = defineStore('profileStore', () => {

    const isAuthenticated = ref(false);
    const isSuperuser = ref(false);
    const userName = ref(null);
    const balance = ref<string | null>(null);
    
    async function fetchMe() {
        const r = await axios.get("/api/profile/me/");
        axios.defaults.headers.common['X-CSRFToken'] = Cookies.get("csrftoken");
        isAuthenticated.value = r.data.is_authenticated;
        isSuperuser.value = Boolean(r.data.is_superuser);
        userName.value = r.data.is_authenticated ? r.data.username : null;
        balance.value = r.data.is_authenticated ? r.data.balance : null;
    }

    async function login(username: string, password: string) {
        await axios.post('/api/profile/login/', {
            username: username,
            password: password,
        })
        await fetchMe();
    }

    async function logout() {
        await axios.post("/api/profile/logout/")
        await fetchMe();
    }

    onBeforeMount(() => {
        fetchMe();
    })

    return {
        isAuthenticated,
        isSuperuser,
        userName,
        balance,

        fetchMe,
        login,
        logout,
    }
})

export default useProfileStore;