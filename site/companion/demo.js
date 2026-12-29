// The playground is an offline sample, NOT a model client. Only this file
// supplies a simulated stream. Replace it with the host's lifecycle events.
(function (root) {
  "use strict";
  const labels = {
    zh: {
      local: "本地演示 · 不发送消息", quiet: "静态演示 · 不发送消息", scenario: "回复场景",
      missing: "角色图集加载失败，请切换视图后重试。",
      normal: "标准回复", short: "瞬时回复", failure: "异常演示",
      idle: "等你提问", typing: "正在输入", waiting: "等待回复", answering: "正在回答",
      done: "回答完成", stopped: "已停止", error: "演示中断",
      hint: "输入几个字，或直接发送示例问题…", ask: "模拟提问", retry: "重试",
      cancel: "停止", finish: "立即完成", replace: "重新提问",
      question: "刚才那颗星星去哪儿了？",
      intro: "我在看电脑。发个问题试试，看我能不能追上那颗星！",
      answer: "它躲到屏幕另一边了！我绕过第一个弯，它又往回跑。等我追到它，就回来陪你。",
      cancelled: "已停止本次演示。可以继续输入。", failed: "这是一次模拟异常。点「重试」可重新播放正常回复。"
    },
    en: {
      local: "Local demo · nothing is sent", quiet: "Still demo · nothing is sent", scenario: "Reply scenario",
      missing: "Art unavailable. Switch views and return to retry.",
      normal: "Standard reply", short: "Instant reply", failure: "Simulate error",
      idle: "Ready", typing: "Typing", waiting: "Waiting", answering: "Answering",
      done: "Complete", stopped: "Stopped", error: "Interrupted",
      hint: "Type here or send the sample question…", ask: "Try it", retry: "Retry",
      cancel: "Stop", finish: "Finish now", replace: "Ask again",
      question: "Where did that star go?",
      intro: "I’m at my laptop. Send a question to see if I can catch that star!",
      answer: "There it goes, behind the screen! It doubled back at the bend. I’ll be right back once I catch it.",
      cancelled: "Stopped. You can keep typing.", failed: "Simulated error. Retry to play a normal reply."
    }
  };

  function mount(stage, settings) {
    const $ = id => stage.querySelector("#orbit-" + id);
    const controls = new AbortController();
    const listen = (el, type, callback) => el.addEventListener(type, callback, {signal: controls.signal});
    let locale = labels[settings.lang], generation = 0, active = "", timer = 0;
    let composition = false, question = "", progress = 0, result = "intro";
    const input = $("input");
    const reduced = matchMedia("(prefers-reduced-motion: reduce)");
    let still = settings.still, failed = false;
    function caption() {
      $("note").textContent = failed ? locale.missing : still || reduced.matches ? locale.quiet : locale.local;
    }
    const player = root.GeminiCompanion.attach($("canvas"), {
      ...settings, onState: status, onMissing: () => { failed = true; caption(); }
    });
    listen(reduced, "change", caption);

    function status(phase) {
      stage.dataset.phase = phase;
      $("status").textContent = locale[phase];
    }
    function buttons() {
      $("finish").hidden = $("cancel").hidden = !active;
      $("send").textContent = active ? locale.replace : result === "failed" ? locale.retry : locale.ask;
      $("send").hidden = !!active && !input.value.trim();
      $("send").disabled = composition || $("send").hidden;
      $("scenario").disabled = !!active;
    }
    function drawText() {
      const prompt = question || locale.question;
      const answer = result === "answer" ?
        locale.answer.slice(0, Math.ceil(locale.answer.length * progress)) : locale[result];
      if ($("question").textContent !== prompt) $("question").textContent = prompt;
      if ($("answer").textContent !== answer) $("answer").textContent = answer;
    }
    function configure(options) {
      locale = labels[options.lang];
      still = options.still;
      player.setTheme(options);
      caption();
      for (const el of stage.querySelectorAll("[data-label]")) el.textContent = locale[el.dataset.label];
      input.placeholder = locale.hint;
      input.setAttribute("aria-label", locale.hint);
      $("scenario").setAttribute("aria-label", locale.scenario);
      status(player.status().phase);
      buttons();
      drawText();
    }
    function end(event) {
      if (!active) return;
      clearTimeout(timer);
      player[event](active);
      active = "";
      result = event === "cancel" ? "cancelled" : event === "fail" ? "failed" : "answer";
      progress = 1;
      drawText();
      buttons();
    }

    function send(e) {
      e.preventDefault();
      if (composition || $("send").disabled) return;
      clearTimeout(timer);
      const previous = active;
      const retry = !input.value.trim() && result === "failed" && $("scenario").value === "failure";
      if (retry) $("scenario").value = "normal";
      else question = input.value.trim();
      const scenario = $("scenario").value;
      input.value = "";
      const id = active = "sample-" + (++generation);
      // Register the replacement first: no spurious landing between turns.
      player.start(id);
      if (previous) player.cancel(previous);
      progress = 0;
      result = "answer";
      drawText();
      buttons();
      const start = performance.now();
      function next() {
        if (active !== id) return;
        const elapsed = performance.now() - start;
        if (scenario === "failure") return end("fail");
        if (scenario === "short" || elapsed >= 7100) return end("finish");
        player.chunk(id);
        progress = Math.min(1, elapsed / 7100);
        drawText();
        timer = setTimeout(next, document.hidden ? 7100 - elapsed : 112);
      }
      timer = setTimeout(next, scenario === "short" ? 90 : scenario === "failure" ? 1450 : 540);
    }

    function edit() {
      if (!composition) player.input(!!input.value.trim());
      buttons();
    }
    listen(input, "compositionstart", () => { composition = true; buttons(); });
    listen(input, "compositionend", () => { composition = false; edit(); });
    listen(input, "input", edit);
    listen(input, "blur", () => { composition = false; player.input(false); buttons(); });
    listen(input, "keydown", e => {
      if (e.isComposing || composition || e.keyCode === 229) return;
      if (e.key === "Enter" && e.repeat) e.preventDefault();
      if (e.key === "Escape" && active) { e.preventDefault(); end("cancel"); }
    });
    listen($("form"), "submit", send);
    listen($("finish"), "click", () => end("finish"));
    listen($("cancel"), "click", () => end("cancel"));
    configure(settings);
    return { configure, destroy() {
      controls.abort();
      clearTimeout(timer);
      active = "";
      player.destroy();
      input.value = $("answer").textContent = $("question").textContent = "";
      $("send").hidden = false;
      $("send").disabled = true;
      $("finish").hidden = $("cancel").hidden = true;
    }};
  }
  root.GeminiDemo = { mount };
})(window);
