const search = document.getElementById("gameSearch");
const cards = [...document.querySelectorAll(".game-card")];
const noResults = document.getElementById("noResults");

search.addEventListener("input", () => {
    const query = search.value.trim().toLowerCase();
    let visible = 0;
    cards.forEach(card => {
        const match = card.dataset.search.includes(query);
        card.hidden = !match;
        if (match) visible++;
    });
    noResults.hidden = visible !== 0;
});

document.getElementById("menuToggle").addEventListener("click", () => {
    document.getElementById("nav").classList.toggle("open");
});
document.querySelectorAll("#nav a").forEach(link => {
    link.addEventListener("click", () => document.getElementById("nav").classList.remove("open"));
});