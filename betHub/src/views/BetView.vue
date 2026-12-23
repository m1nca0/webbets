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
const { isSuperuser, isAuthenticated, balance } = storeToRefs(profileStore);

interface Bet {
  id: number;
  sum: number | string;
  coef: number | string;
  status: "pending" | "won" | "lost";
  outcome: number;
  outcome_name: string;
  user: number;
  user_name: string | null;
}

interface OutcomeOption {
  id: number;
  type: string;
  coef: number;
  result: boolean | null;
  status: boolean;
  event_name: string;
}

const betToAdd = ref<{ sum: number; outcome: number }>({
  sum: 0,
  outcome: 0,
});
const bets = ref<Bet[]>([]);
const betError = ref("");
const filterColumn = ref("outcome_name");
const filterValue = ref("");
const outcomes = ref<OutcomeOption[]>([]);
const availableOutcomes = computed(() =>
  outcomes.value.filter((outcome) => outcome.status && outcome.result === null),
);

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

function getBetFilterValue(bet: Bet): string {
  switch (filterColumn.value) {
    case "id":
      return String(bet.id);

    case "sum":
      return String(bet.sum);

    case "outcome_name":
      return bet.outcome_name || "";

    case "user_name":
      return bet.user_name || "";

    default:
      return "";
  }
}

const filteredBets = computed(() => {
  const search = filterValue.value.trim().toLowerCase();

  if (!search) {
    return bets.value;
  }

  return bets.value.filter((bet) =>
    getBetFilterValue(bet).toLowerCase().includes(search),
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
  const r = await axios.get("/api/bets/");
  bets.value = r.data;
}

async function fetchOutcomes() {
  const r = await axios.get("/api/outcome/");
  outcomes.value = r.data;
  if (
    !availableOutcomes.value.some((item) => item.id === betToAdd.value.outcome)
  ) {
    betToAdd.value.outcome = availableOutcomes.value[0]?.id ?? 0;
  }
}

async function fetchBetStats() {
  const r = await axios.get("/api/bets/stats");
  betStats.value = r.data;
}

async function onBetsToAdd() {
  betError.value = "";
  try {
    await axios.post("/api/bets/", {
      sum: betToAdd.value.sum,
      outcome: betToAdd.value.outcome,
    });
    betToAdd.value.sum = 0;
    await Promise.all([
      fetchPageData(),
      fetchOutcomes(),
      fetchBetStats(),
      profileStore.fetchMe(),
    ]);
  } catch (error) {
    if (!axios.isAxiosError(error)) throw error;
    const data = error.response?.data as
      | { detail?: string; sum?: string[]; outcome?: string[] }
      | undefined;
    betError.value =
      data?.detail ?? data?.sum?.[0] ?? data?.outcome?.[0] ?? error.message;
  }
}


onBeforeMount(async () => {
  await fetchPageData();
  await fetchOutcomes();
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
    <div class="col">
      <div class="card">
        <p class="card-header">Баланс</p>
        <div class="card-body">
          <h4 class="card-title">{{ balance ?? "—" }}</h4>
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
            min="0.01"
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
            <option v-if="availableOutcomes.length === 0" :value="0" disabled>
              Нет открытых исходов
            </option>
            <option
              :value="outcome.id"
              v-for="outcome in availableOutcomes"
              :key="outcome.id"
            >
              {{ outcome.type
              }}{{ outcome.event_name ? ` — ${outcome.event_name}` : "" }} ({{
                outcome.coef
              }})
            </option>
          </select>
          <label for="floatingInput">Исход</label>
        </div>
      </div>
      <div class="col-auto">
        <button
          class="btn btn-primary"
          :disabled="!isAuthenticated || availableOutcomes.length === 0"
        >
          Поставить
        </button>
      </div>
    </div>
    <p v-if="betError" class="text-danger mt-2">{{ betError }}</p>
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
        placeholder="Поиск"
      />
    </div>
  </div>

  <div style="display: flex; justify-content: flex-end">
    <div class="btn-group" role="group">
      <a
        type="button"
        class="btn btn-outline-primary"
        href="/api/bets/generate-word/"
        >Word</a
      >
    </div>
  </div>

  <table class="table" style="width: 100%">
    <thead>
      <tr>
        <th scope="col">#</th>
        <th scope="col">Сумма</th>
        <th scope="col">Коэффициент</th>
        <th scope="col">Выигрыш</th>
        <th scope="col">Исход</th>
        <th scope="col">Статус</th>
        <th v-if="isSuperuser" scope="col">Пользователь</th>
      </tr>
    </thead>
    <tbody>
      <tr v-for="item in betsFiltered" :key="item.id">
        <th scope="row">{{ item.id }}</th>
        <td>{{ item.sum }}</td>
        <td>{{ item.coef }}</td>
        <td>
          {{
            item.status === "won" || item.status === "pending"
              ? (Number(item.sum) * Number(item.coef)).toFixed(2)
              : "—"
          }}
        </td>
        <td>{{ item.outcome_name || "Не указан" }}</td>
        <td>
          {{
            item.status === "pending"
              ? "В ожидании"
              : item.status === "won"
                ? "Победа"
                : "Проигрыш"
          }}
        </td>
        <td v-if="isSuperuser">{{ item.user_name || "Не указан" }}</td>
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
</template>

<style scoped></style>
