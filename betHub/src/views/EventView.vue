<script setup lang="ts">
import { onBeforeMount, ref } from "vue";
import axios from "axios";
import Cookies from "js-cookie";

onBeforeMount(() => {
  axios.defaults.headers.common["X-CSRFToken"] = Cookies.get("csrftoken");
});

interface Event {
  id: number;
  status: boolean;
  score_home: number;
  score_away: number;
  tournamet: number;
  tournamet_name: string | null;
  home_team: number;
  home_team_name: string | null;
  away_team: number;
  away_team_name: string | null;
}

interface Tournamet {
  id: number;
  name: string;
}

interface Team {
  id: number;
  name: string;
}

const eventToAdd = ref<{
  status: boolean;
  score_home: number;
  score_away: number;
  tournamet: number;
  home_team: number;
  away_team: number;
}>({
  status: false,
  score_home: 0,
  score_away: 0,
  tournamet: 0,
  home_team: 0,
  away_team: 0,
});
const eventToEdit = ref<{
  id: number;
  status: boolean;
  score_home: number;
  score_away: number;
  tournamet: number;
  home_team: number;
  away_team: number;
}>({
  id: 0,
  status: false,
  score_home: 0,
  score_away: 0,
  tournamet: 0,
  home_team: 0,
  away_team: 0,
});
const events = ref<Event[]>([]);
const tournamets = ref<Tournamet[]>([]);
const teams = ref<Team[]>([]);

const booleanList = ref([
  { value: true, name: "Да" },
  { value: false, name: "Нет" },
]);

async function fetchPageData() {
  const [eventResponse, tournametResponse, teamResponse] = await Promise.all([
    axios.get("/api/event/"),
    axios.get("/api/tournamet/"),
    axios.get("/api/team/"),
  ]);
  events.value = eventResponse.data;
  tournamets.value = tournametResponse.data;
  teams.value = teamResponse.data;
}

function getEventName(event: Event) {
  const teams = [event.home_team_name, event.away_team_name]
    .filter((name): name is string => Boolean(name))
    .join(" — ");
  return [event.tournamet_name, teams].filter(Boolean).join(": ") || "Событие";
}

async function onEventsToAdd() {
  await axios.post("/api/event/", {
    ...eventToAdd.value,
  });
  await fetchPageData();
}

async function onRemoveClick(event: Event) {
  await axios.delete(`/api/event/${event.id}/`);
  await fetchPageData();
}

async function onEventEditClick(event: Event) {
  eventToEdit.value = { ...event };
}

async function onUpdateEvent() {
  const { id, ...event } = eventToEdit.value;
  await axios.put(`/api/event/${id}/`, event);
  await fetchPageData();
}

onBeforeMount(async () => {
  await fetchPageData();
});
</script>

