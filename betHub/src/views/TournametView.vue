<script setup lang="ts">
import { onBeforeMount, onBeforeUnmount, ref, computed, watch } from "vue";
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
  picture: string | null;
  photos: TournametPhoto[];
}

interface TournametPhoto {
  id: number;
  picture: string;
}

interface Sport {
  id: number;
  name: string;
}

interface PendingPicture {
  file: File;
  previewUrl: string;
}

const tournametToAdd = ref<{ name: string; sport: number; country: string }>({
  name: "",
  sport: 0,
  country: "",
});
const tournametToEdit = ref<{
  id: number;
  name: string;
  sport: number;
  country: string;
}>({
  id: 0,
  name: "",
  sport: 0,
  country: "",
});
const tournamets = ref<Tournamet[]>([]);
const filterColumn = ref("name");
const filterValue = ref("");
const sports = ref<Sport[]>([]);

const tournametStats = ref<{
  total_tournaments: number;
}>({
  total_tournaments: 0
});

const page = ref(0);
const pageItemsCount = ref(10);
const pagesCount = computed(() => {
  return Math.max(1, Math.ceil(filteredTournametRows.value.length / pageItemsCount.value));
});

function getTournametFilterValue(tournamet: Tournamet): string {
  switch (filterColumn.value) {
    case "id":
      return String(tournamet.id);

    case "name":
      return tournamet.name;

    case "sport_name":
      return tournamet.sport_name || "";

    case "country":
      return tournamet.country;

    default:
      return "";
  }
}

const filteredTournametRows = computed(() => {
  const search = filterValue.value.trim().toLowerCase();

  if (!search) {
    return tournamets.value;
  }

  return tournamets.value.filter((tournamet) =>
    getTournametFilterValue(tournamet).toLowerCase().includes(search),
  );
});

const tournametsFiltered = computed(() => {
  const start = page.value * pageItemsCount.value;
  const end = start + pageItemsCount.value;
  return filteredTournametRows.value.slice(start, end);
});

watch([filterColumn, filterValue], () => {
  page.value = 0;
});

const tournametPictureRef = ref<HTMLInputElement | null>(null);
const tournametAddPictures = ref<PendingPicture[]>([]);
const tournametEditPictureRef = ref<HTMLInputElement | null>(null);
const tournametEditPictures = ref<PendingPicture[]>([]);

async function fetchPageData() {
  const [tournametResponse, sportResponse] = await Promise.all([
    axios.get("/api/tournamet/"),
    axios.get("/api/sports/"),
  ]);
  tournamets.value = tournametResponse.data;
  page.value = 0;
  sports.value = sportResponse.data;
}

async function fetchTournametStats() {
  const r = await axios.get("/api/tournamet/stats")
  tournametStats.value = r.data;
}

async function onTournametsToAdd() {
  const formData = new FormData();
  if (tournametAddPictures.value.length === 0) {
    throw new Error("Не выбрано ни одной фотографии турнира.");
  }
  tournametAddPictures.value.forEach(({ file }) => formData.append("pictures", file));
  formData.set("name", tournametToAdd.value.name);
  formData.set("sport", String(tournametToAdd.value.sport));
  formData.set("country", tournametToAdd.value.country);

  await axios.post("/api/tournamet/", formData, {
    headers: {
      "Content-Type": "multipart/form-data",
    },
  });
  clearPendingPictures(tournametAddPictures);
  await fetchPageData();
  await fetchTournametStats();
}

async function onRemoveClick(tournamet: Tournamet) {
  await axios.delete(`/api/tournamet/${tournamet.id}/`);
  await fetchPageData();
  await fetchTournametStats();
}

async function onTournametEditClick(tournamet: Tournamet) {
  tournametToEdit.value = { ...tournamet };
  clearPendingPictures(tournametEditPictures);
  if (tournametEditPictureRef.value) {
    tournametEditPictureRef.value.value = "";
  }
}

async function onUpdateTournamet() {
  const { id, name, sport, country } = tournametToEdit.value;
  const formData = new FormData();
  formData.set("name", name);
  formData.set("sport", String(sport));
  formData.set("country", country);

  tournametEditPictures.value.forEach(({ file }) => formData.append("pictures", file));

  await axios.patch(`/api/tournamet/${id}/`, formData, {
    headers: {
      "Content-Type": "multipart/form-data",
    },
  });
  clearPendingPictures(tournametEditPictures);
  await fetchPageData();
  await fetchTournametStats();
}

function tournametAddPictureChange() {
  addSelectedPictures(tournametAddPictures, tournametPictureRef.value);
}

function tournametEditPictureChange() {
  addSelectedPictures(tournametEditPictures, tournametEditPictureRef.value);
}

function addSelectedPictures(target: typeof tournametAddPictures, input: HTMLInputElement | null) {
  const files = Array.from(input?.files ?? []);
  target.value = [
    ...target.value,
    ...files.map((file) => ({ file, previewUrl: URL.createObjectURL(file) })),
  ];
  if (input) {
    input.value = "";
  }
}

function clearPendingPictures(target: typeof tournametAddPictures) {
  target.value.forEach(({ previewUrl }) => URL.revokeObjectURL(previewUrl));
  target.value = [];
}

onBeforeMount(async () => {
  await fetchPageData();
  await fetchTournametStats();
});

