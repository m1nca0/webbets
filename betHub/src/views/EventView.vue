<script setup lang="ts">
import { onBeforeMount, ref, computed, watch } from "vue";
import axios from "axios";
import Cookies from "js-cookie";
import { storeToRefs } from "pinia";
import useProfileStore from "@/stores/profileStore";

const profileStore = useProfileStore();
const { isSuperuser } = storeToRefs(profileStore);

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
const filterColumn = ref("tournamet_name");
const filterValue = ref("");
const filterColumns: Record<string, (event: Event) => string> = {
  id: (event) => String(event.id),
  status: (event) => (event.status ? "Завершено" : "В процессе"),
  score: (event) => `${event.score_home} : ${event.score_away}`,
  tournamet_name: (event) => event.tournamet_name || "",
  home_team_name: (event) => event.home_team_name || "",
  away_team_name: (event) => event.away_team_name || "",
};
const tournamets = ref<Tournamet[]>([]);
const teams = ref<Team[]>([]);

const eventStats = ref<{
  total_events: number;
  finished_events: number;
  total_goals: number;
  average_goals: number;
}>({
  total_events: 0,
  finished_events: 0,
  total_goals: 0,
  average_goals: 0,
});

const page = ref(0);
const pageItemsCount = ref(10);
const pagesCount = computed(() => {
  return Math.max(
    1,
    Math.ceil(filteredEventRows.value.length / pageItemsCount.value),
  );
});
const loading = ref(false);

const filteredEventRows = computed(() => {
  const search = filterValue.value.trim().toLowerCase();
  const getValue: (event: Event) => string =
    filterColumns[filterColumn.value] ?? (() => "");
  return events.value.filter((event) =>
    getValue(event).toLowerCase().includes(search),
  );
});

const eventFiltered = computed(() => {
  const start = page.value * pageItemsCount.value;
  const end = start + pageItemsCount.value;
  return filteredEventRows.value.slice(start, end);
});

watch([filterColumn, filterValue], () => {
  page.value = 0;
});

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
  page.value = 0;
  tournamets.value = tournametResponse.data;
  teams.value = teamResponse.data;
}

async function fetchEventStats() {
  const r = await axios.get("/api/event/stats");
  eventStats.value = r.data;
}

async function onEventsToAdd() {
  await axios.post("/api/event/", {
    ...eventToAdd.value,
  });
  await fetchPageData();
  await fetchEventStats();
}

async function onRemoveClick(event: Event) {
  await axios.delete(`/api/event/${event.id}/`);
  await fetchPageData();
  await fetchEventStats();
}

async function onEventEditClick(event: Event) {
  eventToEdit.value = { ...event };
}

async function onUpdateEvent() {
  const { id, ...event } = eventToEdit.value;
  await axios.put(`/api/event/${id}/`, event);
  await fetchPageData();
  await fetchEventStats();
}

onBeforeMount(async () => {
  axios.defaults.headers.common["X-CSRFToken"] = Cookies.get("csrftoken");
  await fetchPageData();
  await fetchEventStats();
});
</script>

