function scrollContainer(id, direction) {
  const container = document.getElementById(id);
  const cardWidth = 280;
  const maxScroll = container.scrollWidth - container.clientWidth;
  const currentScroll = container.scrollLeft;

  if (direction > 0 && currentScroll >= maxScroll) {
    container.scrollLeft = 0;
  } else if (direction < 0 && currentScroll <= 0) {
    container.scrollLeft = maxScroll;
  } else {
    container.scrollBy({
      left: direction * cardWidth,
      behavior: "smooth",
    });
  }
}

function fetchProperties() {
  return fetch("/properties", {
    method: "POST",
    headers: {
      "Content-Type": "application/json",
    },
  })
    .then((response) => response.json())
    .then((data) => {
      console.log(data);
      if (data.status === "success" && data.properties) {
        return categorizeProperties(data.properties);
      }
      return {};
    })
    .catch((error) => {
      console.error("Error fetching properties:", error);
      return {};
    });
}

function categorizeProperties(properties) {
  const categorized = {
    "top-properties": [],
    "family-rent": [],
    "bachelor-rent": [],
    "office-rent": [],
    "family-sale": [],
    "bachelor-sale": [],
    "office-sale": [],
  };

  properties.forEach((property) => {
    const price = parseFloat(property.price);

    // If price is higher than 40000, add to top properties
    if (price > 40000) {
      categorized["top-properties"].push({
        slug: property.slug,
        title: property.title,
        location: property.location,
        price: `৳${price.toLocaleString()}`,
        img: property.image1,
        beds: property.bedrooms,
        baths: property.bathrooms,
        size: property.area,
        home_type: property.home_type,
        badges: price > 40000 ? ["Top Property", "Premium"] : [],
        description: property.description,
        amenities: property.amenities,
      });
    }

    // Categorize by home_type
    const homeType = property.home_type.replace("_", "-");
    if (categorized[homeType]) {
      categorized[homeType].push({
        slug: property.slug,
        title: property.title,
        location: property.location,
        price: `৳${price.toLocaleString()}`,
        img: property.image1,
        beds: property.bedrooms,
        baths: property.bathrooms,
        size: property.area,
        home_type: property.home_type,
        badges: price > 40000 ? ["Premium"] : ["Available"],
        description: property.description,
        amenities: property.amenities,
      });
    }
  });

  return categorized;
}

function renderSection(id, properties) {
  const container = document.getElementById(id);
  if (!container) return;

  container.innerHTML = "";

  const sectionProperties = properties[id];
  if (!sectionProperties || sectionProperties.length === 0) {
    container.innerHTML =
      '<div class="text-center py-12 text-gray-500"><div class="text-6xl mb-4">🏠</div><p class="text-lg font-medium">No properties available</p><p class="text-sm">Check back later for new listings in this category</p></div>';
    return;
  }

  sectionProperties.forEach((property) => {
    const badgesHtml = property.badges
      .map((badge) => {
        let badgeClass = "absolute top-2 text-xs px-2 py-1 rounded";
        if (badge === "Top Property") {
          badgeClass += " left-2 bg-red-600 text-white";
        } else if (badge === "Premium") {
          badgeClass += " right-2 bg-yellow-400 text-black";
        } else {
          badgeClass += " right-2 bg-blue-500 text-white";
        }
        return `<span class="${badgeClass}">${badge}</span>`;
      })
      .join("");

    const cardHtml = `
      <div class="bg-white rounded-xl shadow-md w-[300px] shrink-0 overflow-hidden relative hover:shadow-xl transition flex flex-col">
        <div class="relative">
          <img src="${property.img}" alt="${
      property.title
    }" class="w-full h-48 object-cover" 
               onerror="this.src='https://images.unsplash.com/photo-1600585154340-be6161a56a0c?auto=format&fit=crop&w=700&q=80'"/>
          ${badgesHtml}
        </div>
        <div class="p-4 space-y-2 flex flex-col flex-grow">
          <h4 class="text-lg font-semibold text-gray-800 line-clamp-2">${
            property.title
          }</h4>
          <p class="text-sm text-gray-500">📍 ${
            property.location || "Location not specified"
          }</p>
          <div class="flex items-center justify-between text-xs text-gray-600 mt-2">
            <span>🛏 ${property.beds} Beds</span>
            <span>🛁 ${property.baths} Baths</span>
            <span>📐 ${property.size} sqft</span>
          </div>
          <p class="text-blue-600 font-bold text-xl mt-2">${property.price}</p>
          <div class="text-xs text-gray-500 mt-1">
            <span class="bg-gray-100 px-2 py-1 rounded">${property.home_type
              .replace("_", " ")
              .toUpperCase()}</span>
          </div>
          ${
            property.amenities
              ? `<p class="text-xs text-gray-600">🏠 ${property.amenities}</p>`
              : ""
          }
          <a href="/property/${property.slug}" class="inline-block mt-auto bg-blue-600 text-white text-sm px-4 py-2 rounded hover:bg-blue-700 transition text-center"
             >View Details</a>
        </div>
      </div>
    `;
    container.innerHTML += cardHtml;
  });
}

function viewPropertyDetails(propertyId) {
  // You can implement this to show property details
  console.log("View details for property:", propertyId);
  // For now, just alert - you can replace this with modal or redirect to detail page
  alert(`Property details for ID: ${propertyId}`);
}

document.addEventListener("DOMContentLoaded", () => {
  fetchProperties()
    .then((categorizedProperties) => {
      console.log("Categorized properties:", categorizedProperties);

      // Define all possible sections to render
      const sectionsToRender = [
        "top-properties",
        "family-rent",
        "bachelor-rent",
        "office-rent",
        "family-sale",
        "bachelor-sale",
        "office-sale",
        "on-sale",
        "student-rentals",
        "special-offers",
        "others",
      ];

      // Render all sections (will show "no properties" message if empty)
      sectionsToRender.forEach((sectionId) => {
        // Map some section IDs to property categories
        let categoryKey = sectionId;
        if (sectionId === "student-rentals") {
          categoryKey = "bachelor-rent"; // Map student-rentals to bachelor-rent
        } else if (sectionId === "on-sale") {
          categoryKey = "family-sale"; // Map on-sale to family-sale
        } else if (sectionId === "special-offers") {
          categoryKey = "top-properties"; // Map special-offers to top-properties
        } else if (sectionId === "others") {
          categoryKey = "office-rent"; // Map others to office-rent
        }

        renderSection(sectionId, {
          [sectionId]: categorizedProperties[categoryKey] || [],
        });
      });
    })
    .catch((error) => {
      console.error("Error loading properties:", error);

      // If fetch fails, render empty sections with error message
      const sectionsToRender = [
        "top-properties",
        "family-rent",
        "bachelor-rent",
        "office-rent",
        "family-sale",
        "bachelor-sale",
        "office-sale",
        "on-sale",
        "student-rentals",
        "special-offers",
        "others",
      ];

      sectionsToRender.forEach((sectionId) => {
        const container = document.getElementById(sectionId);
        if (container) {
          container.innerHTML =
            '<div class="text-center py-12 text-red-500"><div class="text-6xl mb-4">⚠️</div><p class="text-lg font-medium">Failed to load properties</p><p class="text-sm">Please refresh the page or try again later</p></div>';
        }
      });
    });
});