onBeforeUnmount(() => {
  clearPendingPictures(tournametAddPictures);
  clearPendingPictures(tournametEditPictures);
});
</script>

<template>
  <div class="row">
    <div class="col">
      <div class="card">
        <p class="card-header">Всего турниров</p>
        <div class="card-body">
          <h4 class="card-title">{{ tournametStats.total_tournaments }}</h4>
        </div>
      </div>
    </div>
  </div>
  <form @submit.prevent.stop="onTournametsToAdd" style="margin-bottom: 15px; margin-top: 15px;">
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
      <div class="col">
        <input
          type="file"
          class="form-control"
          ref="tournametPictureRef"
          multiple
          accept="image/*"
          @change="tournametAddPictureChange"
        />
      </div>
      <div v-if="tournametAddPictures.length" class="col-12 d-flex flex-wrap gap-2">
        <img
          v-for="(picture, index) in tournametAddPictures"
          :key="picture.previewUrl"
          :src="picture.previewUrl"
          style="max-height: 60px"
          :alt="`Предпросмотр фотографии ${index + 1}`"
        />
      </div>
      <div class="col">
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

  <div class="row g-2 mb-3">
    <div class="col-md-4">
      <select v-model="filterColumn" class="form-select" aria-label="Столбец для фильтрации">
        <option value="id">ID</option>
        <option value="name">Название</option>
        <option value="sport_name">Спорт</option>
        <option value="country">Страна</option>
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
        <th scope="col">Афиша</th>
        <th scope="col">Спорт</th>
        <th scope="col">Страна</th>
        <th scope="col">Действия</th>
      </tr>
    </thead>
    <tbody>
      <tr v-for="item in tournametsFiltered" :key="item.id">
        <th scope="row">{{ item.id }}</th>
        <td>{{ item.name }}</td>
        <td>
          <button
            v-if="item.photos.length"
            type="button"
            class="btn p-0 border-0"
            data-bs-toggle="modal"
            :data-bs-target="`#tournametPictureModal-${item.id}`"
            :aria-label="`Открыть фотографии турнира ${item.name}`"
          >
            <img :src="item.photos[0]?.picture" style="max-height: 60px" alt="" />
          </button>
        </td>
        <td>{{ item.sport_name || "Не указан" }}</td>
        <td>{{ item.country }}</td>
        <td style="width: 1%; white-space: nowrap;">
          <div style="display: flex; justify-content: space-between; gap: 5px">
            <button
              class="btn btn-success"
              @click="onTournametEditClick(item)"
              data-bs-toggle="modal"
              data-bs-target="#editTournametModal"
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

  <div
    v-for="item in tournamets"
    :key="`tournametPictureModal-${item.id}`"
    class="modal fade"
    :id="`tournametPictureModal-${item.id}`"
    tabindex="-1"
    aria-hidden="true"
  >
    <div class="modal-dialog modal-fullscreen">
      <div class="modal-content bg-dark">
        <button
          type="button"
          class="btn-close btn-close-white position-absolute top-0 end-0 m-3"
          data-bs-dismiss="modal"
          aria-label="Закрыть"
          style="z-index: 2"
        ></button>
        <div class="modal-body p-0">
          <div
            :id="`tournametCarousel-${item.id}`"
            class="carousel slide tournamet-carousel"
            data-bs-interval="false"
          >
            <div class="carousel-inner">
              <div
                v-for="(photo, index) in item.photos"
                :key="photo.id"
                class="carousel-item"
                :class="{ active: index === 0 }"
              >
                <img
                  :src="photo.picture"
                  class="d-block mx-auto"
                  :alt="`Фотография ${index + 1} турнира ${item.name}`"
                  
                  @click.stop
                />
              </div>
            </div>
            <template v-if="item.photos.length > 1">
              <button
                class="carousel-control-prev"
                type="button"
                :data-bs-target="`#tournametCarousel-${item.id}`"
                data-bs-slide="prev"
                :aria-label="`Предыдущая фотография турнира ${item.name}`"
              >
                <span class="carousel-control-prev-icon" aria-hidden="true"></span>
              </button>
              <button
                class="carousel-control-next"
                type="button"
                :data-bs-target="`#tournametCarousel-${item.id}`"
                data-bs-slide="next"
                :aria-label="`Следующая фотография турнира ${item.name}`"
              >
                <span class="carousel-control-next-icon" aria-hidden="true"></span>
              </button>
            </template>
          </div>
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
            <div class="col">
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
            <div class="col-12" style="margin-top: 15px">
              <input
                type="file"
                class="form-control"
                ref="tournametEditPictureRef"
                multiple
                accept="image/*"
                @change="tournametEditPictureChange"
              />
              <div
                v-if="tournametEditPictures.length"
                class="d-flex flex-wrap gap-2"
                style="margin-top: 10px"
              >
                <img
                  v-for="(picture, index) in tournametEditPictures"
                  :key="picture.previewUrl"
                  :src="picture.previewUrl"
                  style="max-height: 60px"
                  :alt="`Предпросмотр фотографии ${index + 1}`"
                />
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

<style scoped>
.tournamet-carousel,
.tournamet-carousel .carousel-inner,
.tournamet-carousel .carousel-item {
  height: 100%;
}

.tournamet-carousel .carousel-item img {
  position: absolute;
  inset: 0;
  margin: auto;
  max-width: 100vw;
  max-height: 100vh;
  object-fit: contain;
}
</style>