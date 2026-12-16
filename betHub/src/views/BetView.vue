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
const { isAuthenticated } = storeToRefs(profileStore);

interface Bet {
  id: number;
  sum: number;
  outcome: number;
  outcome_name: string;
  user: number;
  user_name: string | null;
}

interface OutcomeOption {
  id: number;
  type: string;
  event_name: string;
}

interface UserOption {
  id: number;
  username: string;
}

const betToAdd = ref<{ sum: number; outcome: number }>({
  sum: 0,
  outcome: 0,
});
const betToEdit = ref<{
  id: number;
  sum: number;
  outcome: number;
  user: number;
}>({
  id: 0,
  sum: 0,
  outcome: 0,
  user: 0,
});
const bets = ref<Bet[]>([]);
const filterColumn = ref("outcome_name");
const filterValue = ref("");
const filterColumns: Record<string, (bet: Bet) => string> = {
  id: (bet) => String(bet.id),
  sum: (bet) => String(bet.sum),
  outcome_name: (bet) => bet.outcome_name || "",
  user_name: (bet) => bet.user_name || "",
};
const outcomes = ref<OutcomeOption[]>([]);
const users = ref<UserOption[]>([]);

const betStats = ref<{
  total_bets: number;
  total_sum: number;
  average_bet_sum: number;
}>({
  total_bets: 0,
  total_sum: 0,
  average_bet_sum: 0,
});

const page = ref(0);
const pageItemsCount = ref(10);
const pagesCount = computed(() => {
  return Math.max(
    1,
    Math.ceil(filteredBets.value.length / pageItemsCount.value),
  );
});

const filteredBets = computed(() => {
  const search = filterValue.value.trim().toLowerCase();
  const getValue: (bet: Bet) => string =
    filterColumns[filterColumn.value] ?? (() => "");
  return bets.value.filter((bet) =>
    getValue(bet).toLowerCase().includes(search),
  );
});

const betsFiltered = computed(() => {
  const start = page.value * pageItemsCount.value;
  const end = start + pageItemsCount.value;
  return filteredBets.value.slice(start, end);
});

watch([filterColumn, filterValue], () => {
  page.value = 0;
});

async function fetchPageData() {
  const [betResponse, outcomeResponse, userResponse] = await Promise.all([
    axios.get("/api/bets/"),
    axios.get("/api/outcome/"),
    axios.get("/api/users/"),
  ]);
  bets.value = betResponse.data;
  page.value = 0;
  outcomes.value = outcomeResponse.data;
  users.value = userResponse.data;
}

async function fetchBetStats() {
  const r = await axios.get("/api/bets/stats");
  betStats.value = r.data;
}

async function onBetsToAdd() {
  await axios.post("/api/bets/", {
    sum: betToAdd.value.sum,
    outcome: betToAdd.value.outcome,
  });
  await fetchPageData();
  await fetchBetStats();
}

async function onRemoveClick(bet: Bet) {
  await axios.delete(`/api/bets/${bet.id}/`);
  await fetchPageData();
  await fetchBetStats();
}

async function onBetEditClick(bet: Bet) {
  betToEdit.value = { ...bet };
}

async function onUpdateBet() {
  const { id, ...bet } = betToEdit.value;
  await axios.put(`/api/bets/${id}/`, bet);
  await fetchPageData();
  await fetchBetStats();
}

onBeforeMount(async () => {
  await fetchPageData();
  await fetchBetStats();
});
</script>

