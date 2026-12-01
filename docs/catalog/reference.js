const searchPanel = document.querySelector(".catalog-search");
const searchField = document.querySelector("#catalog-query");
const searchStatus = document.querySelector("#search-status");
const sections = [...document.querySelectorAll(".catalog-section")];
const groups = [...document.querySelectorAll(".catalog-group")];
const entries = [...document.querySelectorAll(".entry")].map((element) => {
  const category = element.closest(".catalog-group")?.querySelector(":scope > h3").textContent ?? "";
  return {
    element,
    text: normalizeCatalogText(`${element.textContent} ${category}`).replace(/[^\p{L}\p{N}]+/gu, " "),
  };
});

function normalizeCatalogText(text) {
  return text.toLowerCase().normalize("NFD").replace(/\p{M}/gu, "");
}

function filterCatalog() {
  const terms = normalizeCatalogText(searchField.value).match(/[\p{L}\p{N}]+/gu) ?? [];
  let total = 0;

  for (const { element, text } of entries) {
    const matches = terms.every((term) => text.includes(term));
    element.hidden = !matches;
    if (matches) total += 1;
  }

  for (const group of [...groups, ...sections]) {
    group.hidden = !group.querySelector(".entry:not([hidden])");
  }

  if (!terms.length) {
    searchStatus.textContent = "Search by item name, prerequisite, or unlock year.";
  } else if (total === 0) {
    searchStatus.textContent = "No matching entries. Try a different search.";
  } else {
    searchStatus.textContent = total === 1 ? "1 matching entry." : `${total} matching entries.`;
  }
}

searchField.addEventListener("input", filterCatalog);
searchField.addEventListener("search", filterCatalog);

document.addEventListener("click", (event) => {
  const link = event.target.closest('a[href^="#"]');
  if (link && searchField.value) {
    searchField.value = "";
    filterCatalog();
  }
});

filterCatalog();
searchPanel.hidden = false;
