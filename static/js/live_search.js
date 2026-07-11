// Live search which shows matching games in a dropdown as you type in the navbar search box

const input = document.querySelector("#navSearchInput");
const results = document.querySelector("#navSearchResults");

if (input && results) {
  let timer = null;

  function hideResults() {
    results.style.display = "none";
    results.innerHTML = "";
  }

  // build the dropdown from the JSON. We use textContent (not innerHTML) so a game title can never inject HTML/script
  function render(games) {
    results.innerHTML = "";
    if (games.length === 0) {
      hideResults();
      return;
    }
    games.forEach((game) => {
      const item = document.createElement("a");
      item.className = "list-group-item list-group-item-action d-flex justify-content-between";
      item.href = game.url;

      const title = document.createElement("span");
      title.textContent = game.title;

      const price = document.createElement("span");
      price.className = "text-muted";
      price.textContent = "€" + game.price;

      item.appendChild(title);
      item.appendChild(price);
      results.appendChild(item);
    });
    results.style.display = "block";
  }

  input.addEventListener("input", () => {
    const q = input.value.trim();
    clearTimeout(timer);
    if (q.length < 2) {
      hideResults();
      return;
    }
    // wait 250ms after the last keystroke before asking the server
    timer = setTimeout(() => {
      fetch("/search/suggest/?q=" + encodeURIComponent(q))
        .then((response) => response.json())
        .then((data) => render(data.results));
    }, 250);
  });

  // hide the dropdown when clicking anywhere outside the search box
  document.addEventListener("click", (event) => {
    if (!results.contains(event.target) && event.target !== input) {
      hideResults();
    }
  });
}
