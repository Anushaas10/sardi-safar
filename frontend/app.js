// Sardi Safar page: send the trip, wait for the plan, show the answer.
// Text from the API is always added with textContent, never as HTML, so it
// can never run as code in the visitor's browser.

const POLL_MS = 2000;        // ask "is it ready?" every 2 seconds
const GIVE_UP_MS = 90000;    // stop asking after 90 seconds
const MAX_BAD_REPLIES = 4;   // forgive a few failed replies in a row
const START_ATTEMPTS = 4;     // how often to try starting a trip when AWS is busy
const IST_MS = 5.5 * 60 * 60 * 1000;
const DAY_MS = 24 * 60 * 60 * 1000;
const FIRST_REPLAY_DAY = "2025-11-01"; // the API refuses older days
const FOGGY_DAY = "2025-12-30";        // a good first day to replay

let lang = "en";
let lastTripId = null;       // needed to ask for the spoken summary
let lastResult = null;       // kept so we can redraw when the language changes
let waitingTimer = null;
let backtest = null;         // measured results, from backtest.json

const $ = (id) => document.getElementById(id);
const words = () => STRINGS[lang];

// --- Small helpers ---

// Make an element such as <li class="best">text</li>.
function make(tag, text = "", className = "") {
  const element = document.createElement(tag);
  element.textContent = text;
  if (className) element.className = className;
  return element;
}

// Forget the sound of the last trip.
function resetVoice() {
  $("voice").pause();
  $("voice").removeAttribute("src");
  $("voice").hidden = true;
  $("listen").hidden = false;
  $("listen").disabled = false;
  $("listen-error").textContent = "";
}

// Ask for the Hindi summary as sound, and play it.
async function onListen() {
  const tripId = lastTripId;
  $("listen").disabled = true;
  $("listen").textContent = words().listenWait;
  $("listen-error").textContent = "";
  try {
    const reply = await callApi(`/trips/${tripId}/speak`, { method: "POST" });
    if (reply.status !== 200) throw new Error("status " + reply.status);
    if (tripId !== lastTripId) return; // a newer trip was started meanwhile
    $("voice").src = "data:audio/mpeg;base64," + reply.body.audio_base64;
    $("voice").hidden = false;
    $("listen").hidden = true;
    // Some phones block automatic sound. The play button is there for them.
    await $("voice").play().catch(() => {});
  } catch {
    if (tripId === lastTripId) $("listen-error").textContent = words().listenError;
  } finally {
    $("listen").disabled = false;
    $("listen").textContent = words().listen;
  }
}

// Today in India plus some days, as "2026-12-29", wherever the visitor is.
function indiaDate(addDays = 0) {
  return new Date(Date.now() + IST_MS + addDays * DAY_MS).toISOString().slice(0, 10);
}

// "2026-12-29" -> "Tue 29 Dec" or the same in Hindi.
function dayText(isoDate) {
  const options = { weekday: "short", day: "numeric", month: "short", timeZone: "UTC" };
  const parts = {};
  new Intl.DateTimeFormat(lang === "hi" ? "hi-IN" : "en-GB", options)
    .formatToParts(new Date(isoDate + "T00:00:00Z"))
    .forEach((part) => { parts[part.type] = part.value; });
  return `${parts.weekday} ${parts.day} ${parts.month}`;
}

// 10 -> "10 AM", or "सुबह 10 बजे" in Hindi.
function hourText(hour) {
  const twelve = hour % 12 || 12;
  if (lang === "en") return `${twelve} ${hour < 12 ? "AM" : "PM"}`;
  const part = hour >= 4 && hour < 12 ? "सुबह" : hour >= 12 && hour < 16 ? "दोपहर" : hour >= 16 && hour < 20 ? "शाम" : "रात";
  return `${part} ${twelve} बजे`;
}

// Show a place in Hindi when we know its Hindi name.
function placeText(name) {
  return lang === "hi" ? PLACES_HINDI[name] || name : name;
}

// --- Talking to the API ---

// Send one request. Gives back the status code and the JSON reply.
async function callApi(path, options) {
  const response = await fetch(CONFIG.API_URL + path, options);
  return { status: response.status, body: await response.json() };
}

