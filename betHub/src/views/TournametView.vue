<script setup lang="ts">
import { onBeforeMount, ref } from "vue";
import axios from "axios";
import Cookies from "js-cookie";

onBeforeMount(() => {
  axios.defaults.headers.common["X-CSRFToken"] = Cookies.get("csrftoken");
});

interface Tournamet {
  id: number;
  name: string;
  sport: number;
  sport_name: string | null;
  country: string;
}

interface Sport {
  id: number;
  name: string;
}

const tournametToAdd = ref<{ name: string; sport: number; country: string }>({
  name: "",
  sport: 0,
  country: "",
});
const tournametToEdit = ref<{ id: number; name: string; sport: number; country: string }>({
  id: 0,
  name: "",
  sport: 0,
  country: "",
});
const tournamets = ref<Tournamet[]>([]);
const sports = ref<Sport[]>([]);

async function fetchPageData() {
  const [tournametResponse, sportResponse] = await Promise.all([
    axios.get("/api/tournamet/"),
    axios.get("/api/sports/"),
  ]);
  tournamets.value = tournametResponse.data;
  sports.value = sportResponse.data;
}

async function onTournametsToAdd() {
  await axios.post("/api/tournamet/", {
    ...tournametToAdd.value,
  });
  await fetchPageData();
}

async function onRemoveClick(tournamet: Tournamet) {
  await axios.delete(`/api/tournamet/${tournamet.id}/`);
  await fetchPageData();
}

async function onTournametEditClick(tournamet: Tournamet) {
  tournametToEdit.value = { ...tournamet };
}

async function onUpdateTournamet() {
  const { id, ...tournamet } = tournametToEdit.value;
  await axios.put(`/api/tournamet/${id}/`, tournamet);
  await fetchPageData();
}

onBeforeMount(async () => {
  await fetchPageData();
});
</script>

<template>
  <form @submit.prevent.stop="onTournametsToAdd">
    <div class="row">
      <div class="col">
        <div class="form-floating">
          <input
            type="text"
            class="form-control"
            v-model="tournametToAdd.name"
            required
          />
          <label for="floatingInput">Название турнира</label>
        </div>
      </div>
      <div class="col-auto">
        <div class="form-floating">
          <select
            class="form-select"
            v-model="tournametToAdd.sport"
            required
          >
            <option :value="sport.id" v-for="sport in sports" :key="sport.id">
              {{ sport.name }}
            </option>
          </select>
          <label for="floatingInput">Спорт</label>
        </div>
      </div>
      <div class="col">
        <div class="form-floating">
          <input
            type="text"
            class="form-control"
            v-model="tournametToAdd.country"
            required
          />
          <label for="floatingInput">Страна</label>
        </div>
      </div>
      <div class="col-auto">
        <button class="btn btn-primary">Добавить</button>
      </div>
    </div>
  </form>

  <div v-for="item in tournamets" class="tournamet-item">
    <div class="card card-body" style="margin-top: 10px;">
      <div style="display: flex; justify-content: space-between;">
        <div>Название: {{ item.name }}</div>
        <div>Спорт: {{ item.sport_name || "Не указан" }}</div>
        <div>Страна: {{ item.country }}</div>
        <div
          class="btn-group"
          role="group"
          aria-label="Basic mixed styles example"
        >
          <button
            class="btn btn-success"
            @click="onTournametEditClick(item)"
            data-bs-toggle="modal"
            data-bs-target="#editTournametModal"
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

  <div class="modal fade" id="editTournametModal" tabindex="-1">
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
                  v-model="tournametToEdit.name"
                />
                <label for="floatingInput">Название турнира</label>
              </div>
            </div>
            <div class="col-auto">
              <div class="form-floating">
                <select
                  class="form-select"
                  v-model="tournametToEdit.sport"
                >
                  <option :value="sport.id" v-for="sport in sports" :key="sport.id">
                    {{ sport.name }}
                  </option>
                </select>
                <label for="floatingInput">Спорт</label>
              </div>
            </div>
            <div class="col">
              <div class="form-floating">
                <input
                  type="text"
                  class="form-control"
                  v-model="tournametToEdit.country"
                />
                <label for="floatingInput">Страна</label>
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
            @click="onUpdateTournamet"
          >
            Сохранить
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped></style>