<template>
  <form @submit.prevent.stop="onEventsToAdd" style="margin-bottom: 15px; margin-top: 15px;">
    <div class="row">
      <div class="col">
        <div class="form-floating">
          <select class="form-select" v-model="eventToAdd.status" required>
            <option :value="b.value" v-for="b in booleanList">
              {{ b.name }}
            </option>
          </select>
          <label for="floatingInput">Статус</label>
        </div>
      </div>
      <div class="col">
        <div class="form-floating">
          <input
            type="number"
            class="form-control"
            v-model="eventToAdd.score_home"
            required
          />
          <label for="floatingInput">Счет хозяев</label>
        </div>
      </div>
      <div class="col">
        <div class="form-floating">
          <input
            type="number"
            class="form-control"
            v-model="eventToAdd.score_away"
            required
          />
          <label for="floatingInput">Счет гостей</label>
        </div>
      </div>
      <div class="col">
        <div class="form-floating">
          <select
            class="form-select"
            v-model="eventToAdd.tournamet"
            required
          >
            <option :value="tournamet.id" v-for="tournamet in tournamets" :key="tournamet.id">
              {{ tournamet.name }}
            </option>
          </select>
          <label for="floatingInput">Турнир</label>
        </div>
      </div>
      <div class="col">
        <div class="form-floating">
          <select
            class="form-select"
            v-model="eventToAdd.home_team"
            required
          >
            <option :value="team.id" v-for="team in teams" :key="team.id">
              {{ team.name }}
            </option>
          </select>
          <label for="floatingInput">Команда дома</label>
        </div>
      </div>
      <div class="col">
        <div class="form-floating">
          <select
            class="form-select"
            v-model="eventToAdd.away_team"
            required
          >
            <option :value="team.id" v-for="team in teams" :key="team.id">
              {{ team.name }}
            </option>
          </select>
          <label for="floatingInput">Команда в гостях</label>
        </div>
      </div>
      <div class="col-auto">
        <button class="btn btn-primary">Добавить</button>
      </div>
    </div>
  </form>

  <table class="table" style="width: 100%;">
    <thead>
      <tr>
        <th scope="col">#</th>
        <th scope="col">Статус</th>
        <th scope="col">Счет</th>
        <th scope="col">Турнир</th>
        <th scope="col">Команда дома</th>
        <th scope="col">Команда в гостях</th>
        <th scope="col">Действия</th>
      </tr>
    </thead>
    <tbody>
      <tr v-for="item in events" :key="item.id">
        <th scope="row">{{ item.id }}</th>
        <td>{{ item.status ? "Завершено" : "В процессе" }}</td>
        <td>{{ item.score_home }} : {{ item.score_away }}</td>
        <td>{{ item.tournamet_name || "Не указан" }}</td>
        <td>{{ item.home_team_name || "Не указана" }}</td>
        <td>{{ item.away_team_name || "Не указана" }}</td>
        <td style="width: 1%; white-space: nowrap;">
          <div style="display: flex; justify-content: center;">
            <button
              class="btn btn-success"
              @click="onEventEditClick(item)"
              data-bs-toggle="modal"
              data-bs-target="#editEventModal"
            >
              <i class="bi bi-pen-fill"></i>
            </button>
            <button class="btn btn-danger" @click="onRemoveClick(item)">
              <i class="bi bi-x"></i>
            </button>
          </div>
        </td>
      </tr>
    </tbody>
  </table>

  <div class="modal fade" id="editEventModal" tabindex="-1">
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
                <select class="form-select" v-model="eventToEdit.status">
                  <option :value="b.value" v-for="b in booleanList">
                    {{ b.name }}
                  </option>
                </select>
                <label for="floatingInput">Статус</label>
              </div>
            </div>
            <div class="col">
              <div class="form-floating">
                <input
                  type="number"
                  class="form-control"
                  v-model="eventToEdit.score_home"
                />
                <label for="floatingInput">Счет хозяев</label>
              </div>
            </div>
            <div class="col">
              <div class="form-floating">
                <input
                  type="number"
                  class="form-control"
                  v-model="eventToEdit.score_away"
                />
                <label for="floatingInput">Счет гостей</label>
              </div>
            </div>
            <div class="col">
              <div class="form-floating">
                <select
                  class="form-select"
                  v-model="eventToEdit.tournamet"
                >
                  <option :value="tournamet.id" v-for="tournamet in tournamets" :key="tournamet.id">
                    {{ tournamet.name }}
                  </option>
                </select>
                <label for="floatingInput">Турнир</label>
              </div>
            </div>
            <div class="col">
              <div class="form-floating">
                <select
                  class="form-select"
                  v-model="eventToEdit.home_team"
                >
                  <option :value="team.id" v-for="team in teams" :key="team.id">
                    {{ team.name }}
                  </option>
                </select>
                <label for="floatingInput">Команда дома</label>
              </div>
            </div>
            <div class="col">
              <div class="form-floating">
                <select
                  class="form-select"
                  v-model="eventToEdit.away_team"
                >
                  <option :value="team.id" v-for="team in teams" :key="team.id">
                    {{ team.name }}
                  </option>
                </select>
                <label for="floatingInput">Команда в гостях</label>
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
            @click="onUpdateEvent"
          >
            Сохранить
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped></style>
