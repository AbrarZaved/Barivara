/**
 * Manage Rental Requests JavaScript
 * Handles tab navigation for pending, approved, and rejected requests
 */

function showTab(tabName) {
  // Hide all tab panes
  document.querySelectorAll(".tab-pane").forEach((pane) => {
    pane.classList.add("hidden");
  });

  // Show selected tab pane
  document.getElementById(tabName).classList.remove("hidden");

  // Update tab button styles
  document.querySelectorAll('[id$="-tab"]').forEach((button) => {
    button.classList.remove("border-orange-500", "text-orange-600");
    button.classList.add(
      "border-transparent",
      "text-gray-500",
      "hover:text-gray-700",
      "hover:border-gray-300"
    );
  });

  // Style active tab
  const activeTab = document.getElementById(tabName + "-tab");
  activeTab.classList.remove(
    "border-transparent",
    "text-gray-500",
    "hover:text-gray-700",
    "hover:border-gray-300"
  );
  activeTab.classList.add("border-orange-500", "text-orange-600");
}

// Initialize with pending tab active
document.addEventListener("DOMContentLoaded", function () {
  showTab("pending");
});
