const API = "http://localhost:8000";
const categoryForm = document.querySelector("#category-form");
const recipeForm = document.querySelector("#recipe-form");
const categorySelect = document.querySelector("#category-select");
const categoryFilter = document.querySelector("#category-filter");
const difficultyFilter = document.querySelector("#difficulty-filter");
const searchInput = document.querySelector("#search-input");
const recipeList = document.querySelector("#recipe-list");
const recipeCount = document.querySelector("#recipe-count");
const categoryStats = document.querySelector("#category-stats");
const message = document.querySelector("#message");
const apiStatus = document.querySelector("#api-status");
const emptyState = document.querySelector("#empty-state");
const detailCard = document.querySelector("#detail-card");
const detailTitle = document.querySelector("#detail-title");
const recipeDetails = document.querySelector("#recipe-details");

async function request(path, options = {}) {
  const response = await fetch(`${API}${path}`, {
    ...options,
    headers: {
      ...(options.body ? { "Content-Type": "application/json" } : {}),
      ...options.headers,
    },
  });
  const body = response.status === 204 ? null : await response.json().catch(() => null);
  if (!response.ok) {
    const detail = body?.detail;
    throw new Error(typeof detail === "string" ? detail : `Permintaan gagal (${response.status}).`);
  }
  return body;
}

function showMessage(text, isError = false) {
  message.textContent = text;
  message.classList.toggle("error", isError);
}

function setOptions(select, categories, placeholder, selected = "") {
  select.replaceChildren(new Option(placeholder, ""));
  for (const category of categories) {
    select.add(new Option(category.nama, String(category.id)));
  }
  if (categories.some((category) => String(category.id) === selected)) {
    select.value = selected;
  }
}

function makeCell(text) {
  const cell = document.createElement("td");
  cell.textContent = text;
  return cell;
}

function renderCategoryStats(recipes) {
  const counts = new Map();
  for (const recipe of recipes) counts.set(recipe.kategori, (counts.get(recipe.kategori) || 0) + 1);
  categoryStats.replaceChildren();
  for (const [kategori, jumlah] of counts) {
    const badge = document.createElement("span");
    badge.textContent = `${kategori}: ${jumlah}`;
    categoryStats.append(badge);
  }
}

function showDetails(recipe) {
  detailTitle.textContent = recipe.judul;
  recipeDetails.replaceChildren();
  const fields = [
    ["Kategori", recipe.kategori],
    ["Daerah asal", recipe.daerahAsal],
    ["Waktu memasak", `${recipe.waktuMasak} menit`],
    ["Tingkat kesulitan", recipe.tingkatKesulitan],
  ];
  for (const [label, value] of fields) {
    const term = document.createElement("dt");
    const description = document.createElement("dd");
    term.textContent = label;
    description.textContent = value;
    recipeDetails.append(term, description);
  }
  detailCard.hidden = false;
  detailCard.scrollIntoView({ behavior: "smooth", block: "nearest" });
}

function renderRecipes(recipes) {
  recipeList.replaceChildren();
  emptyState.hidden = recipes.length > 0;
  recipeCount.textContent = `${recipes.length} resep ditemukan`;

  for (const recipe of recipes) {
    const row = document.createElement("tr");
    row.append(
      makeCell(recipe.judul),
      makeCell(recipe.kategori),
      makeCell(recipe.daerahAsal),
      makeCell(`${recipe.waktuMasak} menit`),
      makeCell(recipe.tingkatKesulitan),
    );

    const actions = document.createElement("td");
    actions.className = "actions";
    const detailButton = document.createElement("button");
    detailButton.className = "secondary small";
    detailButton.textContent = "Detail";
    detailButton.addEventListener("click", () => showDetails(recipe));
    const editButton = document.createElement("button");
    editButton.className = "secondary small";
    editButton.textContent = "Ubah";
    editButton.addEventListener("click", () => editRecipe(recipe));
    const deleteButton = document.createElement("button");
    deleteButton.className = "danger small";
    deleteButton.textContent = "Hapus";
    deleteButton.addEventListener("click", () => deleteRecipe(recipe));
    actions.append(detailButton, editButton, deleteButton);
    row.append(actions);
    recipeList.append(row);
  }
}

