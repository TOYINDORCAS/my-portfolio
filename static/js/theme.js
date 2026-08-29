// ---------------------------------------------------------
// Theme switching (persisted in localStorage)
// ---------------------------------------------------------
(function () {
  const root = document.documentElement;
  const buttons = document.querySelectorAll("[data-theme-choice]");
  const STORAGE_KEY = "portfolio-theme";

  function applyTheme(theme) {
    root.setAttribute("data-theme", theme);
    buttons.forEach((btn) => {
      btn.classList.toggle("active", btn.dataset.themeChoice === theme);
    });
    localStorage.setItem(STORAGE_KEY, theme);
  }

  buttons.forEach((btn) => {
    btn.addEventListener("click", () => applyTheme(btn.dataset.themeChoice));
  });

  const saved = localStorage.getItem(STORAGE_KEY);
  const preferred = saved || (
    window.matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light"
  );
  applyTheme(preferred);
})();

// ---------------------------------------------------------
// Hero role rotator — cross-fades between role labels
// ---------------------------------------------------------
(function () {
  const wrapper = document.getElementById("role-rotator");
  if (!wrapper) return;

  const tags = Array.from(wrapper.querySelectorAll(".role-tag"));
  if (tags.length < 2) return;

  const prefersReducedMotion = window.matchMedia(
    "(prefers-reduced-motion: reduce)"
  ).matches;
  if (prefersReducedMotion) return;

  let index = 0;
  setInterval(() => {
    tags[index].classList.remove("is-active");
    index = (index + 1) % tags.length;
    tags[index].classList.add("is-active");
  }, 2200);
})();