// Start a trip and return its id. Throws an Error with a message to show.
async function startTrip(trip) {
  let reply;
  // If AWS is busy with other visitors (429 or 503), wait a moment and try again.
  for (let attempt = 1; attempt <= START_ATTEMPTS; attempt += 1) {
    try {
      reply = await callApi("/trips", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(trip),
      });
    } catch {
      throw new Error(words().errorNetwork);
    }
    if (reply.status !== 429 && reply.status !== 503) break;
    if (attempt < START_ATTEMPTS) await new Promise((resolve) => setTimeout(resolve, 2000 * attempt));
  }
  if (reply.status !== 202) throw new Error(reply.body.error || words().errorNetwork);
  return reply.body.trip_id;
}

// Ask every 2 seconds until the plan is ready, then return the result.
async function waitForTrip(tripId) {
  const started = Date.now();
  let badReplies = 0;
  while (Date.now() - started < GIVE_UP_MS) {
    await new Promise((resolve) => setTimeout(resolve, POLL_MS));
    let reply = null;
    try {
      reply = await callApi("/trips/" + tripId);
    } catch { /* a lost connection counts as a bad reply below */ }

    if (!reply || reply.status !== 200) {
      badReplies += 1;
      if (badReplies >= MAX_BAD_REPLIES) throw new Error(words().errorNetwork);
      continue;
    }
    badReplies = 0;
    if (reply.body.status === "DONE") return reply.body.result;
    if (reply.body.status === "FAILED") throw new Error(reply.body.error);
  }
  throw new Error(words().errorSlow);
}

// --- Showing things ---

// Show the moving road and change the message every few seconds.
function showWaiting(on) {
  clearInterval(waitingTimer);
  $("waiting").hidden = !on;
  $("submit").disabled = on;
  if (!on) return;
  let step = 0;
  $("waiting-text").textContent = words().waiting[0];
  waitingTimer = setInterval(() => {
    step = Math.min(step + 1, words().waiting.length - 1);
    $("waiting-text").textContent = words().waiting[step];
  }, 2500);
}

function showError(message) {
  $("error").textContent = message;
  $("error").hidden = !message;
}

// Draw the whole result. Called again when the language changes.
function showResult(result) {
  const { best, trip, summary } = result;
  $("result").hidden = false;
  $("details").hidden = !best;
  $("summary").textContent = summary[lang];
  $("summary-source").textContent = words().source[summary.source];
  // When even the best choice is "Avoid", the sign turns red and says so.
  const allRisky = Boolean(best) && best.label === "Avoid";
  $("answer").classList.toggle("risky", allRisky);
  const title = allRisky ? words().leastRisky : words().bestTime;
  $("answer-title").textContent = best ? title : words().noTimeTitle;
  $("answer-time").textContent = best ? hourText(Number(best.depart.slice(11, 13))) : "";
  $("answer-day").textContent = best ? dayText(best.depart.slice(0, 10)) : "";
  $("answer-label").replaceChildren(...(best ? [make("span", words().labels[best.label], "tag " + best.label)] : []));
  $("answer-trip").textContent =
    `${placeText(trip.origin)} → ${placeText(trip.destination)}`;
  $("replay-note").hidden = trip.mode !== "replay";
  showFacts(trip, best ? result.strip : []);
  if (!best) return;
  showGrid(result.grid, best);
  showStrip(result.strip);
  showWorst(result.worst);
  showChecklist(result.checklist);
  showLinks(result);
  showMap(result); // in map.js; hides itself if the map is not available
}

// The key numbers of the trip, as a small table of names and values.
function showFacts(trip, strip) {
  const facts = [
    [words().distance, words().km(trip.distance_km)],
    [words().driveTime, words().hours(trip.duration_h)],
  ];
  const temps = strip.map((point) => point.temp).filter((temp) => temp !== undefined);
  if (temps.length) facts.push([words().temperature, words().range(Math.min(...temps), Math.max(...temps))]);
  $("facts").replaceChildren(...facts.map(([name, value]) => {
    const row = make("div");
    row.append(make("dt", name), make("dd", value));
    return row;
  }));
}

// Links that open other apps with this trip filled in.
function showLinks({ trip, summary }) {
  const search = (text) => "https://www.google.com/maps/search/?api=1&query=" + encodeURIComponent(text);
  const route = new URLSearchParams({
    api: 1, origin: trip.origin + ", India", destination: trip.destination + ", India", travelmode: "driving",
  });
  const place = placeText(trip.destination);
  const links = [
    [words().linkRoute, "https://www.google.com/maps/dir/?" + route],
    [words().linkHotels(place), search(`hotels in ${trip.destination}, India`)],
    [words().linkVisit(place), search(`tourist attractions in ${trip.destination}, India`)],
    [words().linkShare, "https://wa.me/?text=" + encodeURIComponent(`${summary[lang]} ${location.origin}`)],
  ];
  $("links").replaceChildren(...links.map(([text, address]) => {
    const link = make("a", text);
    Object.assign(link, { href: address, target: "_blank", rel: "noopener" });
    return link;
  }));
}

