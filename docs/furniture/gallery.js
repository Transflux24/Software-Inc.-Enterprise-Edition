const furnitureSearch = document.querySelector(".furniture-search");
const furnitureQuery = document.querySelector("#furniture-query");
const furnitureStatus = document.querySelector("#furniture-status");
const furnitureJump = document.querySelector(".furniture-jump");
const furnitureGroups = [...document.querySelectorAll(".furniture-group")].map((group) => ({
  group,
  cards: [...group.querySelectorAll(".furniture-card")].map((card) => ({
    card,
    words: furnitureWords(card.textContent + " " + group.querySelector("h2").textContent),
  })),
}));

function furnitureWords(text) {
  return text.toLowerCase().match(/[\p{L}\p{N}]+/gu) ?? [];
}

function filterFurniture() {
  const terms = furnitureWords(furnitureQuery.value);
  let matches = 0;

  for (const { group, cards } of furnitureGroups) {
    let visible = false;
    for (const { card, words } of cards) {
      const match = terms.every((term) => words.some((word) => word.includes(term)));
      card.hidden = !match;
      if (match) {
        visible = true;
        matches += 1;
      }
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

furnitureJump.addEventListener("click", (event) => {
  if (furnitureQuery.value && event.target.closest("a")) {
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
  const variant = document.getElementById(location.hash.slice(1));
  const dialog = variant?.closest(".furniture-variants");
  if (dialog?.showModal && !dialog.open) {
    const card = dialog.closest(".furniture-card");
    if (card.hidden) {
      furnitureQuery.value = "";
      filterFurniture();
    }
    card.scrollIntoView({ block: "center" });
    dialog.showModal();
    variant.scrollIntoView({ block: "center" });
  }
}

window.addEventListener("hashchange", openLinkedVariant);
openLinkedVariant();
