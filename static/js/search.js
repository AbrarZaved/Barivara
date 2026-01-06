/**
 * Search Functionality
 * Handles property search and filtering
 */

document.addEventListener("DOMContentLoaded", function () {
  // Initialize search functionality
  const searchForm = document.querySelector("#search-form");
  const searchInput = document.querySelector("#search-input");
  const locationFilter = document.querySelector("#location-filter");
  const priceFilter = document.querySelector("#price-filter");
  const typeFilter = document.querySelector("#type-filter");

  // Handle search form submission
  if (searchForm) {
    searchForm.addEventListener("submit", function (e) {
      // Let the form submit naturally to the server
      console.log("Search form submitted");
    });
  }

  // Real-time search suggestions (optional enhancement)
  if (searchInput) {
    let searchTimeout;
    searchInput.addEventListener("input", function (e) {
      clearTimeout(searchTimeout);
      searchTimeout = setTimeout(() => {
        const query = e.target.value.trim();
        if (query.length >= 3) {
          console.log("Search query:", query);
          // Could implement autocomplete here
        }
      }, 300);
    });
  }

  // Filter changes
  const filters = [locationFilter, priceFilter, typeFilter];
  filters.forEach((filter) => {
    if (filter) {
      filter.addEventListener("change", function () {
        console.log("Filter changed:", this.id, this.value);
        // Could auto-submit or show results dynamically
      });
    }
  });

  // Clear filters button
  const clearFiltersBtn = document.querySelector("#clear-filters");
  if (clearFiltersBtn) {
    clearFiltersBtn.addEventListener("click", function (e) {
      e.preventDefault();
      if (searchInput) searchInput.value = "";
      filters.forEach((filter) => {
        if (filter) filter.value = "";
      });
      console.log("Filters cleared");
    });
  }
});

// Export for use in other modules if needed
window.searchFunctions = {
  clearSearch: function () {
    const searchInput = document.querySelector("#search-input");
    if (searchInput) searchInput.value = "";
  },
  submitSearch: function () {
    const searchForm = document.querySelector("#search-form");
    if (searchForm) searchForm.submit();
  },
};
