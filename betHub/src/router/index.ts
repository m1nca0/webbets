import { createRouter, createWebHistory } from 'vue-router'
import SportsView from '@/views/SportsView.vue'
import OutcomeView from '@/views/OutcomeView.vue'
import BetView from '@/views/BetView.vue'
import EventView from '@/views/EventView.vue'
import TeamView from '@/views/TeamView.vue'
import TournametView from '@/views/TournametView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'SportsView',
      component: SportsView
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
    }
  ]
})

export default router