// Real tick boxes, so a traveller can tick things off while packing.
function showChecklist(items) {
  $("checklist").replaceChildren(...items.map((item) => {
    const label = make("label", "", "check");
    const box = make("input");
    box.type = "checkbox";
    label.append(box, make("span", lang === "hi" ? CHECKLIST_HINDI[item] || item : item));
    const row = make("li");
    row.append(label);
    return row;
  }));
}

// One row per day, one box per departure time.
function showGrid(grid, best) {
  $("grid").replaceChildren(...grid.map((day) => {
    const row = make("div", "", "day");
    const list = make("ul", "", "slots");
    for (const slot of day.slots) {
      const box = make("li", "", slot.label);
      box.append(make("b", hourText(slot.hour)), make("span", words().labels[slot.label], "word"));
      if (best.depart.startsWith(`${day.date}T${String(slot.hour).padStart(2, "0")}`)) {
        box.classList.add("best");
        box.append(make("em", best.label === "Avoid" ? words().leastMark : words().bestMark));
      }
      list.append(box);
    }
    row.append(make("h3", dayText(day.date)), list);
    return row;
  }));
}

// One bar per 20 km point, with a few place names underneath.
function showStrip(strip) {
  $("strip").replaceChildren(...strip.map((point) => make("i", "", "level-" + point.level)));
  const counts = words().levels.map((name, level) => [name, strip.filter((p) => p.level === level).length * 20]);
  $("strip").setAttribute("aria-label",
    counts.filter(([, km]) => km > 0).map(([name, km]) => `${name}: ${km} km`).join(", "));

  const total = strip[strip.length - 1].km || 1;
  $("strip-places").replaceChildren(...strip.filter((point) => point.place).map((point) => {
    const label = make("span", placeText(point.place));
    label.style.left = `${(point.km / total) * 100}%`;
    // Hindi times are long, so the short form "14:00" fits better here.
    label.append(make("small", lang === "hi" ? point.eta : hourText(Number(point.eta.slice(0, 2)))));
    return label;
  }));
  $("legend").replaceChildren(...words().levels.map((name, level) => {
    const item = make("li");
    const colour = make("i", "", "level-" + level);
    colour.style.height = "1rem";
    item.append(colour, name);
    return item;
  }));
}

function showWorst(worst) {
  $("worst-section").hidden = worst.length === 0;
  $("worst").replaceChildren(...worst.map((stretch) => {
    const hours = stretch.hour_from === stretch.hour_to
      ? hourText(stretch.hour_from)
      : `${hourText(stretch.hour_from)} – ${hourText(stretch.hour_to)}`;
    const where = words().fromKm(Math.round(stretch.km_from), Math.round(stretch.km_to));
    const item = make("li");
    item.append(
      make("b", words()[stretch.kind][stretch.level] + (stretch.place ? `: ${words().near(placeText(stretch.place))}` : "")),
      make("span", `${dayText(stretch.date)}, ${hours}. ${where}.`));
    return item;
  }));
}

// Is the visitor planning a coming trip ("live") or replaying a past day?
function chosenMode() {
  return document.querySelector("input[name=mode]:checked").value;
}

// The words next to the date depend on the mode.
function showModeWords() {
  $("date-label").textContent = chosenMode() === "replay" ? words().replayDate : words().startDate;
}

// Set which dates can be picked. A replay must lie fully in the past.
function setDates(pickFirstChoice) {
  const replay = chosenMode() === "replay";
  const date = $("start-date");
  date.min = replay ? FIRST_REPLAY_DAY : indiaDate(0);
  date.max = replay ? indiaDate(-1 - Number($("days").value)) : indiaDate(15); // forecasts reach 15 days ahead
  if (pickFirstChoice) date.value = replay ? FOGGY_DAY : indiaDate(1);
  $("replay-help").hidden = !replay;
  showModeWords();
}

