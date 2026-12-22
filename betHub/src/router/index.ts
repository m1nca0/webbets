import { createRouter, createWebHistory } from 'vue-router'
import useProfileStore from '@/stores/profileStore'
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
      component: MainPage,
      meta: { adminOnly: true }
    },
    {
      path: '/login',
      name: 'LoginPage',
      component: LoginPage
    },
    {
      path: '/outcome',
      name: 'OutcomeView',
      component: OutcomeView,
    },
    {
      path: '/bet',
      name: 'BetView',
      component: BetView
    },
    {
      path: '/event',
      name: 'EventView',
      component: EventView,
    },
    {
      path: '/team',
      name: 'TeamView',
      component: TeamView,
      meta: { adminOnly: true }
    },
    {
      path: '/tournamet',
      name: 'TournametView',
      component: TournametView,
      meta: { adminOnly: true }
    },
    {
      path: '/sport',
      name: 'SportsView',
      component: SportsView,
      meta: { adminOnly: true }
    },
    {
      path: '/totp',
      name: 'TOTPPage',
      component: TOTPPage
    }
  ]
})

router.beforeEach(async (to) => {
  const profileStore = useProfileStore()
  await profileStore.fetchMe()

  if (to.name === 'LoginPage') {
    return profileStore.isAuthenticated ? { name: 'BetView' } : true
  }

  if (!profileStore.isAuthenticated) {
    return { name: 'LoginPage' }
  }

  if (to.meta.adminOnly && !profileStore.isSuperuser) {
    return { name: 'BetView' }
  }

  return true
})

export default router
