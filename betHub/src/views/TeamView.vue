<script setup lang="ts">
import { onBeforeMount, ref } from "vue";
import axios from "axios";
import Cookies from "js-cookie";

onBeforeMount(() => {
  axios.defaults.headers.common["X-CSRFToken"] = Cookies.get("csrftoken");
});

interface Team {
  id: number;
  name: string;
  sport: number;
  sport_name: string | null;
}

interface Sport {
  id: number;
  name: string;
}

const teamToAdd = ref<{ name: string; sport: number }>({
  name: "",
  sport: 0,
});
const teamToEdit = ref<{ id: number; name: string; sport: number }>({
  id: 0,
  name: "",
  sport: 0,
});
const teams = ref<Team[]>([]);
const sports = ref<Sport[]>([]);

async function fetchPageData() {
  const [teamResponse, sportResponse] = await Promise.all([
    axios.get("/api/team/"),
    axios.get("/api/sports/"),
  ]);
  teams.value = teamResponse.data;
  sports.value = sportResponse.data;
}

async function onTeamsToAdd() {
  await axios.post("/api/team/", {
    ...teamToAdd.value,
  });
  await fetchPageData();
}

async function onRemoveClick(team: Team) {
  await axios.delete(`/api/team/${team.id}/`);
  await fetchPageData();
}

async function onTeamEditClick(team: Team) {
  teamToEdit.value = { ...team };
}

async function onUpdateTeam() {
  const { id, ...team } = teamToEdit.value;
  await axios.put(`/api/team/${id}/`, team);
  await fetchPageData();
}

onBeforeMount(async () => {
  await fetchPageData();
});
</script>

<template>
  <form @submit.prevent.stop="onTeamsToAdd">
    <div class="row">
      <div class="col">
        <div class="form-floating">
          <input
            type="text"
            class="form-control"
            v-model="teamToAdd.name"
            required
          />
          <label for="floatingInput">Название команды</label>
        </div>
      </div>
      <div class="col-auto">
        <div class="form-floating">
          <select
            class="form-select"
            v-model="teamToAdd.sport"
            required
          >
            <option :value="sport.id" v-for="sport in sports" :key="sport.id">
              {{ sport.name }}
            </option>
          </select>
          <label for="floatingInput">Спорт</label>
        </div>
      </div>
      <div class="col-auto">
        <button class="btn btn-primary">Добавить</button>
      </div>
    </div>
  </form>

  <div v-for="item in teams" class="team-item">
    <div class="card card-body" style="margin-top: 10px;">
      <div style="display: flex; justify-content: space-between;">
        <div>Название: {{ item.name }}</div>
        <div>Спорт: {{ item.sport_name || "Не указан" }}</div>
        <div
          class="btn-group"
          role="group"
          aria-label="Basic mixed styles example"
        >
          <button
            class="btn btn-success"
            @click="onTeamEditClick(item)"
            data-bs-toggle="modal"
            data-bs-target="#editTeamModal"
          >
            <i class="bi bi-pen-fill"></i>
          </button>
          <button class="btn btn-danger" @click="onRemoveClick(item)">
            <i class="bi bi-x"></i>
          </button>
        </div>
      </div>
    </div>
  </div>

  <div class="modal fade" id="editTeamModal" tabindex="-1">
    <div class="modal-dialog">
      <div class="modal-content">
        <div class="modal-header">
          <h1 class="modal-title fs-5" id="exampleModalLabel">Редактировать</h1>
          <button
            type="button"
            class="btn-close"
            data-bs-dismiss="modal"
            aria-label="Close"
          ></button>
        </div>
        <div class="modal-body">
          <div class="row">
            <div class="col">
              <div class="form-floating">
                <input
                  type="text"
                  class="form-control"
                  v-model="teamToEdit.name"
                />
                <label for="floatingInput">Название команды</label>
              </div>
            </div>
            <div class="col-auto">
              <div class="form-floating">
                <select
                  class="form-select"
                  v-model="teamToEdit.sport"
                >
                  <option :value="sport.id" v-for="sport in sports" :key="sport.id">
                    {{ sport.name }}
                  </option>
                </select>
                <label for="floatingInput">Спорт</label>
              </div>
            </div>
          </div>
        </div>
        <div class="modal-footer">
          <button
            type="button"
            class="btn btn-secondary"
            data-bs-dismiss="modal"
          >
            Закрыть
          </button>
          <button
            data-bs-dismiss="modal"
            type="button"
            class="btn btn-primary"
            @click="onUpdateTeam"
          >
            Сохранить
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped></style>