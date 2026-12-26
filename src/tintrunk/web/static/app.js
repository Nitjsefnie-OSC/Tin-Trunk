"use strict";

// Messages come from other people and can contain HTML, so this file uses textContent and never
// innerHTML.

const $ = (id) => document.getElementById(id);

// Keep the token in memory only, and take it out of the address bar and the history.
const token = new URLSearchParams(location.search).get("token") || "";
history.replaceState(null, "", "/");

function add(parent, tag, text, className) {
  const e = document.createElement(tag);
  e.textContent = text;
  if (className) e.className = className;
  parent.append(e);
  return e;
}

async function call(path, body) {
  const res = await fetch("/api/" + path, {
    method: "POST",
    headers: { "X-Trunk-Token": token },
    body: JSON.stringify(body),
  });
  if (!res.ok) throw new Error(await res.text());
  return res;
}

function show(hits) {
  $("results").replaceChildren();
  $("message").textContent = hits.length ? hits.length + " messages" : "No message found.";
  let list;
  let others = false;
  for (const hit of hits) {
    if (hit.level > 1 && !others) {
      others = true;
      list = null;
      add($("results"), "h2", "Other spellings");
    }
    list = list || add($("results"), "ol", "");
    const li = add(list, "li", "");
    add(li, "p", hit.sender + " in " + hit.chat, "who");
    add(li, "p", new Date(hit.sent_at).toLocaleString() + ", " + hit.app, "when");
    add(li, "p", hit.body, "body");
  }
}

$("search").addEventListener("submit", async (e) => {
  e.preventDefault();
  try {
    const res = await call("search", Object.fromEntries(new FormData(e.target)));
    show(await res.json());
  } catch (err) {
    $("results").replaceChildren();
    $("message").textContent = err.message;
  }
});

$("quit").addEventListener("click", async () => {
  try {
    await call("quit", {});
    document.querySelector("main").replaceChildren();
    add(document.querySelector("main"), "p", "Tin Trunk has stopped. You can close this tab.");
    $("quit").hidden = true;
  } catch (err) {
    $("message").textContent = err.message;
  }
});
