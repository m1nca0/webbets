<script setup lang="ts">
import { onBeforeMount, ref, computed, watch } from "vue";
import axios from "axios";
import Cookies from "js-cookie";
// import { stat } from "fs";

onBeforeMount(() => {
  axios.defaults.headers.common["X-CSRFToken"] = Cookies.get("csrftoken");
});

type SportType = "team" | "individual" | "pair";

interface Sport {
  id: number;
  name: string;
  type: SportType;
}

const sportToAdd = ref<{ name: string; type: SportType }>({
  name: "",
  type: "team",
});
const sportToEdit = ref<{ id: number; name: string; type: SportType }>({
  id: 0,
  name: "",
  type: "team",
});

const sports = ref<Sport[]>([]);
const filterColumn = ref("name");
const filterValue = ref("");

const stats = ref<{
  team: number;
  individual: number;
  pair: number;
}>({
  team: 0,
  individual: 0,
  pair: 0
});

const page = ref(0);
const pageItemsCount = ref(10);
const pagesCount = computed(() => {
  return Math.max(1, Math.ceil(filteredSports.value.length / pageItemsCount.value));
});

function getSportFilterValue(sport: Sport): string {
  switch (filterColumn.value) {
    case "id":
      return String(sport.id);

    case "name":
      return sport.name;

    case "type":
      return sport.type;

    default:
      return "";
  }
}

const filteredSports = computed(() => {
  const search = filterValue.value.trim().toLowerCase();

  if (!search) {
    return sports.value;
  }

  return sports.value.filter((sport) =>
    getSportFilterValue(sport).toLowerCase().includes(search),
  );
});

const sportsFiltered = computed(() => {
  const start = page.value * pageItemsCount.value;
  const end = start + pageItemsCount.value;
  return filteredSports.value.slice(start, end);
});

watch([filterColumn, filterValue], () => {
  page.value = 0;
});

const sportsTypeList = ref([
  { value: "team", name: "Командный" },
  { value: "individual", name: "Индивидуальный" },
  { value: "pair", name: "Парный" },
]);

async function fetchSports() {
  const r = await axios.get("/api/sports/");
  sports.value = r.data;
  page.value = 0;
  console.log(r.data);
}

async function fetchStats() {
  const r = await axios.get("/api/sports/stats")
  stats.value = r.data;
}

async function onSportsToAdd() {
  await axios.post("/api/sports/", {
    ...sportToAdd.value,
  });
  await fetchSports();
  await fetchStats();
}
async function onRemoveClick(sports: Sport) {
  await axios.delete(`/api/sports/${sports.id}/`);
  await fetchSports();
  await fetchStats();
}

async function onSportEditClick(sport: Sport) {
  sportToEdit.value = { ...sport };
}

async function onUpdateSport() {
  const { id, ...sport } = sportToEdit.value;
  await axios.put(`/api/sports/${id}/`, sport);
  await fetchSports();
  await fetchStats();
}

onBeforeMount(async () => {
  await fetchSports();
  await fetchStats();
});
</script>

<template>
  <div class="row">
    <div class="col">
      <div class="card">
        <p class="card-header">Кол-во видов спорта</p>
        <div class="card-body">
          <h4 class="card-title">{{ stats.individual + stats.pair + stats.team }}</h4>      
        </div>
      </div>
    </div>
    <div class="col">
      <div class="card">
        <p class="card-header">Индивидуальных</p>
        <div class="card-body">
          <h4 class="card-title">{{ stats.individual }}</h4>      
        </div>
      </div>
    </div>
    <div class="col">
      <div class="card">
        <p class="card-header">Парных</p>
        <div class="card-body">
          <h4 class="card-title">{{ stats.pair  }}</h4>      
        </div>
      </div>
    </div>
    <div class="col">
      <div class="card">
        <p class="card-header">Командных</p>
        <div class="card-body">
          <h4 class="card-title">{{ stats.team }}</h4>      
        </div>
      </div>
    </div>
  </div>
  <form @submit.prevent.stop="onSportsToAdd" style="margin-bottom: 15px; margin-top: 15px;">
    <div class="row">
      <div class="col">
        <div class="form-floating">
          <input
            type="text"
            class="form-control"
            v-model="sportToAdd.name"
            required
          />
          <label for="floatingInput">Спорт</label>
        </div>
      </div>
      <div class="col">
        <div class="form-floating">
          <select class="form-select" v-model="sportToAdd.type" required>
            <option :value="t.value" v-for="t in sportsTypeList">
              {{ t.name }}
            </option>
          </select>
          <label for="floatingInput">Тип</label>
        </div>
      </div>
      <div class="col-auto">
        <button class="btn btn-primary">Добавить</button>
      </div>
    </div>
  </form>
  <!-- <div class="form-field" style="margin-bottom: 10px;">
    <label for="fieldSelect" class="form-label">Тип спорта
    </label>
    <select class="form-control" id="fieldSelect">
      <option selected>Choose one…</option>
      <option v-for="s in sportsTypeList" :value="s.value">{{ s.name }}</option>
    </select>
  </div> -->

  <div class="row g-2 mb-3">
    <div class="col-md-4">
      <select v-model="filterColumn" class="form-select" aria-label="Столбец для фильтрации">
        <option value="id">ID</option>
        <option value="name">Название</option>
        <option value="type">Тип</option>
      </select>
    </div>
    <div class="col-md-8">
      <input v-model="filterValue" class="form-control" placeholder="Поиск" />
    </div>
  </div>

  <table class="table" style="width: 100%;">
    <thead>
      <tr>
        <th scope="col">#</th>
        <th scope="col">Название</th>
        <th scope="col">Тип</th>
        <th scope="col">Действия</th>
      </tr>
    </thead>
    <tbody>
      <tr v-for="item in sportsFiltered"">
        <th scope="row">{{ item.id }}</th>
        <td>{{ item.name }}</td>
        <td>{{ item.type }}</td>
        <td style="width: 1%; white-space: nowrap;">    
          <div style="display: flex; justify-content: space-between; gap: 5px">
            <button
              class="btn btn-success"
              @click="onSportEditClick(item)"
              data-bs-toggle="modal"
              data-bs-target="#editSportsModal"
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

  <div class="modal fade" id="editSportsModal" tabindex="-1">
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
                  v-model="sportToEdit.name"
                />
                <label for="floatingInput">Фио</label>
              </div>
            </div>
            <div class="col-auto">
              <div class="form-floating">
                <select class="form-select" v-model="sportToEdit.type">
                  <option :value="t.value" v-for="t in sportsTypeList">
                    {{ t.name }}
                  </option>
                </select>
                <label for="floatingInput">Тип</label>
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
            @click="onUpdateSport"
          >
            Сохранить
          </button>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped></style>
