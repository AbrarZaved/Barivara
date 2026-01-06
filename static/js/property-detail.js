/**
 * Property Detail Page JavaScript
 * Handles property image carousel and contact functionality
 */

// Property visit request function
function requestVisit(propertyTitle, ownerPhone) {
  if (ownerPhone) {
    alert(
      `Thank you for your interest in "${propertyTitle}"!\n\nPlease contact the owner at: ${ownerPhone}`
    );
  } else {
    alert(
      `Thank you for your interest in "${propertyTitle}"!\n\nPlease use the contact form to get in touch with the owner.`
    );
  }
}

// Image carousel functionality (if needed beyond Alpine.js)
document.addEventListener("DOMContentLoaded", function () {
  // Additional carousel functionality can be added here
  console.log("Property detail page loaded");
});