// Show how the rules did on real past days, with a link to every source.
function showProof() {
  const some = backtest && backtest.events > 0;
  $("proof").hidden = !some;
  if (!some) return;
  $("proof-events").textContent = words().proofEvents(backtest);
  $("proof-clear").textContent = backtest.clear_days ? words().proofClear(backtest) : "";
  $("proof-list").replaceChildren(...backtest.rows.map((row) => {
    const item = make("li");
    const source = make("a", words().source_link);
    Object.assign(source, { href: row.source_url, target: "_blank", rel: "noopener" });
    item.append(
      make("b", `${dayText(row.date)} ${row.date.slice(0, 4)}, ${placeText(row.place)}`),
      make("span", `${words().reported}: ${row.observed}. ${words().weShowed}: ${words().levels[row.level]}. `),
      source);
    return item;
  }));
}

// Put the chosen language everywhere, and remember it for the next visit.
function setLanguage(newLang) {
  lang = newLang;
  document.documentElement.lang = lang;
  try { localStorage.setItem("lang", lang); } catch { /* private mode: not important */ }
  document.querySelectorAll("[data-text]").forEach((element) => {
    element.textContent = words()[element.dataset.text];
  });
  document.querySelectorAll("[data-lang]").forEach((button) => {
    button.setAttribute("aria-pressed", String(button.dataset.lang === lang));
  });
  for (const option of document.querySelectorAll("#origin option, #destination option")) {
    option.textContent = placeText(option.dataset.name);
  }
  for (const group of document.querySelectorAll("optgroup")) {
    group.label = words()[group.dataset.area];
  }
  showModeWords();
  showProof();
  if (lastResult) showResult(lastResult);
}

// --- Starting up ---

// Runs when the visitor presses the button.
async function onSubmit(event) {
  event.preventDefault(); // stop the browser from reloading the page
  showError("");
  if ($("origin").value === $("destination").value) return showError(words().errorSame);

  $("result").hidden = true;
  $("how").hidden = true;
  lastResult = null;
  lastTripId = null;
  resetVoice();
  showWaiting(true);
  loadMapLibrary().catch(() => {}); // get the map ready while the trip is planned
  try {
    const tripId = await startTrip({
      origin: $("origin").value,
      destination: $("destination").value,
      start_date: $("start-date").value,
      replay_date: $("start-date").value,
      days: Number($("days").value),
      avoid_night: $("avoid-night").checked,
      lang,
      mode: chosenMode(),
    });
    lastResult = await waitForTrip(tripId);
    lastTripId = tripId;
    showResult(lastResult);
    $("answer").focus({ preventScroll: true }); // screen readers start at the answer
    $("answer").scrollIntoView({ block: "start" });
  } catch (error) {
    showError(error.message);
  } finally {
    showWaiting(false);
  }
}

// Make one part of a city menu: "plains" or "hills", in alphabetical order.
function cityGroup(cities, area) {
  const group = document.createElement("optgroup");
  group.label = words()[area];
  group.dataset.area = area; // kept so we can switch language later
  const inArea = cities.filter((city) => city.area === area);
  inArea.sort((a, b) => a.name.localeCompare(b.name));
  group.append(...inArea.map((city) => {
    const option = new Option(placeText(city.name), city.id);
    option.dataset.name = city.name;
    return option;
  }));
  return group;
}

// Fill the form with our cities and sensible first choices.
async function setUp() {
  let saved = null;
  try { saved = localStorage.getItem("lang"); } catch { /* private mode */ }
  setLanguage(saved === "hi" ? "hi" : "en");
  document.querySelectorAll("[data-lang]").forEach((button) => {
    button.addEventListener("click", () => setLanguage(button.dataset.lang));
  });

  $("listen").addEventListener("click", onListen);
  setDates(true);
  document.querySelectorAll("input[name=mode]").forEach((radio) => radio.addEventListener("change", () => setDates(true)));
  $("days").addEventListener("change", () => setDates(false));
  $("trip-form").addEventListener("submit", onSubmit);

  try {
    const cities = await (await fetch("cities.json")).json();
    for (const id of ["origin", "destination"]) {
      $(id).replaceChildren(cityGroup(cities, "plains"), cityGroup(cities, "hills"));
    }
    $("origin").value = "delhi";
    $("destination").value = "manali";
  } catch {
    showError(words().errorNetwork);
  }

  try {
    backtest = await (await fetch("backtest.json")).json();
    showProof();
  } catch { /* the page works without the test results */ }
}

setUp();
