<script setup lang="ts">
import { onBeforeMount, ref, computed, watch } from "vue";
import axios from "axios";
import Cookies from "js-cookie";
import { storeToRefs } from "pinia";
import useProfileStore from "@/stores/profileStore";

onBeforeMount(() => {
  axios.defaults.headers.common["X-CSRFToken"] = Cookies.get("csrftoken");
});

const profileStore = useProfileStore();
const { isSuperuser } = storeToRefs(profileStore);

interface Outcome {
  id: number;
  type: string;
  coef: number;
  result: boolean | null;
  status: boolean;
  event: number;
  event_name: string;
}

interface EventOption {
  id: number;
  status: boolean;
  tournamet_name: string | null;
  home_team_name: string | null;
  away_team_name: string | null;
  score_home: number;
  score_away: number;
}

const outcomeToAdd = ref<{
  type: string;
  coef: number;
  result: boolean | null;
  status: boolean;
  event: number;
}>({
  type: "",
  coef: 1,
  result: null,
  status: true,
  event: 0,
});
const outcomeToEdit = ref<{
  id: number;
  type: string;
  coef: number;
  result: boolean | null;
  status: boolean;
  event: number;
}>({
  id: 0,
  type: "",
  coef: 1,
  result: null,
  status: true,
  event: 0,
});
const outcomes = ref<Outcome[]>([]);
const filterColumn = ref("type");
const filterValue = ref("");

function getOutcomeFilterValue(outcome: Outcome): string {
  switch (filterColumn.value) {
    case "id":
      return String(outcome.id);

    case "type":
      return outcome.type;

    case "coef":
      return String(outcome.coef);

    case "result":
      return outcome.result === null ? "-" : outcome.result ? "Да" : "Нет";

    case "status":
      return outcome.status ? "Активен" : "Неактивен";

    case "event_name":
      return outcome.event_name || "";

    default:
      return "";
  }
}

const filteredOutcomeRows = computed(() => {
  const search = filterValue.value.trim().toLowerCase();

  if (!search) {
    return outcomes.value;
  }

  return outcomes.value.filter((outcome) => {
    const value = getOutcomeFilterValue(outcome).toLowerCase();

    return value.includes(search);
  });
});

const outcomesFiltered = computed(() => {
  const start = page.value * pageItemsCount.value;
  const end = start + pageItemsCount.value;

  return filteredOutcomeRows.value.slice(start, end);
});

const page = ref(0);
const pageItemsCount = ref(10);

const pagesCount = computed(() => {
  return Math.max(
    1,
    Math.ceil(filteredOutcomeRows.value.length / pageItemsCount.value),
  );
});

const events = ref<EventOption[]>([]);
const eventsAvailableForOutcomes = computed(() =>
  events.value.filter((event) => !event.status),
);

const outcomeStats = ref<{
  total_outcomes: number;
  completed_outcomes: number;
  pending_outcomes: number;
  winning_outcomes: number;
  losing_outcomes: number;
  average_coef: number;
}>({
  total_outcomes: 0,
  completed_outcomes: 0,
  pending_outcomes: 0,
  winning_outcomes: 0,
  losing_outcomes: 0,
  average_coef: 0,
});

const resultOptions = [
  { value: true, name: "Да" },
  { value: false, name: "Нет" },
  { value: null, name: "-" },
];
const booleanList = [
  { value: true, name: "Да" },
  { value: false, name: "Нет" },
];

async function fetchPageData() {
  const [outcomeResponse, eventResponse] = await Promise.all([
    axios.get("/api/outcome/"),
    axios.get("/api/event/"),
  ]);
  outcomes.value = outcomeResponse.data;
  page.value = 0;
  events.value = eventResponse.data;
}

async function fetchOutcomeStats() {
  const r = await axios.get("/api/outcome/stats");
  outcomeStats.value = r.data;
}

function getEventName(event: EventOption) {
  return (
    event.tournamet_name +
    ": " +
    event.home_team_name +
    " - " +
    event.away_team_name
  );
}

async function onOutcomesToAdd() {
  await axios.post("/api/outcome/", outcomeToAdd.value);
  await fetchPageData();
  await fetchOutcomeStats();
}

async function onRemoveClick(outcome: Outcome) {
  await axios.delete(`/api/outcome/${outcome.id}/`);
  await fetchPageData();
  await fetchOutcomeStats();
}

async function onOutcomeEditClick(outcome: Outcome) {
  outcomeToEdit.value = { ...outcome };
}

async function onUpdateOutcome() {
  const { id, ...outcome } = outcomeToEdit.value;
  await axios.put(`/api/outcome/${id}/`, outcome);
  await fetchPageData();
  await fetchOutcomeStats();
}

onBeforeMount(async () => {
  await fetchPageData();
  await fetchOutcomeStats();
});
</script>