async function loadRecipes() {
  const params = new URLSearchParams();
  if (categoryFilter.value) params.set("kategori_id", categoryFilter.value);
  if (difficultyFilter.value) params.set("tingkat_kesulitan", difficultyFilter.value);
  if (searchInput.value.trim()) params.set("q", searchInput.value.trim());
  const query = params.size ? `?${params}` : "";
  renderRecipes(await request(`/recipes${query}`));
}

async function loadData() {
  try {
    const [categories, allRecipes] = await Promise.all([request("/categories"), request("/recipes")]);
    setOptions(categorySelect, categories, "Pilih kategori", categorySelect.value);
    setOptions(categoryFilter, categories, "Semua kategori", categoryFilter.value);
    renderCategoryStats(allRecipes);
    await loadRecipes();
    apiStatus.textContent = "API tersambung";
    apiStatus.classList.add("connected");
  } catch (error) {
    apiStatus.textContent = "API tidak tersambung";
    apiStatus.classList.remove("connected");
    showMessage(`${error.message} Pastikan FastAPI dan PostgreSQL sudah berjalan.`, true);
  }
}

categoryForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = new FormData(categoryForm);
  try {
    await request("/categories", {
      method: "POST",
      body: JSON.stringify({ nama: data.get("nama").trim() }),
    });
    categoryForm.reset();
    showMessage("Kategori berhasil disimpan.");
    await loadData();
  } catch (error) {
    showMessage(error.message, true);
  }
});

recipeForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = new FormData(recipeForm);
  const payload = {
    judul: data.get("judul").trim(),
    kategori_id: Number(data.get("kategori_id")),
    daerahAsal: data.get("daerahAsal").trim(),
    waktuMasak: Number(data.get("waktuMasak")),
    tingkatKesulitan: data.get("tingkatKesulitan"),
  };
  try {
    await request("/recipes", { method: "POST", body: JSON.stringify(payload) });
    recipeForm.reset();
    showMessage("Resep berhasil disimpan.");
    await loadData();
  } catch (error) {
    showMessage(error.message, true);
  }
});

async function editRecipe(recipe) {
  const judul = prompt("Judul resep:", recipe.judul);
  if (judul === null) return;
  const daerahAsal = prompt("Daerah asal:", recipe.daerahAsal);
  if (daerahAsal === null) return;
  const waktuMasak = prompt("Waktu memasak (menit):", String(recipe.waktuMasak));
  if (waktuMasak === null) return;
  const tingkatKesulitan = prompt("Tingkat kesulitan (Mudah, Sedang, Sulit):", recipe.tingkatKesulitan);
  if (tingkatKesulitan === null) return;

  try {
    await request(`/recipes/${recipe.id}`, {
      method: "PUT",
      body: JSON.stringify({
        judul: judul.trim(),
        kategori_id: recipe.kategori_id,
        daerahAsal: daerahAsal.trim(),
        waktuMasak: Number(waktuMasak),
        tingkatKesulitan: tingkatKesulitan.trim(),
      }),
    });
    showMessage("Perubahan resep berhasil disimpan.");
    await loadRecipes();
  } catch (error) {
    showMessage(error.message, true);
  }
}

async function deleteRecipe(recipe) {
  if (!confirm(`Hapus resep ${recipe.judul} dari koleksi?`)) return;
  try {
    await request(`/recipes/${recipe.id}`, { method: "DELETE" });
    if (detailTitle.textContent === recipe.judul) detailCard.hidden = true;
    showMessage("Resep berhasil dihapus.");
    await loadRecipes();
  } catch (error) {
    showMessage(error.message, true);
  }
}

let searchTimer;
searchInput.addEventListener("input", () => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(() => loadRecipes().catch((error) => showMessage(error.message, true)), 200);
});
categoryFilter.addEventListener("change", () => loadRecipes().catch((error) => showMessage(error.message, true)));
difficultyFilter.addEventListener("change", () => loadRecipes().catch((error) => showMessage(error.message, true)));
document.querySelector("#refresh-button").addEventListener("click", loadData);
document.querySelector("#close-detail").addEventListener("click", () => { detailCard.hidden = true; });
loadData();
