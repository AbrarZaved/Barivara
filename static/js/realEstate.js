// Real Estate Page JavaScript

document.addEventListener("DOMContentLoaded", function () {
  // Initialize Real Estate Page functionality
  initializeRealEstate();
});

function initializeRealEstate() {
  // Initialize search functionality
  initializeSearch();

  // Initialize property image loading
  initializeImageLoading();

  // Initialize smooth scrolling for hero CTA
  initializeSmoothScroll();

  // Initialize property card interactions
  initializePropertyCards();
}

// Search functionality
function initializeSearch() {
  const searchBtn = document.querySelector(".search-btn");
  const searchInputs = document.querySelectorAll(".search-input");

  if (searchBtn) {
    searchBtn.addEventListener("click", function (e) {
      e.preventDefault();
      performSearch();
    });
  }

  // Allow Enter key to trigger search
  searchInputs.forEach((input) => {
    input.addEventListener("keypress", function (e) {
      if (e.key === "Enter") {
        e.preventDefault();
        performSearch();
      }
    });
  });
}

function performSearch() {
  const location = document.querySelector(
    'input[placeholder*="Location"]'
  )?.value;
  const propertyType = document.querySelector("select:nth-of-type(1)")?.value;
  const purpose = document.querySelector("select:nth-of-type(2)")?.value;
  const priceRange = document.querySelector("select:nth-of-type(3)")?.value;

  // Log search parameters (you can modify this to actually filter properties)
  console.log("Search Parameters:", {
    location,
    propertyType,
    purpose,
    priceRange,
  });

  // Add visual feedback
  const searchBtn = document.querySelector(".search-btn");
  const originalText = searchBtn.textContent;
  searchBtn.textContent = "Searching...";
  searchBtn.disabled = true;

  // Simulate search (replace with actual search logic)
  setTimeout(() => {
    searchBtn.textContent = originalText;
    searchBtn.disabled = false;

    // Show results or no results message
    showSearchResults();
  }, 1500);
}

function showSearchResults() {
  // This function would handle displaying filtered results
  // For now, just scroll to listings section
  const listingsSection = document.getElementById("listings");
  if (listingsSection) {
    listingsSection.scrollIntoView({ behavior: "smooth" });
  }
}

// Image loading with fallback
function initializeImageLoading() {
  const propertyImages = document.querySelectorAll(".property-image");

  propertyImages.forEach((img) => {
    img.addEventListener("error", function () {
      // Fallback image if original fails to load
      this.src =
        "https://images.unsplash.com/photo-1600585154340-be6161a56a0c?auto=format&fit=crop&w=400&h=300&q=80";
    });

    img.addEventListener("load", function () {
      // Remove loading animation when image loads
      this.style.animation = "none";
      this.style.background = "none";
    });
  });
}

// Smooth scrolling for CTA button
function initializeSmoothScroll() {
  const ctaButton = document.querySelector('a[href="#listings"]');

  if (ctaButton) {
    ctaButton.addEventListener("click", function (e) {
      e.preventDefault();
      const targetSection = document.getElementById("listings");

      if (targetSection) {
        targetSection.scrollIntoView({
          behavior: "smooth",
          block: "start",
        });
      }
    });
  }
}

// Property card interactions
function initializePropertyCards() {
  const propertyCards = document.querySelectorAll(".property-card");

  propertyCards.forEach((card) => {
    // Add click event to entire card
    card.addEventListener("click", function (e) {
      // Don't trigger if clicking on a link
      if (e.target.tagName.toLowerCase() !== "a") {
        const link = this.querySelector(".property-link");
        if (link) {
          window.location.href = link.href;
        }
      }
    });

    // Add hover effect enhancement
    card.addEventListener("mouseenter", function () {
      this.style.cursor = "pointer";
    });

    card.addEventListener("mouseleave", function () {
      this.style.cursor = "default";
    });
  });
}

// Price formatting utility
function formatPrice(price) {
  if (price >= 10000000) {
    return "৳ " + (price / 10000000).toFixed(1) + " Cr";
  } else if (price >= 100000) {
    return "৳ " + (price / 100000).toFixed(1) + " L";
  } else if (price >= 1000) {
    return "৳ " + (price / 1000).toFixed(0) + "k";
  }
  return "৳ " + price.toLocaleString();
}

// Filter properties by price (can be called from search)
function filterByPrice(properties, minPrice, maxPrice) {
  return properties.filter((property) => {
    const price = parseInt(property.price);
    return price >= minPrice && (maxPrice ? price <= maxPrice : true);
  });
}

// Animation utilities
function animateOnScroll() {
  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry) => {
      if (entry.isIntersecting) {
        entry.target.style.opacity = "1";
        entry.target.style.transform = "translateY(0)";
      }
    });
  });

  // Observe property cards for scroll animations
  const cards = document.querySelectorAll(".property-card");
  cards.forEach((card) => {
    card.style.opacity = "0";
    card.style.transform = "translateY(20px)";
    card.style.transition = "opacity 0.6s ease, transform 0.6s ease";
    observer.observe(card);
  });
}

// Initialize scroll animations when page loads
document.addEventListener("DOMContentLoaded", function () {
  setTimeout(animateOnScroll, 100);
});

// Export functions for potential use in other scripts
window.RealEstateJS = {
  performSearch,
  formatPrice,
  filterByPrice,
};
