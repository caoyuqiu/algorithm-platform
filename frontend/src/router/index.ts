import { createRouter, createWebHistory } from "vue-router";
import { fetchBootstrapStatus } from "../api/auth";
import { getToken } from "../api/http";
import AdminContestView from "../views/AdminContestView.vue";
import CommunityView from "../views/CommunityView.vue";
import ContestDetailView from "../views/ContestDetailView.vue";
import ContestsView from "../views/ContestsView.vue";
import ForgotPasswordView from "../views/ForgotPasswordView.vue";
import HomeView from "../views/HomeView.vue";
import LoginView from "../views/LoginView.vue";
import MessagesView from "../views/MessagesView.vue";
import ProblemsView from "../views/ProblemsView.vue";
import ProblemDetailView from "../views/ProblemDetailView.vue";
import ProfileView from "../views/ProfileView.vue";
import RankingView from "../views/RankingView.vue";
import RegisterView from "../views/RegisterView.vue";
import SettingsView from "../views/SettingsView.vue";
import SetupView from "../views/SetupView.vue";
import SubmissionResultView from "../views/SubmissionResultView.vue";

const router = createRouter({
  history: createWebHistory(),
  scrollBehavior: () => ({ top: 0 }),
  routes: [
    { path: "/", name: "home", component: HomeView },
    { path: "/home", redirect: "/" },
    { path: "/setup", name: "setup", component: SetupView, meta: { public: true } },
    { path: "/login", name: "login", component: LoginView, meta: { public: true, guestOnly: true } },
    { path: "/register", name: "register", component: RegisterView, meta: { public: true, guestOnly: true } },
    { path: "/forgot-password", name: "forgot-password", component: ForgotPasswordView, meta: { public: true, guestOnly: true } },
    { path: "/problems", name: "problems", component: ProblemsView, meta: { public: true } },
    { path: "/problems/:problemNo", name: "problem-detail", component: ProblemDetailView, meta: { public: true } },
    { path: "/submissions/:id", name: "submission-result", component: SubmissionResultView },
    {
      path: "/contests",
      name: "contests",
      component: ContestsView,
      meta: { public: true }
    },
    {
      path: "/contests/:id",
      name: "contest-detail",
      component: ContestDetailView,
      meta: { public: true }
    },
    {
      path: "/admin/contests",
      name: "admin-contests",
      component: AdminContestView,
      meta: { moduleTitle: "比赛管理", moduleDesc: "创建比赛、配置赛题并发布给用户。" }
    },
    {
      path: "/ranking",
      name: "ranking",
      component: RankingView,
      meta: { public: true }
    },
    {
      path: "/community",
      name: "community",
      component: CommunityView,
      meta: { public: true, moduleTitle: "社区", moduleDesc: "题解、讨论、点赞评论与关注动态。" }
    },
    { path: "/profile", name: "profile", component: ProfileView, meta: { moduleTitle: "个人中心", moduleDesc: "个人资料、提交记录与收藏。" } },
    { path: "/users/:userId", name: "user-profile", component: ProfileView, meta: { public: true, moduleTitle: "用户主页", moduleDesc: "用户公开资料与做题统计。" } },
    { path: "/settings", name: "settings", component: SettingsView, meta: { moduleTitle: "账号设置", moduleDesc: "基本资料与账号安全设置。" } },
    { path: "/messages", name: "messages", component: MessagesView, meta: { moduleTitle: "消息中心", moduleDesc: "回复、点赞、比赛提醒与系统公告。" } },
    { path: "/:pathMatch(.*)*", redirect: "/" }
  ]
});

/** 初始化状态只探测一次；完成后由页面整页刷新，避免缓存过期。 */
let bootstrapChecked = false;
let systemInitialized = true;

router.beforeEach(async (to) => {
  if (!bootstrapChecked) {
    try {
      const status = await fetchBootstrapStatus();
      systemInitialized = status.initialized;
      bootstrapChecked = true;
    } catch {
      /* 后端未就绪时放行，避免白屏 */
    }
  }

  if (!systemInitialized && to.path !== "/setup") {
    return { path: "/setup" };
  }
  if (systemInitialized && to.path === "/setup") {
    return { path: "/" };
  }

  const token = getToken();
  if (to.meta.guestOnly && token) {
    return { path: "/" };
  }
  if (!to.meta.public && !token) {
    return { path: "/login", query: { redirect: to.fullPath } };
  }
  return true;
});

export default router;
