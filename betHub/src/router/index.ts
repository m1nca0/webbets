import { createRouter, createWebHistory } from 'vue-router'
import SportsView from '@/views/SportsView.vue'
import OutcomeView from '@/views/OutcomeView.vue'
import BetView from '@/views/BetView.vue'
import EventView from '@/views/EventView.vue'
import TeamView from '@/views/TeamView.vue'
import TournametView from '@/views/TournametView.vue'
// @ts-expect-error Vue single-file component types are provided by the Vue tooling.
import LoginPage from '@/pages/LoginPage.vue'
// @ts-expect-error Vue single-file component types are provided by the Vue tooling.
import MainPage from '@/pages/MainPage.vue'
// @ts-expect-error Vue single-file component types are provided by the Vue tooling.
import TOTPPage from '@/pages/TOTPPage.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'MainPage',
      component: MainPage
    },
    {
      path: '/login',
      name: 'LoginPage',
      component: LoginPage
    },
    {
      path: '/outcome',
      name: 'OutcomeView',
      component: OutcomeView
    },
    {
      path: '/bet',
      name: 'BetView',
      component: BetView
    },
    {
      path: '/event',
      name: 'EventView',
      component: EventView
    },
    {
      path: '/team',
      name: 'TeamView',
      component: TeamView
    },
    {
      path: '/tournamet',
      name: 'TournametView',
      component: TournametView
    },
    {
      path: '/sport',
      name: 'SportsView',
      component: SportsView
    },
    {
      path: '/totp',
      name: 'TOTPPage',
      component: TOTPPage
    }
  ]
})

export default router
