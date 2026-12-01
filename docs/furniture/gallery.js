const furnitureSearch = document.querySelector(".furniture-search");
const furnitureQuery = document.querySelector("#furniture-query");
const furnitureStatus = document.querySelector("#furniture-status");
const furnitureGroups = [...document.querySelectorAll(".furniture-group")].map((group) => {
  const category = group.querySelector(":scope > h2").textContent;
  const subgroups = group.querySelectorAll(".furniture-subgroup");
  const cards = [...group.querySelectorAll(".furniture-card")].map((card) => {
    const subgroup = card.closest(".furniture-subgroup")?.querySelector(":scope > h3").textContent ?? "";
    return {
      card,
      words: furnitureWords(`${card.textContent} ${category} ${subgroup}`),
    };
  });
  return { group, subgroups, cards };
});

function furnitureWords(text) {
  return text.toLowerCase().normalize("NFD").replace(/\p{M}/gu, "").match(/[\p{L}\p{N}]+/gu) ?? [];
}

function filterFurniture() {
  const terms = furnitureWords(furnitureQuery.value);
  let matches = 0;

  for (const { group, subgroups, cards } of furnitureGroups) {
    let visible = false;
    for (const { card, words } of cards) {
      const match = terms.every((term) => words.some((word) => word.includes(term)));
      card.hidden = !match;
      if (match) {
        visible = true;
        matches += 1;
      }
    }
    for (const subgroup of subgroups) {
      subgroup.hidden = !subgroup.querySelector(".furniture-card:not([hidden])");
    }
    group.hidden = !visible;
  }

  if (!terms.length) {
    furnitureStatus.textContent = "";
  } else if (!matches) {
    furnitureStatus.textContent = "No matching furniture. Try a Furnish name or placement.";
  } else {
    furnitureStatus.textContent = matches === 1 ? "1 matching item." : `${matches} matching items.`;
  }
}

furnitureQuery.addEventListener("input", filterFurniture);
furnitureSearch.hidden = false;
filterFurniture();

document.addEventListener("click", (event) => {
  const link = event.target.closest('a[href^="#"]');
  const target = link && document.getElementById(link.hash.slice(1));
  if (furnitureQuery.value && (link?.closest(".furniture-jump") || target?.closest("[hidden]"))) {
    furnitureQuery.value = "";
    filterFurniture();
  }
});

for (const link of document.querySelectorAll(".furniture-variants-link")) {
  const dialog = document.getElementById(link.dataset.variantsDialog);
  if (!dialog?.showModal) {
    continue;
  }

  link.setAttribute("aria-haspopup", "dialog");
  link.addEventListener("click", (event) => {
    if (event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) {
      return;
    }

    event.preventDefault();
    dialog.showModal();
  });
}

function openLinkedVariant() {
  const target = document.getElementById(location.hash.slice(1));
  const dialog = target?.closest(".furniture-variants");
  if (dialog?.showModal && !dialog.open) {
    const card = dialog.closest(".furniture-card");
    if (card.hidden) {
      furnitureQuery.value = "";
      filterFurniture();
    }
    card.scrollIntoView({ block: "center" });
    dialog.showModal();
    target.scrollIntoView({ block: "center" });
  }
}

window.addEventListener("hashchange", openLinkedVariant);
openLinkedVariant();
