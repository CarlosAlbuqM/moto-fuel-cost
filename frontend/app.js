const motoForm = document.querySelector("#moto-form");
const tripForm = document.querySelector("#trip-form");
const monthlyForm = document.querySelector("#monthly-form");
const priceInput = document.querySelector("#price-per-liter");
const priceInfo = document.querySelector("#price-info");
const errorBox = document.querySelector("#error");
const stateSelect = document.querySelector("#state");
const citySelect = document.querySelector("#city");

const currency = new Intl.NumberFormat("pt-BR", { style: "currency", currency: "BRL" });
const currencyPerKm = new Intl.NumberFormat("pt-BR", {
  style: "currency",
  currency: "BRL",
  maximumFractionDigits: 3,
});
const decimal = new Intl.NumberFormat("pt-BR", { maximumFractionDigits: 2 });
const dateFormat = new Intl.DateTimeFormat("pt-BR", { timeZone: "UTC" });

function showError(message) {
  errorBox.textContent = message;
  errorBox.hidden = false;
}

function clearError() {
  errorBox.hidden = true;
}

function readNumber(selector) {
  return document.querySelector(selector).valueAsNumber;
}

function renderResult(element, items) {
  element.replaceChildren();
  for (const [label, value] of items) {
    const term = document.createElement("dt");
    term.textContent = label;
    const detail = document.createElement("dd");
    detail.textContent = value;
    element.append(term, detail);
  }
  element.hidden = false;
}

function fillSelect(select, placeholder, options) {
  select.replaceChildren(new Option(placeholder, ""));
  for (const { value, label } of options) {
    select.append(new Option(label, value));
  }
}

async function getJSON(path) {
  const response = await fetch(path);
  if (!response.ok) {
    throw new Error(`Request to ${path} failed with status ${response.status}`);
  }
  return response.json();
}

async function loadStates() {
  try {
    const states = await getJSON("/locations/states");
    fillSelect(
      stateSelect,
      "Escolha o estado",
      states.map((state) => ({ value: state.code, label: `${state.name} (${state.code})` })),
    );
  } catch {
    fillSelect(stateSelect, "Estados indisponíveis", []);
    showError("Não foi possível carregar a lista de estados.");
  }
}

async function loadCities() {
  priceInfo.hidden = true;
  citySelect.disabled = true;

  if (!stateSelect.value) {
    fillSelect(citySelect, "Escolha o estado", []);
    return;
  }

  fillSelect(citySelect, "Carregando…", []);
  try {
    const cities = await getJSON(`/locations/${stateSelect.value}/cities`);
    fillSelect(
      citySelect,
      "Todo o estado",
      cities.map((city) => ({ value: city, label: city })),
    );
    citySelect.disabled = false;
  } catch {
    fillSelect(citySelect, "Cidades indisponíveis", []);
    showError("Não foi possível carregar as cidades desse estado.");
  }
}

function describeStops(stops) {
  if (stops === 0) {
    return "Nenhuma";
  }
  return stops === 1 ? "1 parada" : `${stops} paradas`;
}

async function postJSON(path, body) {
  const response = await fetch(path, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!response.ok) {
    throw new Error("Não foi possível calcular. Confira os valores informados.");
  }
  return response.json();
}

async function fetchPrice() {
  clearError();
  const state = stateSelect.value;
  const city = citySelect.value;
  const fuel = document.querySelector("#fuel").value;

  if (!state) {
    showError("Escolha o estado para buscar o preço médio.");
    return;
  }

  const params = new URLSearchParams({ state, fuel });
  if (city) {
    params.set("city", city);
  }

  try {
    const response = await fetch(`/prices?${params}`);
    if (response.status === 404) {
      showError("A ANP não tem preços desse combustível para esse estado.");
      return;
    }
    if (!response.ok) {
      showError("Preços da ANP indisponíveis agora. Digite o preço do litro manualmente.");
      return;
    }

    const data = await response.json();
    priceInput.value = data.average_price.toFixed(2);

    const place = data.scope === "city" ? city : `todo o estado (${data.state})`;
    const start = dateFormat.format(new Date(data.period_start));
    const end = dateFormat.format(new Date(data.period_end));
    let text = `Média de ${place}: ${data.sample_size} preços coletados entre ${start} e ${end}.`;
    if (city && data.scope === "state") {
      text = `${city} não está na pesquisa da ANP, então usamos a média do estado. ${text}`;
    }
    priceInfo.textContent = text;
    priceInfo.hidden = false;
  } catch {
    showError("Não foi possível falar com o servidor.");
  }
}

document.querySelector("#fetch-price").addEventListener("click", fetchPrice);

stateSelect.addEventListener("change", loadCities);
citySelect.addEventListener("change", () => {
  priceInfo.hidden = true;
});
loadStates();

tripForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  clearError();
  if (!motoForm.reportValidity()) {
    return;
  }
    const tankLiters = readNumber("#tank-liters");

  try {
    const data = await postJSON("/calculate/trip", {
      distance_km: readNumber("#distance"),
      km_per_liter: readNumber("#km-per-liter"),
      price_per_liter: readNumber("#price-per-liter"),
      round_trip: document.querySelector("#round-trip").checked,
      tank_liters: Number.isNaN(tankLiters) ? null : tankLiters,
    });

    const items = [
      ["Custo total", currency.format(data.total_cost)],
      ["Combustível", `${decimal.format(data.liters)} litros`],
      ["Distância", `${decimal.format(data.total_distance_km)} km`],
      ["Custo por km", currencyPerKm.format(data.cost_per_km)],
    ];
    if (data.refuel_stops !== null) {
      items.push(["Autonomia do tanque", `${decimal.format(data.range_km)} km`]);
      items.push(["Paradas para abastecer", describeStops(data.refuel_stops)]);
    }
    renderResult(document.querySelector("#trip-result"), items);
  } catch (error) {
    showError(error.message);
  }
});

monthlyForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  clearError();
  if (!motoForm.reportValidity()) {
    return;
  }

  try {
    const data = await postJSON("/calculate/monthly", {
      km_per_day: readNumber("#km-per-day"),
      days_per_month: readNumber("#days-per-month"),
      km_per_liter: readNumber("#km-per-liter"),
      price_per_liter: readNumber("#price-per-liter"),
    });

    renderResult(document.querySelector("#monthly-result"), [
      ["Custo no mês", currency.format(data.monthly_cost)],
      ["Combustível", `${decimal.format(data.liters)} litros`],
      ["Distância no mês", `${decimal.format(data.monthly_distance_km)} km`],
      ["Custo por km", currencyPerKm.format(data.cost_per_km)],
    ]);
  } catch (error) {
    showError(error.message);
  }
});