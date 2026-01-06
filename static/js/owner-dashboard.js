/**
 * Owner Dashboard JavaScript
 * Handles dashboard navigation, notifications, and owner-specific features
 */

// Dashboard Navigation
function showSection(sectionName) {
  // Hide all sections
  const sections = document.querySelectorAll('[id^="section-"]');
  sections.forEach((section) => {
    section.classList.add("hidden");
  });

  // Show selected section
  const selectedSection = document.getElementById(`section-${sectionName}`);
  
  if (selectedSection) {
    selectedSection.classList.remove("hidden");
  }

  // Update active button styling
  const navButtons = document.querySelectorAll(".dashboard-nav-btn");
  navButtons.forEach((btn) => {
    btn.classList.remove("dashboard-nav-active", "bg-blue-50");
  });

  const activeButton = document.getElementById(`nav-${sectionName}`);
  if (activeButton) {
    activeButton.classList.add("dashboard-nav-active", "bg-blue-50");
  }

  // Mark notifications as read when notifications section is opened
  if (sectionName === "notifications") {
    setTimeout(() => markNotificationsAsRead(), 100);
  }
}

// Mark notifications as read
function markNotificationsAsRead() {
  const unreadNotifications = document.querySelectorAll(
    '[data-notification-id][data-is-read="false"]'
  );

  if (unreadNotifications.length === 0) {
    return;
  }

  const notificationIds = Array.from(unreadNotifications).map((el) =>
    el.getAttribute("data-notification-id")
  );

  const formData = new FormData();
  notificationIds.forEach((id) => {
    formData.append("notification_ids[]", id);
  });

  fetch("/notifications/mark-read", {
    method: "POST",
    headers: {
      "X-CSRFToken": getCsrfToken(),
    },
    body: formData,
  })
    .then((response) => response.json())
    .then((data) => {
      if (data.status === "success") {
        unreadNotifications.forEach((el) => {
          el.setAttribute("data-is-read", "true");
          el.classList.remove("bg-blue-50", "border-blue-200");

          const newBadge = el.querySelector(".bg-red-500");
          if (newBadge && newBadge.textContent.trim() === "New") {
            newBadge.remove();
          }
        });

        // Remove notification badge from sidebar
        const notificationBadge = document.querySelector(
          "#nav-notifications .bg-red-500"
        );
        if (notificationBadge) {
          notificationBadge.remove();
        }
      }
    })
    .catch((error) => {
      console.error("Error marking notifications as read:", error);
    });
}

// Get CSRF token
function getCsrfToken() {
  const tokenElement = document.querySelector('[name="csrfmiddlewaretoken"]');
  if (tokenElement) {
    return tokenElement.value;
  }

  const cookieValue = document.cookie
    .split("; ")
    .find((row) => row.startsWith("csrftoken="));
  return cookieValue ? cookieValue.split("=")[1] : "";
}

// Toast notification function
function showToast(message, type = "success") {
  const toast = document.createElement("div");
  toast.className = `fixed bottom-4 right-4 px-6 py-3 rounded-lg shadow-lg z-50 ${
    type === "success" ? "bg-green-600 text-white" : "bg-red-600 text-white"
  }`;
  toast.textContent = message;
  document.body.appendChild(toast);

  setTimeout(() => {
    toast.remove();
  }, 3000);
}

// Property management functions
function editProperty(propertyId) {
  window.location.href = `/property/edit/${propertyId}`;
}

function deleteProperty(propertyId) {
  if (confirm("Are you sure you want to delete this property?")) {
    showToast("Property delete functionality coming soon", "info");
  }
}

// Initialize dashboard on page load
document.addEventListener("DOMContentLoaded", function () {
  // Show overview section by default
  showSection("overview");

  // Add event listeners to navigation buttons
  const navButtons = document.querySelectorAll(".dashboard-nav-btn");
  navButtons.forEach((button) => {
    button.addEventListener("click", function () {
      const sectionName = this.getAttribute("data-section");
      if (sectionName) {
        showSection(sectionName);
      }
    });
  });

  // Make functions available globally
  window.showSection = showSection;
  window.showToast = showToast;
  window.editProperty = editProperty;
  window.deleteProperty = deleteProperty;
});
