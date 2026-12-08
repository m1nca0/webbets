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
  picture: string | null;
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
const tournametToEdit = ref<{
  id: number;
  name: string;
  sport: number;
  country: string;
  picture: string | null;
}>({
  id: 0,
  name: "",
  sport: 0,
  country: "",
  picture: null,
});
const tournamets = ref<Tournamet[]>([]);
const sports = ref<Sport[]>([]);

const tournametPictureRef = ref<HTMLInputElement | null>(null);
const tournametAddImageUrl = ref<string | null>(null);
const tournametEditPictureRef = ref<HTMLInputElement | null>(null);
const tournametEditImageUrl = ref<string | null>(null);

async function fetchPageData() {
  const [tournametResponse, sportResponse] = await Promise.all([
    axios.get("/api/tournamet/"),
    axios.get("/api/sports/"),
  ]);
  tournamets.value = tournametResponse.data;
  sports.value = sportResponse.data;
}

async function onTournametsToAdd() {
  const formData = new FormData();
  const picture = tournametPictureRef.value?.files?.[0];
  if (!picture) {
    throw new Error("Не выбрано изображение турнира.");
  }
  formData.append("picture", picture);
  formData.set("name", tournametToAdd.value.name);
  formData.set("sport", String(tournametToAdd.value.sport));
  formData.set("country", tournametToAdd.value.country);

  await axios.post("/api/tournamet/", formData, {
    headers: {
      "Content-Type": "multipart/form-data",
    },
  });
  await fetchPageData();
}

async function onRemoveClick(tournamet: Tournamet) {
  await axios.delete(`/api/tournamet/${tournamet.id}/`);
  await fetchPageData();
}

async function onTournametEditClick(tournamet: Tournamet) {
  tournametToEdit.value = { ...tournamet };
  tournametEditImageUrl.value = tournamet.picture;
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

  const picture = tournametEditPictureRef.value?.files?.[0];
  if (picture) {
    formData.set("picture", picture);
  }

  await axios.patch(`/api/tournamet/${id}/`, formData, {
    headers: {
      "Content-Type": "multipart/form-data",
    },
  });
  await fetchPageData();
}

function tournametAddPictureChange() {
  const picture = tournametPictureRef.value?.files?.[0];
  if (picture) {
    tournametAddImageUrl.value = URL.createObjectURL(picture);
  }
}

function tournametEditPictureChange() {
  const picture = tournametEditPictureRef.value?.files?.[0];
  if (picture) {
    tournametEditImageUrl.value = URL.createObjectURL(picture);
  }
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
        <input
          type="file"
          class="form-control"
          ref="tournametPictureRef"
          required
          accept="image/*"
          @change="tournametAddPictureChange"
        />
      </div>
      <div class="col-auto">
        <img
          v-if="tournametAddImageUrl"
          :src="tournametAddImageUrl"
          style="max-height: 60px"
          alt="Изображение турнира"
        />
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
        <div v-show="item.picture">
          <button
            type="button"
            class="btn p-0 border-0"
            data-bs-toggle="modal"
            :data-bs-target="`#tournametPictureModal-${item.id}`"
            :aria-label="`Открыть изображение турнира ${item.name}`"
          >
            <img
              :src="item.picture || undefined"
              style="max-height: 60px"
              alt=""
            />
          </button>
        </div>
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
    <div
      class="modal fade"
      :id="`tournametPictureModal-${item.id}`"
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
              :alt="`Изображение турнира ${item.name}`"
              @click.stop
            />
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
            <div class="col-12" style="margin-top: 15px">
              <input
                type="file"
                class="form-control"
                ref="tournametEditPictureRef"
                accept="image/*"
                @change="tournametEditPictureChange"
              />
              <img
                v-if="tournametEditImageUrl"
                :src="tournametEditImageUrl"
                style="max-height: 60px; margin-top: 10px"
                alt="Изображение турнира"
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