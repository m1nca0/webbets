<script setup lang="ts">
import { onBeforeMount, ref, computed, watch } from "vue";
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
  picture: string | null;
}

interface Sport {
  id: number;
  name: string;
}

const teamToAdd = ref<{ name: string; sport: number }>({
  name: "",
  sport: 0,
});
const teamToEdit = ref<{
  id: number;
  name: string;
  sport: number;
  picture: string | null;
}>({
  id: 0,
  name: "",
  sport: 0,
  picture: null,
});
const teams = ref<Team[]>([]);
const filterColumn = ref("name");
const filterValue = ref("");
const filterColumns: Record<string, (team: Team) => string> = {
  id: (team) => String(team.id),
  name: (team) => team.name,
  sport_name: (team) => team.sport_name || "",
};
const sports = ref<Sport[]>([]);

const teamStats = ref<{
  total_teams: number;
}>({
  total_teams: 0
});

const page = ref(0);
const pageItemsCount = ref(10);
const pagesCount = computed(() => {
  return Math.max(1, Math.ceil(filteredTeamRows.value.length / pageItemsCount.value));
});

const filteredTeamRows = computed(() => {
  const search = filterValue.value.trim().toLowerCase();
  const getValue: (team: Team) => string = filterColumns[filterColumn.value] ?? (() => "");
  return teams.value.filter((team) =>
    getValue(team).toLowerCase().includes(search),
  );
});

const teamsFiltered = computed(() => {
  const start = page.value * pageItemsCount.value;
  const end = start + pageItemsCount.value;
  return filteredTeamRows.value.slice(start, end);
});

watch([filterColumn, filterValue], () => {
  page.value = 0;
});

const teamPictureRef = ref();
const teamAddImageUrl = ref();
const teamEditPictureRef = ref<HTMLInputElement | null>(null);
const teamEditImageUrl = ref<string | null>(null);

async function fetchPageData() {
  const [teamResponse, sportResponse] = await Promise.all([
    axios.get("/api/team/"),
    axios.get("/api/sports/"),
  ]);
  teams.value = teamResponse.data;
  page.value = 0;
  sports.value = sportResponse.data;
}

async function fetchTeamStats() {
  const r = await axios.get("/api/team/stats")
  teamStats.value = r.data;
}

async function onTeamsToAdd() {
  const formData = new FormData();

  formData.append("picture", teamPictureRef.value.files[0]);
  formData.set("name", teamToAdd.value.name);

  await axios.post("/api/team/", formData, {
    headers: {
      'Content-Type': 'multipart/form-data'
    }
  });
  await fetchPageData();
  await fetchTeamStats();
}

async function onRemoveClick(team: Team) {
  await axios.delete(`/api/team/${team.id}/`);
  await fetchPageData();
  await fetchTeamStats();
}

async function onTeamEditClick(team: Team) {
  teamToEdit.value = { ...team };
  teamEditImageUrl.value = team.picture;
  if (teamEditPictureRef.value) {
    teamEditPictureRef.value.value = "";
  }
}

async function onUpdateTeam() {
  const { id, name, sport } = teamToEdit.value;
  const formData = new FormData();
  formData.set("name", name);
  formData.set("sport", String(sport));

  const picture = teamEditPictureRef.value?.files?.[0];
  if (picture) {
    formData.set("picture", picture);
  }

  await axios.patch(`/api/team/${id}/`, formData, {
    headers: {
      "Content-Type": "multipart/form-data",
    },
  });
  await fetchPageData();
  await fetchTeamStats();
}

async function teamsAddPictureChange() {
  teamAddImageUrl.value = URL.createObjectURL(teamPictureRef.value.files[0])
}

function teamEditPictureChange() {
  const picture = teamEditPictureRef.value?.files?.[0];
  if (picture) {
    teamEditImageUrl.value = URL.createObjectURL(picture);
  }
}

onBeforeMount(async () => {
  await fetchPageData();
  await fetchTeamStats();
});
</script>