<template>
  <div class="row" style="margin-bottom: 15px">
    <div class="col">
      <div class="card">
        <p class="card-header">Всего событий</p>
        <div class="card-body">
          <h4 class="card-title">{{ eventStats.total_events }}</h4>
        </div>
      </div>
    </div>
    <div class="col">
      <div class="card">
        <p class="card-header">Завершённых</p>
        <div class="card-body">
          <h4 class="card-title">{{ eventStats.finished_events }}</h4>
        </div>
      </div>
    </div>
    <div class="col">
      <div class="card">
        <p class="card-header">Всего голов</p>
        <div class="card-body">
          <h4 class="card-title">{{ eventStats.total_goals }}</h4>
        </div>
      </div>
    </div>
    <div class="col">
      <div class="card">
        <p class="card-header">Среднее голов</p>
        <div class="card-body">
          <h4 class="card-title">{{ eventStats.average_goals }}</h4>
        </div>
      </div>
    </div>
  </div>
  <form
    v-if="isSuperuser"
    @submit.prevent.stop="onEventsToAdd"
    style="margin-bottom: 15px; margin-top: 15px"
  >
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
          <select class="form-select" v-model="eventToAdd.tournamet" required>
            <option
              :value="tournamet.id"
              v-for="tournamet in tournamets"
              :key="tournamet.id"
            >
              {{ tournamet.name }}
            </option>
          </select>
          <label for="floatingInput">Турнир</label>
        </div>
      </div>
      <div class="col">
        <div class="form-floating">
          <select class="form-select" v-model="eventToAdd.home_team" required>
            <option :value="team.id" v-for="team in teams" :key="team.id">
              {{ team.name }}
            </option>
          </select>
          <label for="floatingInput">Команда дома</label>
        </div>
      </div>
      <div class="col">
        <div class="form-floating">
          <select class="form-select" v-model="eventToAdd.away_team" required>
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

  <div class="row g-2 mb-3">
    <div class="col-md-4">
      <select
        v-model="filterColumn"
        class="form-select"
        aria-label="Столбец для фильтрации"
      >
        <option value="id">ID</option>
        <option value="status">Статус</option>
        <option value="score">Счёт</option>
        <option value="tournamet_name">Турнир</option>
        <option value="home_team_name">Команда дома</option>
        <option value="away_team_name">Команда в гостях</option>
      </select>
    </div>
    <div class="col-md-8">
      <input
        v-model="filterValue"
        class="form-control"
        placeholder="Значение для фильтрации"
      />
    </div>
  </div>

  <table class="table" style="width: 100%">
    <thead>
      <tr>
        <th scope="col">#</th>
        <th scope="col">Статус</th>
        <th scope="col">Счет</th>
        <th scope="col">Турнир</th>
        <th scope="col">Команда дома</th>
        <th scope="col">Команда в гостях</th>
        <th v-if="isSuperuser" scope="col">Действия</th>
      </tr>
    </thead>
    <tbody>
      <tr v-for="item in eventFiltered" :key="item.id">
        <th scope="row">{{ item.id }}</th>
        <td>{{ item.status ? "Завершено" : "В процессе" }}</td>
        <td>{{ item.score_home }} : {{ item.score_away }}</td>
        <td>{{ item.tournamet_name || "Не указан" }}</td>
        <td>{{ item.home_team_name || "Не указана" }}</td>
        <td>{{ item.away_team_name || "Не указана" }}</td>
        <td v-if="isSuperuser" style="width: 1%; white-space: nowrap">
          <div style="display: flex; justify-content: space-between; gap: 5px">
            <button
              class="btn btn-success"
              @click="onEventEditClick(item)"
              data-bs-toggle="modal"
              data-bs-target="#editEventModal"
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
          <div class="row" style="gap: 10px">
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
            <div class="w-100"></div>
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
            <div class="w-100"></div>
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
            <div class="w-100"></div>
            <div class="col">
              <div class="form-floating">
                <select class="form-select" v-model="eventToEdit.tournamet">
                  <option
                    :value="tournamet.id"
                    v-for="tournamet in tournamets"
                    :key="tournamet.id"
                  >
                    {{ tournamet.name }}
                  </option>
                </select>
                <label for="floatingInput">Турнир</label>
              </div>
            </div>
            <div class="w-100"></div>
            <div class="col">
              <div class="form-floating">
                <select class="form-select" v-model="eventToEdit.home_team">
                  <option :value="team.id" v-for="team in teams" :key="team.id">
                    {{ team.name }}
                  </option>
                </select>
                <label for="floatingInput">Команда дома</label>
              </div>
            </div>
            <div class="w-100"></div>
            <div class="col">
              <div class="form-floating">
                <select class="form-select" v-model="eventToEdit.away_team">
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
