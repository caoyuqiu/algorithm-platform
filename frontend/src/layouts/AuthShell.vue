<script setup lang="ts">
</script>

<template>
  <div class="auth-scene">
    <div class="auth-inner">
      <section class="auth-intro">
        <router-link class="brand" to="/login">
          <span class="brand-mark">A</span>
          <span>AlgoJudge<small>算法在线评测</small></span>
        </router-link>

        <div class="auth-pill">多语言在线判题 · 逐测试点反馈</div>

        <h1>把每一道题，<br /><em>跑成 AC。</em></h1>
        <p>
          覆盖 C / C++ / Java / Python，提交后在隔离容器中编译运行，
          按全部测试点返回结果、用时与内存。
        </p>

        <div class="auth-points">
          <span>多语言判题</span>
          <span>逐用例结果</span>
          <span>排名与比赛</span>
          <span>题解社区</span>
        </div>
      </section>

      <section class="auth-card">
        <div class="auth-mobile-brand">
          <router-link class="brand" to="/login">
            <span class="brand-mark">A</span>
            <span>AlgoJudge<small>算法在线评测</small></span>
          </router-link>
        </div>
        <div class="auth-form">
          <slot />
        </div>
      </section>
    </div>

    <footer class="auth-scene-footer">AlgoJudge · 算法在线评测系统</footer>
  </div>
</template>
