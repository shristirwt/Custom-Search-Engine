const searchForm = document.getElementById("search-form");
const queryInput = document.getElementById("query");
const limitInput = document.getElementById("limit");
const searchButton = document.getElementById("search-button");
const status = document.getElementById("status");
const resultsContainer = document.getElementById("results");


function showStatus(message, isError = false) {
    status.textContent = message;
    status.classList.toggle("error", isError);
}


function displayResults(results) {

    resultsContainer.replaceChildren();

    for (const result of results) {

        const card = document.createElement("article");
        card.className = "result-card";

        const title = document.createElement("a");
        title.className = "result-title";
        title.textContent = result.title || result.url;

        try {
            const url = new URL(result.url);

            if (["http:", "https:"].includes(url.protocol)) {
                title.href = url.href;
                title.target = "_blank";
                title.rel = "noopener noreferrer";
            }
        } catch {
            // Invalid URLs remain non-clickable.
        }

        const urlText = document.createElement("div");
        urlText.className = "result-url";
        urlText.textContent = result.url;

        const snippet = document.createElement("p");
        snippet.className = "result-snippet";
        snippet.textContent = result.snippet;

        card.append(title, urlText, snippet);

        resultsContainer.appendChild(card);
    }
}


searchForm.addEventListener("submit", async (event) => {

    event.preventDefault();

    if (searchButton.disabled) {
        return;
    }

    const query = queryInput.value.trim();
    const limit = limitInput.value;

    if (!query) {
        showStatus("Please enter a search query.", true);
        return;
    }

    resultsContainer.replaceChildren();

    searchButton.disabled = true;
    searchButton.textContent = "Searching...";

    showStatus("Searching indexed pages...");

    const startTime = performance.now();

    try {

        const params = new URLSearchParams({
            q: query,
            limit: limit
        });

        const response = await fetch(`/search?${params}`);
        const data = await response.json();

        if (!response.ok) {

            const message =
                typeof data.detail === "string"
                    ? data.detail
                    : "Invalid search request";

            throw new Error(message);
        }

        const duration = (
            performance.now() - startTime
        ).toFixed(2);

        if (data.total_results === 0) {

            showStatus(`No results found for "${query}".`);

        } else {

            showStatus(
                `Showing ${data.returned_results} of ` +
                `${data.total_results} results ` +
                `(${duration} ms)`
            );

            displayResults(data.results);
        }

    } catch (error) {

        showStatus(`Search failed: ${error.message}`, true);

    } finally {

        searchButton.disabled = false;
        searchButton.textContent = "Search";
    }
});