<template>
  <div class="row">
    <div class="col">
      <div class="card">
        <p class="card-header">Всего команд</p>
        <div class="card-body">
          <h4 class="card-title">{{ teamStats.total_teams }}</h4>
        </div>
      </div>
    </div>
  </div>
  <form @submit.prevent.stop="onTeamsToAdd" style="margin-bottom: 15px; margin-top: 15px;">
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
      <div class="col"> 
        <input type="file" class="form-control" ref="teamPictureRef" @change="teamsAddPictureChange" />
      </div>
      <div class="col">
        <div class="form-floating">
          <select class="form-select" v-model="teamToAdd.sport" required>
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

  <div class="row g-2 mb-3">
    <div class="col-md-4">
      <select v-model="filterColumn" class="form-select" aria-label="Столбец для фильтрации">
        <option value="id">ID</option>
        <option value="name">Название</option>
        <option value="sport_name">Спорт</option>
      </select>
    </div>
    <div class="col-md-8">
      <input v-model="filterValue" class="form-control" placeholder="Значение для фильтрации" />
    </div>
  </div>

  <table class="table" style="width: 100%;">
    <thead>
      <tr>
        <th scope="col">#</th>
        <th scope="col">Название</th>
        <th scope="col">Изображение</th>
        <th scope="col">Спорт</th>
        <th scope="col">Действия</th>
      </tr>
    </thead>
    <tbody>
      <tr v-for="item in teamsFiltered" :key="item.id">
        <th scope="row">{{ item.id }}</th>
        <td>{{ item.name }}</td>
        <td>
          <button
            v-if="item.picture"
            type="button"
            class="btn p-0 border-0"
            data-bs-toggle="modal"
            :data-bs-target="`#teamPictureModal-${item.id}`"
            :aria-label="`Открыть изображение команды ${item.name}`"
          >
            <img :src="item.picture" style="max-height: 60px" alt="" />
          </button>
        </td>
        <td>{{ item.sport_name || "Не указан" }}</td>
        <td style="width: 1%; white-space: nowrap;">
          <div style="display: flex; justify-content: space-between; gap: 5px">
            <button
              class="btn btn-success"
              @click="onTeamEditClick(item)"
              data-bs-toggle="modal"
              data-bs-target="#editTeamModal"
            >
              <svg
                xmlns="http://www.w3.org/2000/svg"
                width="16"
                height="16"
                fill="currentColor"
                class="bi bi-pencil"
                viewBox="0 0 16 16"
              >
                <path
                  d="M12.146.146a.5.5 0 0 1 .708 0l3 3a.5.5 0 0 1 0 .708l-10 10a.5.5 0 0 1-.168.11l-5 2a.5.5 0 0 1-.65-.65l2-5a.5.5 0 0 1 .11-.168zM11.207 2.5 13.5 4.793 14.793 3.5 12.5 1.207zm1.586 3L10.5 3.207 4 9.707V10h.5a.5.5 0 0 1 .5.5v.5h.5a.5.5 0 0 1 .5.5v.5h.293zm-9.761 5.175-.106.106-1.528 3.821 3.821-1.528.106-.106A.5.5 0 0 1 5 12.5V12h-.5a.5.5 0 0 1-.5-.5V11h-.5a.5.5 0 0 1-.468-.325"
                />
              </svg>
            </button>
            <button class="btn btn-danger" @click="onRemoveClick(item)">
              <svg
                xmlns="http://www.w3.org/2000/svg"
                width="16"
                height="16"
                fill="currentColor"
                class="bi bi-archive"
                viewBox="0 0 16 16"
              >
                <path
                  d="M0 2a1 1 0 0 1 1-1h14a1 1 0 0 1 1 1v2a1 1 0 0 1-1 1v7.5a2.5 2.5 0 0 1-2.5 2.5h-9A2.5 2.5 0 0 1 1 12.5V5a1 1 0 0 1-1-1zm2 3v7.5A1.5 1.5 0 0 0 3.5 14h9a1.5 1.5 0 0 0 1.5-1.5V5zm13-3H1v2h14zM5 7.5a.5.5 0 0 1 .5-.5h5a.5.5 0 0 1 0 1h-5a.5.5 0 0 1-.5-.5"
                />
              </svg>
            </button>
          </div>
        </td>
      </tr>
    </tbody>
  </table>

  <nav aria-label="Page navigation example">
    <ul class="pagination justify-content-center">
      <li :class="['page-item', { disabled: page <= 0 }]">
        <a class="page-link" href="#" @click.prevent="if (page > 0) page--;">
          Previous
        </a>
      </li>

      <li
        v-for="p in pagesCount"
        :key="p"
        :class="['page-item', { active: p - 1 === page }]"
      >
        <a class="page-link" href="#" @click.prevent="page = p - 1">
          {{ p }}
        </a>
      </li>

      <li :class="['page-item', { disabled: page >= pagesCount - 1 }]">
        <a
          class="page-link"
          href="#"
          @click.prevent="if (page < pagesCount - 1) page++;"
        >
          Next
        </a>
      </li>
    </ul>
  </nav>

  <div
    v-for="item in teams"
    :key="`teamPictureModal-${item.id}`"
    class="modal fade"
    :id="`teamPictureModal-${item.id}`"
    tabindex="-1"
    aria-hidden="true"
  >
    <div class="modal-dialog modal-fullscreen">
      <div class="modal-content bg-dark" data-bs-dismiss="modal">
        <div
          class="modal-body d-flex align-items-center justify-content-center p-0"
        >
          <img
            :src="item.picture || undefined"
            class="img-fluid"
            style="max-height: 100vh; max-width: 100vw; object-fit: contain"
            :alt="`Изображение команды ${item.name}`"
            @click.stop
          />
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
                <select class="form-select" v-model="teamToEdit.sport">
                  <option
                    :value="sport.id"
                    v-for="sport in sports"
                    :key="sport.id"
                  >
                    {{ sport.name }}
                  </option>
                </select>
                <label for="floatingInput">Спорт</label>
              </div>
            </div>
            <div class="col-12" style="margin-top: 15px;">
              <input
                type="file"
                class="form-control"
                ref="teamEditPictureRef"
                accept="image/*"
                @change="teamEditPictureChange"
              />
              <img
                v-if="teamEditImageUrl"
                :src="teamEditImageUrl"
                style="max-height: 60px; margin-top: 10px"
                alt="Изображение команды"
              />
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
