const API = "http://localhost:8000";
const categoryForm = document.querySelector("#category-form");
const itemForm = document.querySelector("#item-form");
const categorySelect = document.querySelector("#category-select");
const itemList = document.querySelector("#item-list");
const message = document.querySelector("#message");
const apiStatus = document.querySelector("#api-status");
const emptyState = document.querySelector("#empty-state");
const currency = new Intl.NumberFormat("id-ID", {
  style: "currency",
  currency: "IDR",
  maximumFractionDigits: 0,
});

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

function renderCategories(categories) {
  const selected = categorySelect.value;
  categorySelect.replaceChildren(new Option("Pilih kategori", ""));
  for (const category of categories) {
    categorySelect.add(new Option(category.nama, String(category.id)));
  }
  if (categories.some((category) => String(category.id) === selected)) {
    categorySelect.value = selected;
  }
}

function makeCell(text) {
  const cell = document.createElement("td");
  cell.textContent = text;
  return cell;
}

function renderItems(items, categories) {
  const categoryNames = new Map(categories.map((category) => [category.id, category.nama]));
  itemList.replaceChildren();
  emptyState.hidden = items.length > 0;

  for (const item of items) {
    const row = document.createElement("tr");
    row.append(
      makeCell(item.kode),
      makeCell(item.nama),
      makeCell(categoryNames.get(item.kategori_id) || "-"),
      makeCell(currency.format(Number(item.harga))),
      makeCell(String(item.stok)),
    );

    const actions = document.createElement("td");
    actions.className = "actions";
    const editButton = document.createElement("button");
    editButton.className = "secondary small";
    editButton.textContent = "Ubah";
    editButton.addEventListener("click", () => editItem(item));
    const deleteButton = document.createElement("button");
    deleteButton.className = "danger small";
    deleteButton.textContent = "Hapus";
    deleteButton.addEventListener("click", () => deleteItem(item));
    actions.append(editButton, deleteButton);
    row.append(actions);
    itemList.append(row);
  }
}

async function loadData() {
  try {
    const [categories, items] = await Promise.all([
      request("/categories"),
      request("/items"),
    ]);
    renderCategories(categories);
    renderItems(items, categories);
    apiStatus.textContent = "API tersambung";
    apiStatus.classList.add("connected");
  } catch (error) {
    apiStatus.textContent = "API tidak tersambung";
    apiStatus.classList.remove("connected");
    showMessage(`${error.message} Pastikan FastAPI dan database sudah berjalan.`, true);
  }
}

categoryForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = new FormData(categoryForm);
  try {
    await request("/categories", {
      method: "POST",
      body: JSON.stringify({
        nama: data.get("nama").trim(),
        deskripsi: data.get("deskripsi").trim() || null,
      }),
    });
    categoryForm.reset();
    showMessage("Kategori berhasil disimpan.");
    await loadData();
  } catch (error) {
    showMessage(error.message, true);
  }
});

itemForm.addEventListener("submit", async (event) => {
  event.preventDefault();
  const data = new FormData(itemForm);
  try {
    await request("/items", {
      method: "POST",
      body: JSON.stringify({
        kode: data.get("kode").trim().toUpperCase(),
        nama: data.get("nama").trim(),
        kategori_id: Number(data.get("kategori_id")),
        harga: data.get("harga"),
        stok: Number(data.get("stok")),
        deskripsi: data.get("deskripsi").trim() || null,
      }),
    });
    itemForm.reset();
    showMessage("Barang berhasil disimpan.");
    await loadData();
  } catch (error) {
    showMessage(error.message, true);
  }
});

async function editItem(item) {
  const nama = prompt("Nama barang:", item.nama);
  if (nama === null) return;
  const harga = prompt("Harga (Rp):", String(item.harga));
  if (harga === null) return;
  const stok = prompt("Jumlah stok:", String(item.stok));
  if (stok === null) return;

  try {
    await request(`/items/${item.id}`, {
      method: "PUT",
      body: JSON.stringify({
        kode: item.kode,
        nama: nama.trim(),
        kategori_id: item.kategori_id,
        harga,
        stok: Number(stok),
        deskripsi: item.deskripsi,
      }),
    });
    showMessage("Perubahan barang berhasil disimpan.");
    await loadData();
  } catch (error) {
    showMessage(error.message, true);
  }
}

async function deleteItem(item) {
  if (!confirm(`Hapus ${item.nama} dari daftar barang?`)) return;
  try {
    await request(`/items/${item.id}`, { method: "DELETE" });
    showMessage("Barang berhasil dihapus.");
    await loadData();
  } catch (error) {
    showMessage(error.message, true);
  }
}

document.querySelector("#refresh-button").addEventListener("click", loadData);
loadData();
