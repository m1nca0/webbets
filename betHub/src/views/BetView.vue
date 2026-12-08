<script setup lang="ts">
import { onBeforeMount, ref } from "vue";
import axios from "axios";
import Cookies from "js-cookie";

onBeforeMount(() => {
  axios.defaults.headers.common["X-CSRFToken"] = Cookies.get("csrftoken");
});

interface Bet {
  id: number;
  coef: number;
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

const betToAdd = ref<{ coef: number; sum: number; outcome: number; user: number }>({
  coef: 0,
  sum: 0,
  outcome: 0,
  user: 0,
});
const betToEdit = ref<{ id: number; coef: number; sum: number; outcome: number; user: number }>({
  id: 0,
  coef: 0,
  sum: 0,
  outcome: 0,
  user: 0,
});
const bets = ref<Bet[]>([]);
const outcomes = ref<OutcomeOption[]>([]);
const users = ref<UserOption[]>([]);

async function fetchPageData() {
  const [betResponse, outcomeResponse, userResponse] = await Promise.all([
    axios.get("/api/bets/"),
    axios.get("/api/outcome/"),
    axios.get("/api/users/"),
  ]);
  bets.value = betResponse.data;
  outcomes.value = outcomeResponse.data;
  users.value = userResponse.data;
}

async function onBetsToAdd() {
  await axios.post("/api/bets/", {
    ...betToAdd.value,
  });
  await fetchPageData();
}

async function onRemoveClick(bet: Bet) {
  await axios.delete(`/api/bets/${bet.id}/`);
  await fetchPageData();
}

async function onBetEditClick(bet: Bet) {
  betToEdit.value = { ...bet };
}

async function onUpdateBet() {
  const { id, ...bet } = betToEdit.value;
  await axios.put(`/api/bets/${id}/`, bet);
  await fetchPageData();
}

onBeforeMount(async () => {
  await fetchPageData();
});
</script>

<template>
  <form @submit.prevent.stop="onBetsToAdd">
    <div class="row">
      <div class="col">
        <div class="form-floating">
          <input
            type="number"
            step="0.01"
            class="form-control"
            v-model="betToAdd.coef"
            required
          />
          <label for="floatingInput">Коэффициент</label>
        </div>
      </div>
      <div class="col">
        <div class="form-floating">
          <input
            type="number"
            step="0.01"
            class="form-control"
            v-model="betToAdd.sum"
            required
          />
          <label for="floatingInput">Сумма</label>
        </div>
      </div>
      <div class="col-auto">
        <div class="form-floating">
          <select
            class="form-select"
            v-model="betToAdd.outcome"
            required
          >
            <option :value="outcome.id" v-for="outcome in outcomes" :key="outcome.id">
              {{ outcome.type }}{{ outcome.event_name ? ` — ${outcome.event_name}` : "" }}
            </option>
          </select>
          <label for="floatingInput">Исход</label>
        </div>
      </div>
      <div class="col-auto">
        <div class="form-floating">
          <select
            class="form-select"
            v-model="betToAdd.user"
            required
          >
            <option :value="user.id" v-for="user in users" :key="user.id">
              {{ user.username }}
            </option>
          </select>
          <label for="floatingInput">Пользователь</label>
        </div>
      </div>
      <div class="col-auto">
        <button class="btn btn-primary">Добавить</button>
      </div>
    </div>
  </form>

  <div v-for="item in bets" class="bet-item">
    <div class="card card-body" style="margin-top: 10px;">
      <div style="display: flex; justify-content: space-between;">
        <div>Коэффициент: {{ item.coef }}</div>
        <div>Сумма: {{ item.sum }}</div>
        <div>Исход: {{ item.outcome_name || "Не указан" }}</div>
        <div>Пользователь: {{ item.user_name || "Не указан" }}</div>
        <div
          class="btn-group"
          role="group"
          aria-label="Basic mixed styles example"
        >
          <button
            class="btn btn-success"
            @click="onBetEditClick(item)"
            data-bs-toggle="modal"
            data-bs-target="#editBetModal"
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
          <div class="row">
            <div class="col">
              <div class="form-floating">
                <input
                  type="number"
                  step="0.01"
                  class="form-control"
                  v-model="betToEdit.coef"
                />
                <label for="floatingInput">Коэффициент</label>
              </div>
            </div>
            <div class="col">
              <div class="form-floating">
                <input
                  type="number"
                  step="0.01"
                  class="form-control"
                  v-model="betToEdit.sum"
                />
                <label for="floatingInput">Сумма</label>
              </div>
            </div>
            <div class="col-auto">
              <div class="form-floating">
                <select
                  class="form-select"
                  v-model="betToEdit.outcome"
                >
                  <option :value="outcome.id" v-for="outcome in outcomes" :key="outcome.id">
                    {{ outcome.type }}{{ outcome.event_name ? ` — ${outcome.event_name}` : "" }}
                  </option>
                </select>
                <label for="floatingInput">Исход</label>
              </div>
            </div>
            <div class="col-auto">
              <div class="form-floating">
                <select
                  class="form-select"
                  v-model="betToEdit.user"
                >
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