<template>
  <div class="row">
    <div class="col">
      <div class="card">
        <p class="card-header">Всего ставок</p>
        <div class="card-body">
          <h4 class="card-title">{{ betStats.total_bets }}</h4>
        </div>
      </div>
    </div>
    <div class="col">
      <div class="card">
        <p class="card-header">Общая сумма</p>
        <div class="card-body">
          <h4 class="card-title">{{ betStats.total_sum }}</h4>
        </div>
      </div>
    </div>
    <div class="col">
      <div class="card">
        <p class="card-header">Средняя ставка</p>
        <div class="card-body">
          <h4 class="card-title">{{ betStats.average_bet_sum }}</h4>
        </div>
      </div>
    </div>
  </div>
  <form
    @submit.prevent.stop="onBetsToAdd"
    style="margin-bottom: 15px; margin-top: 15px"
  >
    <div class="row">
      <div class="col">
        <div class="form-floating">
          <input
            type="number"
            step="0.01"
            min="0"
            class="form-control"
            v-model="betToAdd.sum"
            required
          />
          <label for="floatingInput">Сумма</label>
        </div>
      </div>
      <div class="col">
        <div class="form-floating">
          <select class="form-select" v-model="betToAdd.outcome" required>
            <option
              :value="outcome.id"
              v-for="outcome in outcomes"
              :key="outcome.id"
            >
              {{ outcome.type
              }}{{ outcome.event_name ? ` — ${outcome.event_name}` : "" }}
            </option>
          </select>
          <label for="floatingInput">Исход</label>
        </div>
      </div>
      <div class="col-auto">
        <button class="btn btn-primary" :disabled="!isAuthenticated">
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
        <option value="sum">Сумма</option>
        <option value="outcome_name">Исход</option>
        <option value="user_name">Пользователь</option>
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

  <div style="display: flex; justify-content: flex-end">
    <div class="btn-group" role="group">
      <a
        type="button"
        class="btn btn-outline-primary"
        href="api/bets/generate-word/`"
        >Word</a
      >
      <a
        type="button"
        class="btn btn-outline-success"
        href="api/bets/generate-excel/`"
        >Excel</a
      >
    </div>
  </div>

  <table class="table" style="width: 100%">
    <thead>
      <tr>
        <th scope="col">#</th>
        <th scope="col">Сумма</th>
        <th scope="col">Исход</th>
        <th scope="col">Пользователь</th>
        <th scope="col">Действия</th>
      </tr>
    </thead>
    <tbody>
      <tr v-for="item in betsFiltered" :key="item.id">
        <th scope="row">{{ item.id }}</th>
        <td>{{ item.sum }}</td>
        <td>{{ item.outcome_name || "Не указан" }}</td>
        <td>{{ item.user_name || "Не указан" }}</td>
        <td style="width: 1%; white-space: nowrap">
          <div style="display: flex; justify-content: space-between; gap: 5px">
            <button
              class="btn btn-success"
              :disabled="!isAuthenticated"
              @click="onBetEditClick(item)"
              data-bs-toggle="modal"
              data-bs-target="#editBetModal"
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
            <button
              class="btn btn-danger"
              :disabled="!isAuthenticated"
              @click="onRemoveClick(item)"
            >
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

  <div class="modal fade" id="editBetModal" tabindex="-1">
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
                  type="number"
                  step="0.01"
                  min="0"
                  class="form-control"
                  v-model="betToEdit.sum"
                />
                <label for="floatingInput">Сумма</label>
              </div>
            </div>
            <div class="col-auto">
              <div class="form-floating">
                <select class="form-select" v-model="betToEdit.outcome">
                  <option
                    :value="outcome.id"
                    v-for="outcome in outcomes"
                    :key="outcome.id"
                  >
                    {{ outcome.type
                    }}{{ outcome.event_name ? ` — ${outcome.event_name}` : "" }}
                  </option>
                </select>
                <label for="floatingInput">Исход</label>
              </div>
            </div>
            <div class="col-auto">
              <div class="form-floating">
                <select class="form-select" v-model="betToEdit.user">
                  <option :value="user.id" v-for="user in users" :key="user.id">
                    {{ user.username }}
                  </option>
                </select>
                <label for="floatingInput">Пользователь</label>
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
            :disabled="!isAuthenticated"
            @click="onUpdateBet"
          >
            Сохранить
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped></style>