<template>
  <div class="row" style="margin-bottom: 15px">
    <div class="col">
      <div class="card">
        <p class="card-header">Всего исходов</p>
        <div class="card-body">
          <h4 class="card-title">{{ outcomeStats.total_outcomes }}</h4>
        </div>
      </div>
    </div>
    <div class="col">
      <div class="card">
        <p class="card-header">Завершённых</p>
        <div class="card-body">
          <h4 class="card-title">{{ outcomeStats.completed_outcomes }}</h4>
        </div>
      </div>
    </div>
    <div class="col">
      <div class="card">
        <p class="card-header">В ожидании</p>
        <div class="card-body">
          <h4 class="card-title">{{ outcomeStats.pending_outcomes }}</h4>
        </div>
      </div>
    </div>
    <div class="col">
      <div class="card">
        <p class="card-header">Выигрышных</p>
        <div class="card-body">
          <h4 class="card-title">{{ outcomeStats.winning_outcomes }}</h4>
        </div>
      </div>
    </div>
    <div class="col">
      <div class="card">
        <p class="card-header">Проигрышных</p>
        <div class="card-body">
          <h4 class="card-title">{{ outcomeStats.losing_outcomes }}</h4>
        </div>
      </div>
    </div>
    <div class="col">
      <div class="card">
        <p class="card-header">Средний коэф.</p>
        <div class="card-body">
          <h4 class="card-title">{{ outcomeStats.average_coef }}</h4>
        </div>
      </div>
    </div>
  </div>
  <form
    v-if="isSuperuser"
    @submit.prevent.stop="onOutcomesToAdd"
    style="margin-bottom: 15px; margin-top: 15px"
  >
    <div class="row">
      <div class="col">
        <div class="form-floating">
          <input
            type="text"
            class="form-control"
            v-model="outcomeToAdd.type"
            required
          />
          <label for="floatingInput">Тип</label>
        </div>
      </div>
      <div class="col">
        <div class="form-floating">
          <input
            type="number"
            step="0.01"
            min="1.1"
            class="form-control"
            v-model="outcomeToAdd.coef"
            required
          />
          <label for="floatingInput">Коэффициент</label>
        </div>
      </div>
      <div class="col-auto">
        <div class="form-floating">
          <select class="form-select" v-model="outcomeToAdd.event" required>
            <option
              :value="event.id"
              v-for="event in eventsAvailableForOutcomes"
              :key="event.id"
            >
              {{ getEventName(event) }}
            </option>
          </select>
          <label for="floatingInput">Событие</label>
        </div>
      </div>
      <div class="col-auto">
        <button
          class="btn btn-primary"
          :disabled="eventsAvailableForOutcomes.length === 0"
        >
          Добавить
        </button>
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
        <option value="type">Тип</option>
        <option value="coef">Коэффициент</option>
        <option value="result">Результат</option>
        <option value="status">Статус</option>
        <option value="event_name">Событие</option>
      </select>
    </div>
    <div class="col-md-8">
      <input v-model="filterValue" class="form-control" placeholder="Поиск" />
    </div>
  </div>

  <table class="table" style="width: 100%">
    <thead>
      <tr>
        <th scope="col">#</th>
        <th scope="col">Тип</th>
        <th scope="col">Коэффициент</th>
        <th scope="col">Результат</th>
        <th scope="col">Статус</th>
        <th scope="col">Событие</th>
        <th v-if="isSuperuser" scope="col">Действия</th>
      </tr>
    </thead>
    <tbody>
      <tr v-for="item in outcomesFiltered" :key="item.id">
        <th scope="row">{{ item.id }}</th>
        <td>{{ item.type }}</td>
        <td>{{ item.coef }}</td>
        <td>{{ item.result ? "Да" : "Нет" }}</td>
        <td>{{ item.status ? "Активен" : "Неактивен" }}</td>
        <td>{{ item.event_name }}</td>
        <td v-if="isSuperuser" style="width: 1%; white-space: nowrap">
          <div style="display: flex; justify-content: space-between; gap: 5px">
            <button
              class="btn btn-success"
              @click="onOutcomeEditClick(item)"
              data-bs-toggle="modal"
              data-bs-target="#editOutcomeModal"
            >
              <img src="../assets/edit.svg">
            </button>
            <button class="btn btn-danger" @click="onRemoveClick(item)">
              <img src="../assets/delete.svg">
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

  <div class="modal fade" id="editOutcomeModal" tabindex="-1">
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
                <input
                  type="text"
                  class="form-control"
                  v-model="outcomeToEdit.type"
                />
                <label for="floatingInput">Тип</label>
              </div>
            </div>
            <div class="w-100"></div>
            <div class="col">
              <div class="form-floating">
                <input
                  type="number"
                  step="0.01"
                  class="form-control"
                  v-model="outcomeToEdit.coef"
                />
                <label for="floatingInput">Коэффициент</label>
              </div>
            </div>
            <div class="w-100"></div>
            <div class="col">
              <div class="form-floating">
                <select class="form-select" v-model="outcomeToEdit.result">
                  <option :value="option.value" v-for="option in resultOptions">
                    {{ option.name }}
                  </option>
                </select>
                <label for="floatingInput">Результат</label>
              </div>
            </div>
            <div class="w-100"></div>
            <div class="col">
              <div class="form-floating">
                <select class="form-select" v-model="outcomeToEdit.status">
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
                <select class="form-select" v-model="outcomeToEdit.event">
                  <option
                    :value="event.id"
                    v-for="event in events"
                    :key="event.id"
                  >
                    {{ getEventName(event) }}
                  </option>
                </select>
                <label for="floatingInput">Событие</label>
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
            @click="onUpdateOutcome"
          >
            Сохранить
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped></style>
