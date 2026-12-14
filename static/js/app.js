// AM Express - small progressive enhancements (no framework needed).
document.addEventListener("DOMContentLoaded", () => {
  // Auto-hide success/info alerts after 5 seconds so pages stay tidy.
  document.querySelectorAll(".alert").forEach((alert) => {
    setTimeout(() => {
      alert.style.opacity = "0";
      alert.style.transition = "opacity 0.4s ease";
      setTimeout(() => alert.remove(), 400);
    }, 5000);
  });

  // Confirm before any destructive submit (suspend/reactivate, reject).
  document.querySelectorAll("form.inline").forEach((form) => {
    form.addEventListener("submit", (event) => {
      if (!window.confirm("Are you sure?")) {
        event.preventDefault();
      }
    });
  });
});