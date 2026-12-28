// Shared behaviour for every page: navigation, back to top, project filters, contact form.
"use strict";

const $ = (selector, root = document) => root.querySelector(selector);
const $$ = (selector, root = document) => [...root.querySelectorAll(selector)];

/* ---------- Mobile menu ---------- */
const menuButton = $(".menu-button");
const nav = $(".nav");

function setMenu(open) {
  nav.classList.toggle("open", open);
  menuButton.setAttribute("aria-expanded", String(open));
  menuButton.textContent = open ? "Close" : "Menu";
}

if (menuButton && nav) {
  menuButton.addEventListener("click", () => setMenu(!nav.classList.contains("open")));
  nav.addEventListener("click", (event) => {
    if (event.target.closest("a")) setMenu(false);
  });
  document.addEventListener("keydown", (event) => {
    if (event.key === "Escape" && nav.classList.contains("open")) {
      setMenu(false);
      menuButton.focus();
    }
  });
}

/* ---------- Active section and back to top ---------- */
const toTop = $(".to-top");
const sectionLinks = $$('.nav a[href^="#"], .toc a[href^="#"]');
const sections = sectionLinks.map((link) => document.getElementById(link.hash.slice(1))).filter(Boolean);

function onScroll() {
  if (toTop) toTop.hidden = window.scrollY < 600;
  if (!sections.length) return;
  // The current section is the last one whose top has passed the upper third of the screen
  const atEnd = window.innerHeight + window.scrollY >= document.documentElement.scrollHeight - 4;
  let current = null;
  for (const section of sections) {
    if (section.getBoundingClientRect().top <= window.innerHeight / 3) current = section;
  }
  if (atEnd) current = sections[sections.length - 1];
  for (const link of sectionLinks) {
    if (current && link.hash === "#" + current.id) link.setAttribute("aria-current", "true");
    else link.removeAttribute("aria-current");
  }
}
window.addEventListener("scroll", onScroll, { passive: true });
window.addEventListener("resize", onScroll);
onScroll();

if (toTop) {
  toTop.addEventListener("click", () => {
    window.scrollTo({ top: 0 });
    $(".brand").focus({ preventScroll: true });
  });
}

/* ---------- Project filters ---------- */
const cards = $$(".card");
const chosen = { category: "all", tech: "all" };

function filterProjects() {
  let shown = 0;
  for (const card of cards) {
    const match = (chosen.category === "all" || card.dataset.category === chosen.category) &&
      (chosen.tech === "all" || card.dataset.tech.split(" ").includes(chosen.tech));
    card.hidden = !match;
    if (match) shown += 1;
  }
  $("#no-projects").hidden = shown > 0;
  $("#project-count").textContent = `Showing ${shown} of ${cards.length} projects`;
  for (const button of $$("[data-filter]")) {
    button.setAttribute("aria-pressed", String(chosen[button.dataset.filter] === button.dataset.value));
  }
}

for (const button of $$("[data-filter]")) {
  button.addEventListener("click", () => {
    chosen[button.dataset.filter] = button.dataset.value;
    filterProjects();
  });
}

const resetButton = $("#reset-filters");
if (resetButton) {
  resetButton.addEventListener("click", () => {
    chosen.category = chosen.tech = "all";
    filterProjects();
    $("[data-filter]").focus();
  });
}

/* ---------- Contact form ----------
   There is no server. A valid form prepares an email that the visitor sends themselves,
   and the page never claims that a message was sent. */
const form = $("#contact-form");

const rules = {
  name: (value) => (value ? "" : "Enter your name."),
  email: (value) => {
    if (!value) return "Enter your email address.";
    return /^[^\s@]+@[^\s@]+\.[^\s@]{2,}$/.test(value) ? "" : "Enter an email address like name@example.com.";
  },
  subject: (value) => (value ? "" : "Enter a subject."),
  message: (value) => {
    if (!value) return "Write a message.";
    return value.length >= 10 ? "" : "Write at least 10 characters.";
  },
};

function validateField(name) {
  const input = form.elements[name];
  const message = rules[name](input.value.trim());
  $(`#${name}-error`).textContent = message;
  if (message) input.setAttribute("aria-invalid", "true");
  else input.removeAttribute("aria-invalid");
  return !message;
}

if (form) {
  const ready = $("#form-ready");
  const failed = $("#form-failed");
  let prepared = "";

  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const invalid = Object.keys(rules).filter((name) => !validateField(name));
    failed.hidden = invalid.length === 0;
    ready.hidden = invalid.length > 0;
    if (invalid.length) {
      failed.textContent = invalid.length === 1
        ? "One field needs your attention. Nothing you typed was lost."
        : `${invalid.length} fields need your attention. Nothing you typed was lost.`;
      form.elements[invalid[0]].focus();
      return;
    }
    const value = (name) => form.elements[name].value.trim();
    const body = `${value("message")}\n\n${value("name")}\n${value("email")}`;
    prepared = `Subject: ${value("subject")}\n\n${body}`;
    $("#open-email").href = `mailto:${form.dataset.to}?subject=${encodeURIComponent(value("subject"))}&body=${encodeURIComponent(body)}`;
    $("#copy-status").textContent = "";
    ready.focus();
  });

  form.addEventListener("input", (event) => {
    ready.hidden = true; // the prepared email no longer matches the form
    if (event.target.getAttribute("aria-invalid")) validateField(event.target.name);
  });

  $("#copy-message").addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(prepared);
      $("#copy-status").textContent = "Message copied. Paste it into any email.";
    } catch {
      $("#copy-status").textContent = "Copying is blocked in this browser. Select the text in the form instead.";
    }
  });
}
